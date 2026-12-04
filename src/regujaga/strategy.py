"""Pilihan jadwal dari keluaran Lab yang telah dihitung pada satu revisi."""
from collections import Counter

from .actuals import completed_assignments
from .engine import UNAVAILABLE, objective, validate


def immediate_losses(state, assignment):
    """Hitung dua batas terburuk secara terpisah jika tepat satu orang aktif absen.

    Seluruh shift yang belum selesai milik orang itu kehilangan penghuninya.
    Tidak ada pengganti atau optimasi di sini. Setiap orang aktif, termasuk yang
    belum bertugas, adalah satu skenario. Saksi terkecil dipilih ketika seri.
    """
    active = sorted(vid for vid, v in state["volunteers"].items()
                    if v["status"] not in UNAVAILABLE)
    completed = completed_assignments(state)
    losses, critical_losses = Counter(), Counter()
    critical = 0
    for pid, vid in assignment.items():
        is_critical = state["positions"][pid]["priority"] == "Critical"
        critical += is_critical
        if pid not in completed:
            losses[vid] += 1
            critical_losses[vid] += is_critical
    summary = dict(coverage=len(assignment), critical=critical, scenarios=len(active),
                   worst_total=None, worst_critical=None, total_witness=None, critical_witness=None)
    if active:
        loss_id = max(active, key=losses.__getitem__)
        critical_id = max(active, key=critical_losses.__getitem__)
        summary.update(worst_total=len(assignment)-losses[loss_id], total_witness=loss_id,
                       worst_critical=critical-critical_losses[critical_id], critical_witness=critical_id)
    return summary


def select_portfolio(state, runs):
    """Pilih nominal dan N−1 di antara hasil terukur plus jadwal aktif yang sah."""
    candidates = {"active": (state["assignments"], 0.0)}
    for method, run in runs.items():
        candidates[method] = (run["assignment"], run["elapsed"])

    summaries = []
    for method, (assignment, elapsed) in candidates.items():
        errors = validate(state, assignment)
        if errors:
            raise ValueError(f"Kandidat {method} tidak sah. " + " ".join(errors[:3]))
        row = immediate_losses(state, assignment)
        row.update(method=method, score=objective(state, assignment), elapsed=elapsed)
        summaries.append(row)

    def nominal(row):
        # Saat mutu sama, pertahankan jadwal aktif. Antarmetode, dahulukan
        # runtime terukur yang lebih pendek pada eksperimen ini.
        return (row["score"], row["method"] != "active", row["elapsed"], row["method"])

    winners = {"nominal": min(summaries, key=nominal)["method"]}
    if summaries[0]["scenarios"]:
        robust = min(summaries, key=lambda row: (-row["worst_critical"], -row["worst_total"], nominal(row)))
        winners["robust"] = robust["method"]
    assignments = {method: dict(candidates[method][0]) for method in set(winners.values())}
    return dict(rows=summaries, winners=winners, assignments=assignments)
