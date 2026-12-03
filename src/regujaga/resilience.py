"""Analisis prakegiatan: jadwal dapat disusun ulang sesudah tepat satu orang batal."""
from math import isfinite
from time import perf_counter

from .actuals import completed_assignments
from .engine import UNAVAILABLE, solve, validate


def absence_snapshot(state, vid):
    """Salin bagian acara yang berubah setelah satu relawan aktif membatalkan."""
    if vid not in state["volunteers"] or state["volunteers"][vid]["status"] in UNAVAILABLE:
        raise ValueError("Pilih satu relawan aktif untuk uji pembatalan.")
    # Data nested dibaca saja oleh solver. Ganti hanya bagian yang berubah;
    # histori, absensi, dan jadwal acara aktif tidak disentuh.
    people = state["volunteers"].copy()
    people[vid] = dict(people[vid], status="cancelled")
    old = state["assignments"]
    completed = completed_assignments(state)
    surviving = {p: v for p, v in old.items() if v != vid or p in completed}
    locks = {p: v for p, v in state["locks"].items() if v != vid or p in completed}
    released = sorted(state["locks"].keys() - locks.keys())
    return dict(state, volunteers=people, locks=locks, assignments=surviving), released


def _scenario(state, vid, critical, max_nodes, deadline):
    start = perf_counter()
    changed, released = absence_snapshot(state, vid)
    before = state["assignments"]
    surviving = changed["assignments"]

    if surviving == before and critical.issubset(surviving):
        # Tidak ada penghuni yang hilang. Saksi yang sama sudah memenuhi target.
        assignment, solver_status, optimal = surviving, "unchanged_witness", False
    else:
        result = solve(changed, "improved", previous=before, incumbent=surviving,
                       time_limit=max(0, deadline - perf_counter()))
        # Satu saksi sudah menjawab target keputusan N−1. Hanya keluarkan biaya
        # DFS untuk kasus yang masih membutuhkan saksi atau bukti kekurangan.
        if not critical.issubset(result["assignment"]) and result["status"] != "time_limit":
            result = solve(changed, "optimized", previous=before, incumbent=result["assignment"],
                           max_nodes=max_nodes, time_limit=max(0, deadline - perf_counter()))
        assignment, solver_status, optimal = result["assignment"], result["status"], result["optimal"]

    errors = validate(changed, assignment)
    if errors:
        raise ValueError("Saksi pemulihan tidak sah. " + " ".join(errors))
    missing = sorted(critical.difference(assignment))
    if not missing:
        verdict = "recoverable"
    elif optimal and solver_status == "optimal":
        # Jumlah kursi Critical merupakan komponen pertama biaya.
        verdict = "proven_shortfall"
    else:
        verdict = "unknown"
    changed_seats = sorted(p for p in before.keys() | assignment.keys()
                           if before.get(p) != assignment.get(p))
    people = {v for p in changed_seats for v in (before.get(p), assignment.get(p)) if v}
    return dict(verdict=verdict, critical=len(critical) - len(missing), coverage=len(assignment),
                changes=len(changed_seats), people=len(people), missing_critical=missing,
                released_locks=released, elapsed=perf_counter() - start, solver_status=solver_status,
                optimal=optimal, assignment=assignment)


def analyze_n_minus_one(state, *, max_nodes=1200, case_seconds=0.55, total_seconds=8.0):
    """Uji setiap relawan aktif, termasuk cadangan. Waktu diukur dalam detik.

    Target adalah semua kursi Critical pascapembatalan. Status baseline
    merekam cakupan pada penugasan aktual. Pencarian yang berhenti sebelum
    memiliki saksi target atau bukti optimum menandai skenario sebagai unknown.
    """
    if type(max_nodes) is not int or max_nodes < 0:
        raise ValueError("Batas node harus berupa bilangan bulat nonnegatif.")
    for value in (case_seconds, total_seconds):
        if type(value) not in (float, int) or not isfinite(value) or value < 0:
            raise ValueError("Batas waktu harus berupa angka nonnegatif terhingga.")
    started = perf_counter()
    deadline = started + total_seconds
    errors = validate(state, state["assignments"])
    if errors:
        raise ValueError("Jadwal aktif tidak valid. " + " ".join(errors))
    critical = {p for p, pos in state["positions"].items() if pos["priority"] == "Critical"}
    active = sorted(v for v, person in state["volunteers"].items() if person["status"] not in UNAVAILABLE)
    baseline = len(critical.intersection(state["assignments"]))
    counts = dict(recoverable=0, proven_shortfall=0, unknown=0, unattempted=0)
    rows = []
    status = "not_applicable"
    if critical and active:
        for vid in active:
            now = perf_counter()
            if now >= deadline:
                case = dict(verdict="unattempted", critical=None, coverage=None, changes=None,
                            people=None, missing_critical=None, released_locks=None, elapsed=None,
                            solver_status=None, optimal=None, assignment=None)
            else:
                case = _scenario(state, vid, critical, max_nodes, min(deadline, now + case_seconds))
            counts[case["verdict"]] += 1
            rows.append(dict(vid=vid, name=state["volunteers"][vid]["name"], **case))
        status = "partial" if counts["unknown"] or counts["unattempted"] else "complete"
    return dict(status=status, target="all_critical", critical_total=len(critical),
                baseline_critical=baseline, baseline_deficit=len(critical) - baseline,
                active_count=len(active), attempted=len(rows) - counts["unattempted"],
                counts=counts, rows=rows, elapsed=perf_counter() - started)
