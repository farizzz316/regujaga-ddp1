"""Ringkasan operasional dan laporan dari satu snapshot acara."""
import base64
import csv
import io
import json
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from math import isfinite
from statistics import mean, pstdev

from flask import Blueprint, Response, abort, flash, redirect, render_template, request, url_for

from . import format_clock as clock
from ..actuals import completed_assignments
from ..csv_io import safe_csv_cell
from ..engine import validate
from .maps import MAP_PRESETS, resolve_map_config
from .media import MAP_MAX_BYTES, MAP_MAX_DIM, avatar_info, decode_data_uri, parse_uploaded_image
from .store import get_event, history, save_event

bp = Blueprint("dashboard", __name__)
PRIORITIES = {"Critical": 0, "High": 1, "Normal": 2}


def percent(numerator, denominator):
    return round(100 * numerator / denominator, 1) if denominator else None


def summarize(state):
    """Semua perhitungan bersifat read-only. None berarti denominator kosong."""
    people, seats, assigned = state["volunteers"], state["positions"], state["assignments"]
    loads = Counter({v: 0 for v in people})
    minutes = Counter({v: 0 for v in people})
    divisions = defaultdict(lambda: [0, 0])
    sessions = defaultdict(lambda: [0, 0])
    vacant = []
    for pid, pos in seats.items():
        vid = assigned.get(pid)
        filled = vid is not None and vid in people
        for groups, key in ((divisions, pos["division"]), (sessions, (pos["start"], pos["end"]))):
            groups[key][0] += int(filled)
            groups[key][1] += 1
        if filled:
            loads[vid] += 1
            minutes[vid] += pos["end"] - pos["start"]
        else:
            vacant.append(pos)
    vacant.sort(key=lambda p: (PRIORITIES[p["priority"]], p["start"], p["id"]))
    active_ids = {vid for vid, v in people.items() if v["status"] not in ("absent", "cancelled")}
    active = len(active_ids)
    available = sum(v["status"] not in ("absent", "cancelled") and bool(v["availability"])
                    and v["max_tasks"] > 0 and v["max_minutes"] > 0 for v in people.values())
    critical = sum(p["priority"] == "Critical" for p in seats.values())
    critical_empty = sum(p["priority"] == "Critical" for p in vacant)
    nfilled = sum(loads.values())
    incidents = state["incidents"]
    affected = sum(len(i.get("affected", [])) for i in incidents)
    recovered = sum(len(i.get("recovered", [])) for i in incidents)
    latest = {(a["pid"], a["vid"]): a["status"] for a in state["attendance"]}
    attended = {pair for pair, status in latest.items() if status in ("present", "late")}
    cancelled = sum(v["status"] == "cancelled" for v in people.values())
    return {
        "active": active, "available": available, "people": len(people),
        "cancelled": cancelled, "seats": len(seats), "filled": nfilled,
        "completed": len(completed_assignments(state)),
        "vacant": vacant, "coverage": percent(nfilled, len(seats)),
        "critical": critical, "critical_empty": critical_empty,
        "critical_coverage": percent(critical - critical_empty, critical),
        "high_empty": sum(p["priority"] == "High" for p in vacant),
        "reserve": sum(v["reserve"] and v["status"] not in ("absent", "cancelled") for v in people.values()),
        "conflicts": validate(state, assigned),
        "open_incidents": sum(i["status"] == "open" for i in state["incidents"]),
        "avg_load": round(mean(loads.values()), 2) if loads else None,
        "max_load": max(loads.values(), default=0), "min_load": min(loads.values(), default=0),
        "sd_load": round(pstdev(loads.values()), 2) if loads else None,
        "loads": loads, "minutes": minutes, "total_hours": round(sum(minutes.values()) / 60, 2),
        "distribution": sorted(Counter(loads.values()).items()),
        "divisions": dict(sorted(divisions.items())),
        "sessions": [(f"{clock(a)}–{clock(b)}", *counts) for (a, b), counts in sorted(sessions.items())],
        "utilization": percent(sum(loads[vid] > 0 for vid in active_ids), active),
        "cancellation_rate": percent(cancelled, len(people)),
        "attendance_rate": percent(len(attended.intersection(assigned.items())), nfilled),
        "recovery_rate": percent(recovered, affected),
        "disruptions": sum(len(i.get("changed", [])) for i in incidents),
    }


def preparation_step(state, metrics):
    """Satu tindakan berikutnya dari data aktual dan masalah operasional terbuka."""
    if state["status"] in ("Completed", "Archived"):
        return "Tinjau laporan akhir", "Periksa penempatan, kehadiran, dan insiden untuk acara yang sudah ditutup.", "reports"
    if not state["date"] or not state["location"]:
        return "Lengkapi identitas acara", "Isi tanggal dan lokasi sebelum membagikan jadwal.", "settings"
    if not metrics["people"]:
        return "Daftarkan relawan pertama", "Isi keterampilan dan waktu tersedia relawan.", "volunteers?new=1#new"
    if not metrics["seats"]:
        return "Tentukan kebutuhan petugas", "Tambahkan posisi, jam kerja dan prioritas.", "positions?new=1#new"
    if metrics["open_incidents"]:
        return "Tinjau insiden terbuka", "Periksa petugas terdampak sebelum menyusun ulang jadwal.", "incidents"
    if not metrics["available"]:
        return "Periksa kapasitas relawan", "Belum ada relawan aktif dengan waktu dan kapasitas kerja.", "volunteers"
    if metrics["conflicts"]:
        return "Periksa pelanggaran aturan", "Buka papan untuk memeriksa penugasan aktif.", "board"
    if not metrics["filled"]:
        return "Susun jadwal pertama", "Hitung penempatan dengan kendala acara ini.", "board#optimize"
    if metrics["vacant"]:
        return "Periksa posisi yang kosong", "Bandingkan kandidat, keterampilan dan waktu untuk setiap kursi.", "board?status=vacant"
    if metrics["critical"]:
        return "Uji ketahanan posisi kritis", "Semua posisi terisi. Periksa akibat satu relawan absen.", "planning"
    return "Tinjau cakupan jadwal", "Seluruh posisi terisi. Verifikasi penempatan per relawan dan divisi.", "reports"


def command_center_context(state, metrics, eid=0):
    """Data baca-saja untuk peta zona skematis, garis sesi, jaringan divisi, dan ringkasan bottleneck."""
    people, seats, assigned = state["volunteers"], state["positions"], state["assignments"]
    locks = state.get("locks", {})
    map_cfg = resolve_map_config(eid, state)

    # 1. Schematic location zones (grouped strictly from actual SQLite position locations)
    zone_anchors = map_cfg["anchors"]
    saved_markers = map_cfg["markers"]
    by_loc = defaultdict(list)
    for pos in sorted(seats.values(), key=lambda p: (p["start"], p["id"])):
        loc_name = (pos.get("location") or "").strip() or "Area Utama"
        by_loc[loc_name].append(pos)

    total_seats = len(seats)
    zones = []
    for idx, (loc_name, loc_seats) in enumerate(sorted(by_loc.items())):
        total = len(loc_seats)
        filled = sum(1 for p in loc_seats if p["id"] in assigned and assigned[p["id"]] in people)
        vacant_count = total - filled
        crit = sum(1 for p in loc_seats if p["priority"] == "Critical")
        crit_empty = sum(
            1 for p in loc_seats
            if p["priority"] == "Critical" and not (p["id"] in assigned and assigned[p["id"]] in people)
        )
        if loc_name in saved_markers:
            x_pct = saved_markers[loc_name]["x"]
            y_pct = saved_markers[loc_name]["y"]
        else:
            x_pct, y_pct = zone_anchors[idx % len(zone_anchors)]
            if idx >= len(zone_anchors):
                x_pct = min(88, max(12, x_pct + ((idx // len(zone_anchors)) * 7)))
                y_pct = min(86, max(14, y_pct + ((idx // len(zone_anchors)) * 6)))
        share_pct = round(100 * total / total_seats, 1) if total_seats else 0
        zones.append({
            "code": f"Z{idx + 1}",
            "name": loc_name,
            "total": total,
            "filled": filled,
            "vacant": vacant_count,
            "critical": crit,
            "critical_empty": crit_empty,
            "coverage": round(100 * filled / total, 1) if total else 0,
            "coverage_int": round(100 * filled / total) if total else 0,
            "share_pct": share_pct,
            "x": x_pct,
            "y": y_pct,
        })

    # 2. Session shift bars (overall regular vs reserve-filled vs vacant, PLUS distinct Critical coverage per session)
    sess_buckets = defaultdict(lambda: {
        "regular": 0, "reserve": 0, "vacant": 0, "total": 0,
        "crit_filled": 0, "crit_total": 0,
    })
    div_buckets = defaultdict(lambda: {"regular": 0, "reserve": 0, "vacant": 0, "total": 0})
    for pos in seats.values():
        key = (pos["start"], pos["end"])
        dname = (pos.get("division") or "").strip() or "Tanpa divisi"
        sess_buckets[key]["total"] += 1
        div_buckets[dname]["total"] += 1
        is_crit = pos["priority"] == "Critical"
        if is_crit:
            sess_buckets[key]["crit_total"] += 1
        vid = assigned.get(pos["id"])
        if vid and vid in people:
            bucket_key = "reserve" if people[vid].get("reserve") else "regular"
            sess_buckets[key][bucket_key] += 1
            div_buckets[dname][bucket_key] += 1
            if is_crit:
                sess_buckets[key]["crit_filled"] += 1
        else:
            sess_buckets[key]["vacant"] += 1
            div_buckets[dname]["vacant"] += 1

    session_bars = []
    critical_sparkline = []
    for idx, ((a, b), counts) in enumerate(sorted(sess_buckets.items()), start=1):
        tot = counts["total"]
        filled_tot = counts["regular"] + counts["reserve"]
        crit_tot = counts["crit_total"]
        crit_filled = counts["crit_filled"]
        crit_pct = round(100 * crit_filled / crit_tot, 1) if crit_tot else None
        bar = {
            "code": f"S{idx}",
            "label": f"{clock(a)}–{clock(b)}",
            "regular": counts["regular"],
            "reserve": counts["reserve"],
            "vacant": counts["vacant"],
            "filled": filled_tot,
            "total": tot,
            "pct": round(100 * filled_tot / tot) if tot else 0,
            "reg_pct": round(100 * counts["regular"] / tot, 1) if tot else 0,
            "res_pct": round(100 * counts["reserve"] / tot, 1) if tot else 0,
            "crit_filled": crit_filled,
            "crit_total": crit_tot,
            "crit_pct": crit_pct,
        }
        session_bars.append(bar)
        if crit_tot > 0:
            critical_sparkline.append({
                "code": bar["code"],
                "label": bar["label"],
                "crit_filled": crit_filled,
                "crit_total": crit_tot,
                "crit_pct": crit_pct,
            })

    division_bars = []
    for dname, counts in sorted(div_buckets.items()):
        tot = counts["total"]
        filled_tot = counts["regular"] + counts["reserve"]
        division_bars.append({
            "name": dname,
            "regular": counts["regular"],
            "reserve": counts["reserve"],
            "vacant": counts["vacant"],
            "filled": filled_tot,
            "total": tot,
            "pct": round(100 * filled_tot / tot, 1) if tot else 0,
            "reg_pct": round(100 * counts["regular"] / tot, 1) if tot else 0,
            "res_pct": round(100 * counts["reserve"] / tot, 1) if tot else 0,
        })

    # 3. Role / Position bottleneck summary from actual vacant seats
    role_stats = defaultdict(lambda: {"filled": 0, "total": 0, "critical_empty": 0, "high_empty": 0, "sample_pid": None, "shifts": []})
    for pos in sorted(seats.values(), key=lambda p: (PRIORITIES[p["priority"]], p["start"], p["id"])):
        rname = pos["name"]
        st = role_stats[rname]
        st["total"] += 1
        vid = assigned.get(pos["id"])
        if vid and vid in people:
            st["filled"] += 1
        else:
            if st["sample_pid"] is None:
                st["sample_pid"] = pos["id"]
            if pos["priority"] == "Critical":
                st["critical_empty"] += 1
            elif pos["priority"] == "High":
                st["high_empty"] += 1
            st["shifts"].append(f"{clock(pos['start'])}–{clock(pos['end'])}")

    bottlenecks = []
    for rname, st in role_stats.items():
        if st["filled"] < st["total"]:
            severity = "Kritis" if st["critical_empty"] else ("Waspada" if st["high_empty"] else "Terbuka")
            badge_cls = "danger" if st["critical_empty"] else ("warning" if st["high_empty"] else "")
            bottlenecks.append({
                "name": rname,
                "filled": st["filled"],
                "total": st["total"],
                "vacant": st["total"] - st["filled"],
                "pct": round(100 * st["filled"] / st["total"]) if st["total"] else 0,
                "severity": severity,
                "badge_cls": badge_cls,
                "sample_pid": st["sample_pid"],
                "note": f"{st['total'] - st['filled']} kursi kosong ({st['shifts'][0]})" if st["shifts"] else "",
            })
    bottlenecks.sort(key=lambda b: (0 if b["severity"] == "Kritis" else (1 if b["severity"] == "Waspada" else 2), -b["vacant"], b["name"]))

    # 4. Operational division network (for hub-spoke graph)
    div_people = defaultdict(list)
    for vid, v in sorted(people.items()):
        if v["status"] not in ("absent", "cancelled"):
            dname = (v.get("division") or "").strip() or "Umum"
            parts = [w[0].upper() for w in v["name"].split()[:2] if w]
            div_people[dname].append({"id": vid, "name": v["name"], "initials": "".join(parts) or vid[:2]})

    div_seats = defaultdict(lambda: [0, 0])
    for pos in seats.values():
        dname = (pos.get("division") or "").strip() or "Umum"
        div_seats[dname][1] += 1
        if pos["id"] in assigned and assigned[pos["id"]] in people:
            div_seats[dname][0] += 1

    all_divs = sorted(set(div_people) | set(div_seats))
    network_nodes = []
    for idx, dname in enumerate(all_divs[:6]):
        f, t = div_seats.get(dname, [0, 0])
        ppl = div_people.get(dname, [])
        network_nodes.append({
            "name": dname,
            "seats": t,
            "filled": f,
            "volunteers": len(ppl),
            "avatars": ppl[:2],
        })

    # 5. Active volunteer avatar stack badges
    active_list = []
    for vid, v in sorted(people.items()):
        if v["status"] not in ("absent", "cancelled"):
            meta = avatar_info(eid, v)
            meta["division"] = v.get("division") or "Umum"
            meta["reserve"] = bool(v.get("reserve"))
            active_list.append(meta)

    # 6. Recent incidents (actual records only)
    recent_incidents = []
    for inc in reversed(state["incidents"]):
        recent_incidents.append({
            "id": inc.get("id", ""),
            "description": inc.get("description", ""),
            "status": inc.get("status", "resolved"),
            "at": (inc.get("at") or "")[:16].replace("T", " "),
            "affected": len(inc.get("affected", [])),
            "recovered": len(inc.get("recovered", [])),
            "remaining": len(inc.get("remaining", [])),
        })

    zone_totals = {
        "coverage_label": "Total Cakupan",
        "coverage_value": f"{('%g' % metrics['coverage'])}%" if metrics["coverage"] is not None else "—",
        "density_label": "Total Kebutuhan",
        "density_value": f"{metrics['seats']} posisi",
        "need_label": "Total Kekurangan",
        "need_value": (
            f"{len(metrics['vacant'])} kosong ({metrics['critical_empty']} kritis)"
            if metrics["critical_empty"]
            else f"{len(metrics['vacant'])} kosong"
        ),
    }

    return {
        "map": map_cfg,
        "map_presets": list(MAP_PRESETS.values()),
        "zones": zones,
        "zone_totals": zone_totals,
        "session_bars": session_bars,
        "critical_sparkline": critical_sparkline,
        "division_bars": division_bars,
        "bottlenecks": bottlenecks[:3],
        "network_nodes": network_nodes,
        "active_badges": active_list[:4],
        "active_extra": max(0, len(active_list) - 4),
        "recent_incidents": recent_incidents[:3],
        "locked_count": len(locks),
    }


@bp.get("/e/<int:eid>/")
def overview(eid):
    state, rev = get_event(eid)
    activity = history(eid)[:5]
    wib = timezone(timedelta(hours=7))
    for row in activity:
        instant = datetime.fromisoformat(row["created"].replace("Z", "+00:00"))
        row["local_time"] = instant.astimezone(wib).strftime("%d/%m/%Y %H.%M WIB")
    metrics = summarize(state)
    cc = command_center_context(state, metrics, eid=eid)
    return render_template("dashboard.html", eid=eid, state=state, rev=rev,
                           title="Pusat operasi", m=metrics, cc=cc, activity=activity,
                           next_step=preparation_step(state, metrics))


@bp.get("/e/<int:eid>/map-image")
def map_image(eid):
    state, _ = get_event(eid)
    raw = (state.get("map_config") or {}).get("custom_image")
    if not raw:
        abort(404)
    mime, _, _, data = decode_data_uri(raw, max_bytes=MAP_MAX_BYTES, max_dim=MAP_MAX_DIM)
    return Response(
        data,
        mimetype=mime,
        headers={
            "X-Content-Type-Options": "nosniff",
            "Cache-Control": "private, max-age=300",
        },
    )


@bp.post("/e/<int:eid>/map")
def update_map(eid):
    state, rev = get_event(eid)
    submitted = request.form.get("rev", type=int)
    if submitted != rev:
        abort(409, description="Revisi acara berubah. Muat ulang halaman sebelum menyimpan peta.")
    action = request.form.get("action", "save")
    current_cfg = dict(state.get("map_config") or {})
    if action == "reset_markers":
        current_cfg.pop("markers", None)
        if not current_cfg:
            state.pop("map_config", None)
        else:
            state["map_config"] = current_cfg
        save_event(eid, state, rev, "Reset posisi penanda zona peta")
        flash("Posisi penanda dikembalikan ke tata letak awal.", "success")
        return redirect(url_for("dashboard.overview", eid=eid))

    if action == "clear_custom":
        preset = request.form.get("preset")
        if preset not in MAP_PRESETS:
            preset = current_cfg.get("preset") if current_cfg.get("preset") in MAP_PRESETS else "kampus"
        new_cfg = {"mode": "preset", "preset": preset}
        if current_cfg.get("markers"):
            new_cfg["markers"] = current_cfg["markers"]
        state["map_config"] = new_cfg
        save_event(eid, state, rev, f"Gunakan ilustrasi peta default ({MAP_PRESETS[preset]['label']})")
        flash("Ilustrasi default dipulihkan untuk peta acara ini.", "success")
        return redirect(url_for("dashboard.overview", eid=eid))

    mode = request.form.get("map_mode", current_cfg.get("mode", "preset"))
    preset = request.form.get("preset", current_cfg.get("preset", "kampus"))
    if preset not in MAP_PRESETS:
        preset = "kampus"
    new_cfg = dict(current_cfg)
    new_cfg["preset"] = preset

    upload = request.files.get("map_file")
    if upload and upload.filename:
        parsed = parse_uploaded_image(upload, max_bytes=MAP_MAX_BYTES, max_dim=MAP_MAX_DIM)
        new_cfg["mode"] = "custom"
        new_cfg["custom_image"] = parsed["data_uri"]
        new_cfg["custom_name"] = upload.filename[:80]
        new_cfg["width"] = parsed["width"]
        new_cfg["height"] = parsed["height"]
    elif mode == "custom" and current_cfg.get("custom_image"):
        new_cfg["mode"] = "custom"
    else:
        new_cfg["mode"] = "preset"

    markers_raw = request.form.get("markers_json", "").strip()
    if markers_raw:
        try:
            parsed_markers = json.loads(markers_raw)
        except json.JSONDecodeError as exc:
            raise ValueError("Data koordinat penanda tidak valid.") from exc
        if not isinstance(parsed_markers, dict):
            raise ValueError("Format penanda peta tidak valid.")
        cleaned = {}
        for loc, coord in parsed_markers.items():
            if not isinstance(loc, str) or not loc.strip() or not isinstance(coord, dict):
                raise ValueError("Koordinat penanda zona tidak lengkap.")
            try:
                raw_x = float(coord["x"])
                raw_y = float(coord["y"])
            except (KeyError, TypeError, ValueError) as exc:
                raise ValueError("Koordinat penanda zona harus berupa angka x dan y yang sah.") from exc
            if not (isfinite(raw_x) and isfinite(raw_y)):
                raise ValueError("Koordinat penanda zona tidak boleh NaN atau tak terhingga.")
            x = round(min(96.0, max(4.0, raw_x)), 2)
            y = round(min(96.0, max(4.0, raw_y)), 2)
            cleaned[loc.strip()] = {"x": x, "y": y}
        new_cfg["markers"] = cleaned

    state["map_config"] = new_cfg
    save_event(eid, state, rev, "Pembaruan konfigurasi peta dan penanda zona")
    flash("Konfigurasi peta dan posisi penanda zona tersimpan.", "success")
    return redirect(url_for("dashboard.overview", eid=eid))


def schedule_rows(state):
    for p in sorted(state["positions"].values(), key=lambda p: (p["start"], p["id"])):
        vid = state["assignments"].get(p["id"])
        yield (p["id"], p["name"], p["division"], p["location"], clock(p["start"]), clock(p["end"]),
               p["priority"], vid or "", state["volunteers"].get(vid, {}).get("name", ""),
               "Terisi" if vid else "Kosong")


LABELS = {"schedule": "Jadwal lengkap", "volunteers": "Beban per relawan", "divisions": "Cakupan per divisi",
          "vacancies": "Posisi kosong", "attendance": "Daftar kehadiran", "incidents": "Insiden",
          "benchmark": "Perbandingan algoritma", "summary": "Ringkasan indikator"}


def report_data(kind, state, metrics):
    if kind in ("schedule", "vacancies"):
        headers = ["ID posisi", "Posisi", "Divisi", "Lokasi", "Mulai", "Selesai", "Prioritas", "ID relawan",
                   "Relawan", "Status"]
        return headers, [row for row in schedule_rows(state) if kind == "schedule" or row[-1] == "Kosong"]
    if kind == "volunteers":
        return ["ID", "Nama", "Divisi", "Tugas", "Menit", "Status"], [
            (vid, v["name"], v["division"], metrics["loads"][vid], metrics["minutes"][vid], v["status"])
            for vid, v in sorted(state["volunteers"].items())]
    if kind == "divisions":
        return ["Divisi", "Terisi", "Kebutuhan", "Cakupan (%)"], [
            (key, a, b, percent(a, b)) for key, (a, b) in metrics["divisions"].items()]
    if kind == "attendance":
        return ["Posisi", "Relawan", "Status", "Masuk", "Keluar", "Menit"], [
            tuple(a.get(k) for k in ("pid", "vid", "status", "check_in", "check_out", "minutes"))
            for a in state["attendance"]]
    if kind == "incidents":
        return ["ID", "Jenis", "Keterangan", "Status", "Posisi terdampak", "Posisi pulih", "Perubahan"], [
            (i["id"], i["type"], i["description"], i["status"], len(i["affected"]), len(i["recovered"]),
             len(i["changed"])) for i in state["incidents"]]
    if kind == "benchmark":
        return ["Metode", "Terisi", "Kritis terisi", "Node", "Detik", "Status"], [
            tuple(run.get(k) for k in ("method", "coverage", "critical", "nodes", "elapsed", "status"))
            for run in state.get("benchmarks", [])]
    indicators = (("Cakupan posisi (%)", "coverage"), ("Cakupan kritis (%)", "critical_coverage"),
                  ("Utilisasi relawan aktif (%)", "utilization"), ("Pembatalan (%)", "cancellation_rate"),
                  ("Kehadiran penempatan aktif (%)", "attendance_rate"), ("Pemulihan posisi (%)", "recovery_rate"),
                  ("Perubahan penugasan saat pemulihan", "disruptions"), ("Total jam", "total_hours"),
                  ("Beban minimum", "min_load"), ("Beban maksimum", "max_load"), ("Rata-rata beban", "avg_load"),
                  ("Simpangan baku beban", "sd_load"))
    rows = [(label, metrics[key]) for label, key in indicators]
    rows += [("Jumlah pelanggaran", len(metrics["conflicts"])),
             ("Waktu solver terakhir (detik)", (state.get("last_run") or {}).get("elapsed"))]
    return ["Indikator", "Nilai"], rows


@bp.get("/e/<int:eid>/reports")
def reports(eid):
    state, rev = get_event(eid)
    kind = request.args.get("kind", "schedule")
    if kind not in LABELS:
        abort(400, "Jenis laporan tidak dikenal.")
    data = summarize(state)
    headers, rows = report_data(kind, state, data)
    division = request.args.get("division", "")
    volunteer = request.args.get("volunteer", "")
    if kind in ("schedule", "vacancies"):
        rows = [r for r in rows if (not division or r[2] == division) and (not volunteer or r[7] == volunteer)]
    if request.args.get("format") == "csv":
        output = io.StringIO(newline="")
        writer = csv.writer(output)
        writer.writerow(headers)
        writer.writerows([safe_csv_cell(v) for v in row] for row in rows)
        return Response("\ufeff" + output.getvalue(), content_type="text/csv; charset=utf-8",
                        headers={"Content-Disposition": f'attachment; filename="regujaga-{eid}-{kind}.csv"'})
    return render_template("dashboard_reports.html", eid=eid, state=state, rev=rev, title="Laporan",
                           m=data, labels=LABELS, kind=kind, headers=headers, rows=rows,
                           division=division, volunteer=volunteer)
