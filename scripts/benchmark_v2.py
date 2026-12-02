"""Benchmark pada snapshot sintetis. Jalankan dari root: python scripts/benchmark_v2.py."""
import argparse
from math import isfinite
from pathlib import Path
import platform
from statistics import median
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from regujaga.datasets import demo_state
from regujaga.engine import METHODS, solve, validate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--nodes", type=int, default=3000)
    parser.add_argument("--seconds", type=float, default=0.5)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--repeat", type=int, default=3)
    parser.add_argument("--stress", type=int, help="Tambahkan satu acara festival dengan 2–500 relawan")
    args = parser.parse_args()
    if not 1 <= args.repeat <= 100:
        parser.error("Gunakan 1–100 pengulangan.")
    if args.nodes < 0:
        parser.error("--nodes harus bernilai nol atau lebih.")
    if not isfinite(args.seconds) or args.seconds < 0:
        parser.error("--seconds harus berupa bilangan hingga bernilai nol atau lebih.")
    cases = [("greedy", 5), ("seminar", 8), ("festival", 30), ("bentrok", 80)]
    if args.stress is not None:
        if not 2 <= args.stress <= 500:
            parser.error("--stress menerima 2 sampai 500 relawan.")
        cases.append(("festival", args.stress))
    print(f"Python {platform.python_version()}, {platform.system()} {platform.machine()}. "
          f"Seed {args.seed}, {args.nodes} node, {args.seconds} detik per eksekusi, {args.repeat} pengulangan.\n")
    print("| Dataset (relawan/kursi) | Metode | Terisi | Critical | Puncak tugas | Node | Pangkas | Status | Median ms |")
    print("|---|---|---:|---:|---:|---:|---:|---|---:|")
    for scenario, size in cases:
        state = demo_state(scenario, size, args.seed)
        for method in METHODS:
            runs = []
            for _ in range(args.repeat):
                result = solve(state, method, max_nodes=args.nodes, time_limit=args.seconds)
                errors = validate(state, result["assignment"])
                if errors:
                    raise RuntimeError("Jadwal gagal validasi: " + "; ".join(errors))
                runs.append(result)
            # Untuk jumlah genap, ambil metrik run tengah atas dan laporkan median durasi.
            runs.sort(key=lambda r: r["elapsed"])
            sample = runs[len(runs) // 2]
            print(f"| {scenario} ({size}/{len(state['positions'])}) | {method} | {sample['coverage']} | "
                  f"{sample['critical']} | {sample['max_load']} | {sample['nodes']} | {sample['pruned']} | "
                  f"{sample['status']} | {median(r['elapsed'] for r in runs)*1000:.3f} |")


if __name__ == "__main__":
    main()
