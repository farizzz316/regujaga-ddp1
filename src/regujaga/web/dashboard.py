"""Ringkasan operasional dan laporan dari satu snapshot acara."""
import csv
import io
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from statistics import mean, pstdev

from flask import Blueprint, Response, abort, render_template, request

from . import format_clock as clock
from ..actuals import completed_assignments
from ..csv_io import safe_csv_cell
from ..engine import validate
from .store import get_event, history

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


@bp.get("/e/<int:eid>/")
def overview(eid):
    state, rev = get_event(eid)
    activity = history(eid)[:5]
    wib = timezone(timedelta(hours=7))
    for row in activity:
        instant = datetime.fromisoformat(row["created"].replace("Z", "+00:00"))
        row["local_time"] = instant.astimezone(wib).strftime("%d/%m/%Y %H.%M WIB")
    metrics = summarize(state)
    return render_template("dashboard.html", eid=eid, state=state, rev=rev,
                           title="Pusat operasi", m=metrics, activity=activity,
                           next_step=preparation_step(state, metrics))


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
