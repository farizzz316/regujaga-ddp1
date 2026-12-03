"""Pratinjau gangguan, pemulihan dan simulasi. Semua perhitungan memakai salinan acara."""
from collections import Counter
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from math import ceil
from random import Random

from .actuals import completed_assignments
from .engine import reasons, solve, validate
from .handover import compare_proposals, describe_handover

WIB = timezone(timedelta(hours=7))
INCIDENT_TYPES = {
    "cancel": "Pembatalan kehadiran",
    "absent": "Tidak hadir",
    "late": "Terlambat",
    "availability": "Ketersediaan berkurang",
    "reschedule": "Waktu shift berubah",
    "demand": "Tambahan kebutuhan petugas",
    "new": "Posisi baru",
}
SCENARIOS = {
    "random": "Pembatalan acak",
    "selected": "Pembatalan relawan terpilih",
    "division": "Kekurangan relawan satu divisi",
    "critical": "Tambah posisi kritis",
    "delay": "Geser jam semua shift",
    "capacity": "Kurangi batas tugas",
    "reserve": "Tambahkan relawan cadangan",
    "surge": "Lonjakan kebutuhan petugas",
}


def now():
    return datetime.now(WIB).isoformat(timespec="seconds")


def number(value, label, low, high):
    try:
        num = int(value)
    except (TypeError, ValueError):
        raise ValueError(f"{label} harus berupa angka bulat.") from None
    if not low <= num <= high:
        raise ValueError(f"{label} harus antara {low} dan {high}.")
    return num


def minute(text):
    try:
        h, m = map(int, text.split(":"))
    except (AttributeError, ValueError):
        raise ValueError("Masukkan waktu dalam format jam:menit.") from None
    if not (0 <= h < 24 and 0 <= m < 60):
        raise ValueError("Waktu di luar satu hari.")
    return 60 * h + m


def interval(data):
    start, end = minute(data.get("start")), minute(data.get("end"))
    if end <= start:
        raise ValueError("Waktu selesai harus sesudah mulai pada hari yang sama.")
    return start, end


def lookup(mapping, key, label):
    if key not in mapping:
        raise ValueError(f"{label} tidak ditemukan pada acara ini.")
    return mapping[key]


def next_id(mapping, prefix):
    i = len(mapping) + 1
    while f"{prefix}{i:03}" in mapping:
        i += 1
    return f"{prefix}{i:03}"


def duplicate_seat(state, source, priority=None):
    seats = state["positions"]
    pid = next_id(set(seats) | set(state.get("retired_ids", {}).get("positions", [])), "X")
    seats[pid] = dict(source, id=pid, priority=priority or source["priority"])
    return pid


def release_invalid_locks(state, affected):
    released = {}
    for pid in sorted(affected):
        vid = state["locks"].get(pid)
        if vid and reasons(state, pid, vid, state["locks"]):
            released[pid] = state["locks"].pop(pid)
    return released


def incident_state(original, data):
    """Terapkan fakta insiden pada salinan; identifikasi kursi dan kunci terdampak."""
    state = deepcopy(original)
    typ = data.get("type")
    if typ not in INCIDENT_TYPES:
        raise ValueError("Jenis insiden tidak dikenal.")
    positions, volunteers = state["positions"], state["volunteers"]
    old = state["assignments"]
    affected = set()
    completed = completed_assignments(original)
    vid, pid = data.get("vid"), data.get("pid")
    subject = ""
    if typ in {"cancel", "absent", "late", "availability"}:
        v = lookup(volunteers, vid, "Relawan")
        subject = v["name"]
        if v["status"] in {"absent", "cancelled"}:
            raise ValueError("Relawan sudah tercatat batal atau tidak hadir.")
        scope = data.get("scope_pid") if typ == "absent" else None
        if scope:
            p = lookup(positions, scope, "Shift")
            if old.get(scope) != vid:
                raise ValueError("Relawan tidak ditugaskan pada shift yang dipilih.")
            if any(r["pid"] == scope and r["vid"] == vid and r.get("check_in") for r in state["attendance"]):
                raise ValueError("Relawan sudah check-in pada shift tersebut.")
            # Hilangkan hanya waktu shift yang dilaporkan dari ketersediaan.
            windows = []
            for start, end in v["availability"]:
                if start < p["start"]:
                    windows.append([start, min(end, p["start"])])
                if end > p["end"]:
                    windows.append([max(start, p["end"]), end])
            v["availability"] = windows
            subject += f" pada {scope}"
        elif typ in {"cancel", "absent"}:
            v["status"] = {"cancel": "cancelled", "absent": "absent"}[typ]
        else:
            low, high = (minute(data.get("arrival")), 1440) if typ == "late" else interval(data)
            v["availability"] = [[max(a, low), min(b, high)] for a, b in v["availability"]
                                 if max(a, low) < min(b, high)]
            if typ == "late":
                v["status"] = "late"
        affected.update(p for p, assigned in old.items()
                        if p not in completed and assigned == vid and reasons(state, p, vid, old))
    elif typ == "new":
        name, skill = data.get("name", "").strip(), data.get("skill", "").strip()
        if not 1 <= len(name) <= 100 or not 1 <= len(skill) <= 80:
            raise ValueError("Posisi baru perlu nama dan keterampilan wajib (maks. 100 dan 80 karakter).")
        start, end = interval(data)
        priority = data.get("priority")
        if priority not in {"Critical", "High", "Normal"}:
            raise ValueError("Prioritas tidak dikenal.")
        pid = next_id(set(positions) | set(state.get("retired_ids", {}).get("positions", [])), "X")
        division = (data.get("division") or "").strip()
        location = (data.get("location") or "").strip()
        if not division or not location:
            raise ValueError("Isi divisi dan lokasi posisi baru.")
        positions[pid] = dict(id=pid, name=name, division=division, location=location,
                              start=start, end=end, skills={skill: 1}, priority=priority, notes="")
        affected.add(pid)
        subject = name
    else:
        p = lookup(positions, pid, "Posisi")
        subject = p["name"]
        if typ == "reschedule":
            if pid in completed:
                raise ValueError("Shift yang telah selesai tidak dapat dijadwalkan ulang.")
            p["start"], p["end"] = interval(data)
            affected.add(pid)
        else:
            for _ in range(number(data.get("count"), "Jumlah kursi", 1, 10)):
                affected.add(duplicate_seat(state, p))
    for changed in affected:
        pos = positions[changed]
        if pos["start"] < state.get("opens", 0) or pos["end"] > state.get("closes", 1440):
            raise ValueError("Waktu shift berada di luar jam operasional acara.")
    description = f"{INCIDENT_TYPES[typ]} · {subject}"
    released = release_invalid_locks(state, affected)
    if typ == "reschedule" and pid in old:
        # Kunci shift lain dipertahankan; bentroknya juga masuk analisis dampak.
        owner = old[pid]
        affected.update(other for other, assigned in old.items()
                        if assigned == owner and reasons(state, other, assigned, old))
    return state, sorted(affected), released, description


def differences(before, after):
    return [pid for pid in sorted(before.keys() | after.keys()) if before.get(pid) != after.get(pid)]


def workload(state, assignment):
    minutes = Counter()
    for pid, vid in assignment.items():
        pos = state["positions"][pid]
        minutes[vid] += pos["end"] - pos["start"]
    return minutes


def compare(original, state, affected, result):
    old = original["assignments"]
    new = result["assignment"]
    changed = differences(old, new)
    people = sorted({who for p in changed for who in (old.get(p), new.get(p)) if who})
    before, after = workload(original, old), workload(state, new)
    work_delta = {vid: after[vid] - before[vid] for vid in before.keys() | after.keys()
                  if after[vid] != before[vid]}
    return dict(assignment=new, covered=len(new),
                critical=sum(state["positions"][p]["priority"] == "Critical" for p in new),
                high=sum(state["positions"][p]["priority"] == "High" for p in new),
                changed=changed, people=people, peak=max(after.values(), default=0),
                delta_workload=work_delta, recovered=[pid for pid in affected if pid in new],
                remaining=sorted((set(affected) | old.keys()) - new.keys()), elapsed=result["elapsed"],
                optimal=result["optimal"], status=result["status"])


def recovery(original, data):
    state, affected, released, description = incident_state(original, data)
    plans = {}
    for key, previous in (("minimal", original["assignments"]), ("global", None)):
        result = solve(state, previous=previous, max_nodes=1200, time_limit=0.55)
        plans[key] = compare(original, state, affected, result)
        plans[key]["handover"] = describe_handover(state, original["assignments"], result["assignment"])
    recommendations = {}
    for pid in affected:
        # Uji kandidat pada rencana minimal dengan kursi tujuan dikosongkan.
        assignment = plans["minimal"]["assignment"]
        loads = workload(state, assignment)
        rows = []
        for vid, v in state["volunteers"].items():
            blockers = reasons(state, pid, vid, assignment)
            rows.append(dict(vid=vid, name=v["name"], blockers=blockers, minutes=loads[vid]))
        recommendations[pid] = sorted(rows, key=lambda row: (len(row["blockers"]), row["minutes"], row["vid"]))
    return state, dict(description=description, affected=affected, released=released,
                       plans=plans, comparison=compare_proposals(plans), recommendations=recommendations)


def record_recovery(original, data, assignment, mode, expected):
    state, affected, released, description = incident_state(original, data)
    errors = validate(state, assignment)
    if errors:
        raise ValueError("Rencana tidak dapat diterapkan. " + " ".join(errors))
    comparison = compare(original, state, affected,
                         dict(assignment=assignment, optimal=False, elapsed=0, status=""))
    stamp = now()
    record = dict(id=next_id({i["id"] for i in state["incidents"]}, "I"),
                  type=data["type"], description=description, at=stamp,
                  status="open" if comparison["remaining"] else "resolved", mode=mode,
                  affected=sorted(set(affected) | set(comparison["remaining"])), released=released, **{k: comparison[k] for k in
                  ("changed", "people", "delta_workload", "recovered", "remaining")})
    record["before"] = {pid: original["assignments"].get(pid) for pid in record["changed"]}
    record["after"] = {pid: assignment.get(pid) for pid in record["changed"]}
    record["source_revision"] = expected
    state["incidents"].append(record)
    if data["type"] in {"absent", "cancel"}:
        for pid in affected:
            if any(r["pid"] == pid and r["vid"] == data["vid"] for r in state["attendance"]):
                continue
            state["attendance"].append(dict(pid=pid, vid=data["vid"],
                                            status="absent" if data["type"] == "absent" else "cancelled",
                                            check_in=None, check_out=None, minutes=0, at=stamp))
    state["assignments"] = assignment
    state.pop("last_run", None)
    return state


def close_incident(state, incident_id):
    record = next((r for r in state["incidents"] if r["id"] == incident_id), None)
    if record is None or record["status"] != "open":
        raise ValueError("Insiden terbuka tidak ditemukan.")
    withdrawn = [pid for pid in record["affected"] if pid not in state["positions"]]
    uncovered = [pid for pid in record["affected"] if pid in state["positions"] and pid not in state["assignments"]]
    if uncovered:
        raise ValueError("Posisi terdampak yang belum terisi: " + ", ".join(uncovered))
    record.update(status="resolved", closed_at=now(), remaining=[], withdrawn=withdrawn,
                  recovered=[pid for pid in record["affected"] if pid in state["assignments"]])
    return withdrawn


def simulate(original, data, selected=()):
    """Berulang dengan seed eksplisit dan algoritma deterministik (tanpa timeout DFS)."""
    typ = data.get("scenario")
    if typ not in SCENARIOS:
        raise ValueError("Pilih skenario yang tersedia.")
    repeat = number(data.get("repeat", 5), "Pengulangan", 1, 30)
    seed = number(data.get("seed", 42), "Seed", 0, 2**31 - 1)
    pct = number(data.get("percent", 20), "Persentase", 0, 100)
    n = number(data.get("amount", 1), "Jumlah perubahan", 1, 120)
    if not original["positions"]:
        raise ValueError("Tambahkan posisi sebelum menjalankan simulasi.")
    seats = len(original["positions"]) + (n if typ in {"surge", "critical"} else 0)
    people = len(original["volunteers"]) + (n if typ == "reserve" else 0)
    if repeat * seats * max(1, people) > 150000:
        raise ValueError("Kurangi pengulangan untuk ukuran data ini.")
    rng = Random(seed)
    records = []
    vulnerable = Counter()
    for i in range(repeat):
        state = deepcopy(original)
        volunteers, positions = state["volunteers"], state["positions"]
        active = sorted(vid for vid, v in volunteers.items() if v["status"] not in {"absent", "cancelled"})
        cancelled = []
        if typ in {"division", "random", "selected"}:
            if typ == "selected":
                if not selected or set(selected) - set(active):
                    raise ValueError("Pilih setidaknya satu relawan aktif.")
                cancelled = sorted(set(selected))
            else:
                pool = active
                if typ == "division":
                    pool = [vid for vid in active if volunteers[vid]["division"] == data.get("division")]
                    if not pool:
                        raise ValueError("Divisi tidak memiliki relawan aktif.")
                cancelled = sorted(rng.sample(pool, ceil(len(pool) * pct / 100)))
            for vid in cancelled:
                volunteers[vid]["status"] = "cancelled"
        elif typ in {"critical", "surge"}:
            pool = sorted(positions)
            for _ in range(n):
                source = positions[rng.choice(pool)]
                duplicate_seat(state, source, "Critical" if typ == "critical" else None)
        elif typ == "delay":
            # Geser jam operasional dan shift; ketersediaan relawan tetap dalam jam asli.
            state["opens"] = min(1440, state.get("opens", 0) + n)
            state["closes"] = min(1440, state.get("closes", 1440) + n)
            for p in positions.values():
                if p["end"] + n > 1440:
                    raise ValueError("Pergeseran melewati akhir hari.")
                p["start"] += n
                p["end"] += n
        elif typ == "capacity":
            for vid in active:
                volunteers[vid]["max_tasks"] = max(0, volunteers[vid]["max_tasks"] - n)
        elif typ == "reserve":
            source = lookup(volunteers, data.get("vid"), "Profil contoh cadangan")
            for _ in range(n):
                vid = next_id(volunteers, "R")
                volunteers[vid] = dict(source, id=vid, name=f"Cadangan {vid}", reserve=True, status="active")
        release_invalid_locks(state, set(state["locks"]))
        result = solve(state, method="improved", time_limit=2)
        if result["status"] == "time_limit":
            raise ValueError("Data terlalu besar untuk simulasi interaktif. Kurangi ukuran skenario.")
        new = result["assignment"]
        empty = sorted(positions.keys() - new.keys())
        vulnerable.update(empty)
        covered = len(new) / len(positions) * 100
        replaced = sum(p in new and new[p] != vid for p, vid in original["assignments"].items())
        reserves = len({vid for vid in new.values() if volunteers[vid]["reserve"]})
        records.append(dict(run=i+1, coverage=covered, empty=len(empty), replaced=replaced, reserves=reserves,
                            critical_empty=sum(positions[p]["priority"] == "Critical" for p in empty),
                            cancelled=cancelled))
    return dict(records=records, mean=sum(r["coverage"] for r in records) / repeat,
                minimum=min(r["coverage"] for r in records),
                critical_failures=sum(r["critical_empty"] > 0 for r in records),
                mean_replaced=sum(r["replaced"] for r in records) / repeat,
                max_reserve=max(r["reserves"] for r in records), vulnerable=vulnerable.most_common(12),
                seed=seed)


def mark_attendance(state, pid, vid, action, stamp=None):
    if action != "out" and (state["assignments"].get(pid) != vid or pid not in state["positions"]):
        raise ValueError("Petugas dan shift sudah berubah.")
    records = state["attendance"]
    opened = next((r for r in reversed(records) if r["vid"] == vid and r["pid"] == pid
                   and r.get("check_in") and not r.get("check_out")), None)
    stamp = stamp or now()
    if action == "out":
        if not opened:
            raise ValueError("Check-in terlebih dahulu.")
        elapsed = datetime.fromisoformat(stamp) - datetime.fromisoformat(opened["check_in"])
        if elapsed.total_seconds() < 0:
            raise ValueError("Waktu keluar mendahului check-in.")
        completed = completed_assignments(state)
        opened.update(check_out=stamp, minutes=int(elapsed.total_seconds() // 60))
        if state["assignments"].get(pid) == vid:
            completed[pid] = vid
        state["completed"] = completed
    elif action in {"present", "late"}:
        if any(r["pid"] == pid and r["vid"] == vid and r.get("check_in") for r in records):
            raise ValueError("Kehadiran pada shift ini sudah dicatat.")
        records.append(dict(pid=pid, vid=vid, status=action, at=stamp,
                            check_in=stamp, check_out=None, minutes=0))
        state["volunteers"][vid]["status"] = action
    else:
        raise ValueError("Tindakan kehadiran tidak dikenal.")
