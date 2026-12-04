"""Regresi analisis absensi tunggal dan incumbent tervalidasi."""
from copy import deepcopy
from itertools import permutations
from random import Random
import unittest

import _setup
from regujaga.engine import METHODS, solve, validate
from regujaga.resilience import analyze_n_minus_one
from test_engine import event, shift, volunteer


def chain():
    s = event([volunteer("Bima", {"R": 1}),
               volunteer("Nara", {"R": 1, "S": 1}),
               volunteer("Raka", {"S": 1, "T": 1}),
               volunteer("Dini", {"T": 1}, reserve=True)],
              [shift("P1", 480, 540, "R", "Critical"), shift("P2", 480, 540, "S"),
               shift("P3", 480, 540, "T")],
              assignments={"P1": "Bima", "P2": "Nara", "P3": "Raka"})
    return s


def simultaneous_oracle(state, absent):
    """Semua kursi dalam fixture berbarengan. Periksa setiap permutasi relawan."""
    seats = list(state["positions"].values())
    available = set(state["volunteers"]) - {absent}
    critical = [p for p in seats if p["priority"] == "Critical"]
    for choices in permutations(available, len(critical)):
        if all(state["volunteers"][v]["skills"].get(p["name"], 0) >= 1
               for v, p in zip(choices, critical)):
            return True
    return False


class ResilienceTest(unittest.TestCase):
    def test_all_active_including_reserve_and_excluding_absent(self):
        s = chain()
        s["volunteers"]["X"] = volunteer("X", status="absent")
        s["volunteers"]["Y"] = volunteer("Y", status="cancelled")
        s["locks"] = {"P1": "Bima"}
        before = deepcopy(s)
        report = analyze_n_minus_one(s)
        self.assertEqual(s, before)
        self.assertEqual(report["status"], "complete")
        self.assertEqual(report["active_count"], 4)
        rows = {r["vid"]: r for r in report["rows"]}
        self.assertEqual(set(rows), {"Bima", "Dini", "Raka", "Nara"})
        self.assertEqual(rows["Bima"]["verdict"], "recoverable")
        self.assertEqual(rows["Bima"]["released_locks"], ["P1"])
        self.assertEqual(rows["Bima"]["changes"], 3)
        self.assertEqual(rows["Bima"]["people"], 4)
        self.assertEqual(rows["Bima"]["assignment"], {"P1": "Nara", "P2": "Raka", "P3": "Dini"})
        self.assertEqual(rows["Dini"]["changes"], 0)

    def test_unknown_shortfall_witness_and_budget(self):
        s = event([volunteer("A")], [shift("C", 10, 20, priority="Critical")],
                  assignments={"C": "A"})
        run = analyze_n_minus_one(s)
        self.assertEqual(run["rows"][0]["verdict"], "proven_shortfall")
        self.assertTrue(run["rows"][0]["optimal"])
        self.assertEqual(run["baseline_deficit"], 0)
        run = analyze_n_minus_one(s, max_nodes=0)
        self.assertEqual(run["rows"][0]["verdict"], "unknown")
        self.assertEqual(run["rows"][0]["solver_status"], "node_limit")
        self.assertEqual(run["status"], "partial")
        run = analyze_n_minus_one(s, total_seconds=0)
        self.assertEqual(run["attempted"], 0)
        self.assertEqual(run["counts"]["unattempted"], 1)
        self.assertIsNone(run["rows"][0]["coverage"])
        self.assertEqual(run["rows"][0]["verdict"], "unattempted")
        run = analyze_n_minus_one(s, case_seconds=0)
        self.assertEqual(run["rows"][0]["verdict"], "unknown")
        self.assertEqual(run["rows"][0]["solver_status"], "time_limit")
        self.assertFalse(run["rows"][0]["optimal"])

    def test_baseline_deficit_is_distinct_from_failure(self):
        s = event([volunteer("A"), volunteer("B")], [shift("C", 10, 20, priority="Critical")])
        run = analyze_n_minus_one(s, max_nodes=0)
        self.assertEqual(run["baseline_deficit"], 1)
        self.assertEqual(run["counts"]["recoverable"], 2)
        self.assertFalse(any(r["optimal"] for r in run["rows"]))

    def test_empty_target_and_empty_roster(self):
        for s in [event([], []), event([volunteer("A")], []),
                  event([], [shift("C", 0, 10, priority="Critical")])]:
            run = analyze_n_minus_one(s)
            self.assertEqual(run["status"], "not_applicable")
            self.assertEqual(run["rows"], [])

    def test_invalid_base_state_and_bad_limits(self):
        s = chain()
        for arg in ({"max_nodes": -1}, {"case_seconds": float("nan")}, {"total_seconds": True}):
            with self.assertRaises(ValueError):
                analyze_n_minus_one(s, **arg)
        s["assignments"]["P2"] = "Bima"
        with self.assertRaisesRegex(ValueError, "aktif tidak valid"):
            analyze_n_minus_one(s)

    def test_witness_or_failure_vs_independent_permutations(self):
        # Enumerasi seluruh penempatan kursi Critical secara mandiri.
        rng = Random(382)
        for _ in range(45):
            people = []
            for vid in ("a", "b", "c"):
                skills = rng.sample(list("XYZ"), rng.randint(1, 3))
                people.append(volunteer(vid, dict.fromkeys(skills, 1)))
            slots = [shift(role, 540, 590, role, rng.choice(("Normal", "Critical")))
                     for role in ("X", "Y")]
            slots.append(shift("Z", 540, 590, "Z", "Critical"))
            s = event(people, slots)
            report = analyze_n_minus_one(s)
            for row in report["rows"]:
                feasible = simultaneous_oracle(s, row["vid"])
                self.assertEqual(row["verdict"], "recoverable" if feasible else "proven_shortfall")
                self.assertNotIn(row["vid"], row["assignment"].values())
                self.assertFalse(validate(s, row["assignment"]))

    def test_checkout_survives_future_absence_and_counts_toward_next_workload(self):
        s = event([volunteer("A", max_tasks=1), volunteer("B")],
                  [shift("Past", 480, 510, priority="Critical"),
                   shift("Future", 600, 630, priority="Critical")],
                  assignments={"Past": "A", "Future": "B"}, locks={"Past": "A"},
                  completed={"Past": "A"})
        run = analyze_n_minus_one(s)
        rows = {r["vid"]: r for r in run["rows"]}
        self.assertEqual(rows["A"]["assignment"]["Past"], "A")
        self.assertEqual(rows["A"]["released_locks"], [])
        self.assertEqual(rows["A"]["verdict"], "recoverable")
        self.assertEqual(rows["B"]["verdict"], "proven_shortfall")
        self.assertEqual(rows["B"]["missing_critical"], ["Future"])
        self.assertTrue(validate(s, {"Future": "B"}))
        self.assertTrue(validate(s, {"Past": "B"}))
        s["volunteers"]["A"]["status"] = "cancelled"
        self.assertFalse(validate(s, s["assignments"]))
        self.assertTrue(validate(s, {"Past": "A", "Future": "A"}))
        for method in METHODS:
            out = solve(s, method)
            self.assertEqual(out["assignment"], s["assignments"])
            self.assertGreaterEqual(out["score"][4], 0)

    def test_invalid_incumbent_is_rejected_for_all_methods(self):
        s = chain()
        for method in METHODS:
            with self.assertRaisesRegex(ValueError, "awal tidak valid"):
                solve(s, method, time_limit=0, incumbent={"P1": "Dini"})

    def test_zero_time_keeps_complete_feasible_incumbent_for_all_methods(self):
        s = chain()
        for method in METHODS:
            baseline = solve(s, method, time_limit=0)
            self.assertEqual(baseline["assignment"], {})
            protected = solve(s, method, time_limit=0, incumbent=s["assignments"])
            self.assertEqual(protected["assignment"], s["assignments"])
            self.assertFalse(protected["optimal"])
            self.assertIsNot(protected["assignment"], s["assignments"])
