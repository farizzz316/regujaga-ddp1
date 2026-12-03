"""Ukur perencanaan N−1 dan cadangan pada acara sintetis tanpa membuat database."""
import argparse
from copy import deepcopy
from math import isfinite
from pathlib import Path
import platform
from statistics import median
import sys
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from regujaga.datasets import demo_state
from regujaga.engine import solve
from regujaga.reserves import compare_reserves
from regujaga.resilience import analyze_n_minus_one


def measured(repeat, fn):
    runs = []
    for _ in range(repeat):
        start = perf_counter()
        result = fn()
        runs.append((perf_counter() - start, result))
    runs.sort(key=lambda r: r[0])
    return median(ms for ms, _ in runs) * 1000, runs[len(runs) // 2][1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--repeat", type=int, default=3)
    parser.add_argument("--nodes", type=int, default=1200)
    parser.add_argument("--case-seconds", type=float, default=0.05)
    parser.add_argument("--total-seconds", type=float, default=1.0)
    parser.add_argument("--sizes", type=int, nargs="+", default=[8, 30, 80, 200])
    args = parser.parse_args()
    if not 1 <= args.repeat <= 100 or any(n < 2 or n > 500 for n in args.sizes):
        parser.error("Gunakan 1–100 pengulangan dan 2–500 relawan per acara.")
    if args.nodes < 0 or any(not isfinite(t) or t < 0 for t in (args.total_seconds, args.case_seconds)):
        parser.error("Batas node dan waktu harus nonnegatif serta terhingga.")

    print(f"Python {platform.python_version()}, {platform.system()} {platform.machine()}. "
          f"Seed {args.seed}, {args.repeat} pengulangan, {args.nodes} node, "
          f"{args.case_seconds} dtk/kasus dan {args.total_seconds} dtk global N−1.\n")
    print("| Relawan/kursi | Dicoba | Ada saksi | Kurang terbukti | Belum pasti | Belum diuji | Median ms |")
    print("|---|---:|---:|---:|---:|---:|---:|")
    for size in args.sizes:
        state = demo_state("festival", size, args.seed)
        state["assignments"] = solve(state, "improved", time_limit=10)["assignment"]
        original = deepcopy(state)
        ms, report = measured(args.repeat, lambda: analyze_n_minus_one(
            state, max_nodes=args.nodes, case_seconds=args.case_seconds, total_seconds=args.total_seconds))
        counts = report["counts"]
        if state != original or sum(counts.values()) != len(state["volunteers"]):
            raise RuntimeError("Snapshot berubah atau jumlah skenario tidak konsisten.")
        print(f"| {size}/{len(state['positions'])} | {report['attempted']} | "
              f"{counts['recoverable']} | {counts['proven_shortfall']} | {counts['unknown']} | "
              f"{counts['unattempted']} | {ms:.3f} |")

    print("\n| Dataset cadangan | K | Status | Batas bawah | Batas atas | Median ms |")
    print("|---|---:|---|---:|---:|---:|")
    scarce = demo_state("langka", 8, args.seed)
    # Satu kursi Critical khusus interpreter dan satu relawan pengganti potensial.
    scarce["positions"] = {"P003": scarce["positions"]["P003"]}
    scarce["assignments"] = {"P003": "V001"}
    for name, state, absent, profile in (
        ("Interpreter · profil sesuai", scarce, "V001", "V001"),
        ("Interpreter · profil lain", scarce, "V001", "V002"),
        ("Festival · 30 orang", demo_state("festival", 30, args.seed), "V001", "V002"),
    ):
        original = deepcopy(state)
        ms, report = measured(args.repeat, lambda: compare_reserves(
            state, absent, profile, max_extra=3, max_nodes=args.nodes, case_seconds=args.case_seconds))
        if state != original:
            raise RuntimeError("Percobaan cadangan mengubah data aktif.")
        plan = report["reserve_plan"]
        upper = "—" if plan["upper"] is None else str(plan["upper"])
        print(f"| {name} | 3 | {plan['status']} | {plan['lower']} | {upper} | {ms:.3f} |")


if __name__ == "__main__":
    main()
