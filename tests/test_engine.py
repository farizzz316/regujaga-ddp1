"""Oracle mandiri: enumerasi seluruh jadwal kecil dan hitung ulang kelayakan serta biaya."""
import itertools
import random
import unittest
from copy import deepcopy

import _setup
from regujaga.engine import METHODS, objective, reasons, solve, validate


def volunteer(key, skills=None, **kw):
    return dict({"id": key, "name": key, "skills": skills or {"R": 1},
                 "availability": [[0, 1440]], "max_tasks": 3, "max_minutes": 480,
                 "rest": 0, "status": "active", "preferences": [], "reserve": False}, **kw)


def shift(key, start, end, role="R", priority="Normal", location="Hall"):
    return dict(id=key, name=role, start=start, end=end, priority=priority,
                location=location, skills={role: 1})


def event(people, shifts, **kwargs):
    return {"volunteers": {v["id"]: v for v in people}, "positions": {p["id"]: p for p in shifts},
            "locks": {}, "assignments": {}, "travel": 0} | kwargs


def oracle(s, previous):
    """Hitung jadwal terbaik lewat produk Kartesius, tanpa validator atau skor aplikasi."""
    pids = sorted(s["positions"])
    people = s["volunteers"]
    winner = None
    for ids in itertools.product([*sorted(people), None], repeat=len(pids)):
        a = {pid: vid for pid, vid in zip(pids, ids) if vid is not None}
        if any(a.get(k) != v for k, v in s["locks"].items()):
            continue
        tasks, minutes = [], []
        pref = reserve = moves = idle = 0
        for vid, v in people.items():
            shifts = sorted((s["positions"][k] for k in pids if a.get(k) == vid),
                            key=lambda p: p["start"])
            if shifts and v["status"] in ("absent", "cancelled"):
                break
            duration = sum(p["end"] - p["start"] for p in shifts)
            if duration > v["max_minutes"] or len(shifts) > v["max_tasks"]:
                break
            available_minutes = {m for lo, hi in v["availability"] for m in range(lo, hi)}
            if any(not set(range(p["start"], p["end"])).issubset(available_minutes) for p in shifts):
                break
            if any(v["skills"].get(k, -1) < level for p in shifts for k, level in p["skills"].items()):
                break
            if any(y["start"] - x["end"] < v["rest"] + (x["location"] != y["location"]) * s["travel"]
                   for x, y in zip(shifts, shifts[1:])):
                break
            if v["status"] not in ("absent", "cancelled"):
                tasks.append(len(shifts))
                minutes.append(duration)
            pref += sum(any(r == p["name"] or r in p["skills"] for r in v["preferences"]) for p in shifts)
            reserve += len(shifts) if v["reserve"] else 0
            moves += sum(x["location"] != y["location"] for x, y in zip(shifts, shifts[1:]))
            idle += sum(y["start"] - x["end"] for x, y in zip(shifts, shifts[1:]))
        else:
            counts = [sum(s["positions"][k]["priority"] == priority for k in a)
                      for priority in ("Critical", "High")]
            changes = sum(a.get(k) != previous.get(k) for k in pids) if previous is not None else 0
            # Identitas n*sum(x²) - sum(x)² = sum_{i<j} (x_i - x_j)²
            fairness = [sum((x - y) ** 2 for x, y in itertools.combinations(seq, 2))
                        for seq in (tasks, minutes)]
            key = (-counts[0], -counts[1], -len(a), changes, *fairness, -pref, reserve, moves, idle,
                   tuple((vid is None, vid or "") for vid in ids))
            if winner is None or key < winner[0]:
                winner = (key, a)
    return winner[1]


class IntervalEngineTest(unittest.TestCase):
    def test_boundaries_availability_union_and_travel(self):
        s = event([volunteer("v", availability=[[480, 540], [540, 720]])],
                  [shift("a", 480, 600), shift("b", 600, 660)])
        a = {"a": "v", "b": "v"}
        self.assertEqual(validate(s, a), [])
        v = s["volunteers"]["v"]
        v["rest"] = 1
        self.assertTrue(reasons(s, "b", "v", a))
        v["rest"] = 0
        s["travel"] = 5
        s["positions"]["b"]["location"] = "Studio"
        self.assertTrue(validate(s, a))
        s["positions"]["b"]["start"] = 605
        self.assertFalse(validate(s, a))
        v["availability"][0][1] = 539
        self.assertTrue(validate(s, a))
        self.assertTrue(reasons(s, "unknown", "v", a))
        self.assertTrue(reasons(s, "a", "unknown", a))

    def test_explanations_for_each_constraint(self):
        s = event([volunteer("v", max_tasks=1, max_minutes=60)],
                  [shift("a", 480, 540), shift("b", 510, 570)])
        p = s["positions"]["b"]
        p["skills"]["R"] = 2
        s["volunteers"]["v"]["status"] = "absent"
        why = " ".join(reasons(s, "b", "v", {"a": "v"}))
        for marker in ("level", "durasi", "jumlah", "bertabrakan", "tidak hadir"):
            self.assertIn(marker, why)

    def test_lock_is_mandatory_and_invalid_locks_are_rejected(self):
        s = event([volunteer("v"), volunteer("w")], [shift("a", 0, 40)], locks={"a": "v"})
        for method in METHODS:
            self.assertEqual(solve(s, method)["assignment"], {"a": "v"})
        self.assertTrue(validate(s, {}))
        s["volunteers"]["v"]["status"] = "cancelled"
        with self.assertRaisesRegex(ValueError, "terkunci"):
            solve(s)
        s["locks"] = {"invalid": "v"}
        with self.assertRaisesRegex(ValueError, "terkunci"):
            solve(s)

    def test_critical_can_cost_two_noncritical_seats(self):
        s = event([volunteer("v")], [shift("a", 0, 30), shift("b", 30, 60),
                                    shift("z", 0, 60, priority="Critical")])
        self.assertEqual(solve(s, "greedy")["coverage"], 2)
        result = solve(s)
        self.assertEqual(result["assignment"], {"z": "v"})
        self.assertTrue(result["partial"])
        self.assertTrue(result["optimal"])

    def test_greedy_trap(self):
        s = event([volunteer("A", {"R": 1, "D": 1}), volunteer("B")],
                  [shift("1", 0, 60), shift("2", 30, 60, "D")])
        self.assertEqual(solve(s, "greedy")["coverage"], 1)
        for method in ("improved", "backtracking", "optimized"):
            self.assertEqual(solve(s, method)["coverage"], 2)

    def test_search_limits_and_empty_input(self):
        s = event([volunteer("V")], [shift("A", 0, 60)])
        result = solve(s, max_nodes=0)
        self.assertEqual((result["status"], result["nodes"], result["coverage"]), ("node_limit", 0, 1))
        s["locks"] = {"A": "V"}
        result = solve(s, time_limit=0)
        self.assertEqual(result["status"], "time_limit")
        self.assertFalse(result["optimal"])
        self.assertEqual(result["assignment"], s["locks"])
        self.assertTrue(solve(event([], []))["optimal"])
        for args in ({"max_nodes": -1}, {"time_limit": float("nan")}, {"method": "none"}):
            with self.assertRaises(ValueError):
                solve(s, **args)

    def test_recovery_prefers_existing_valid_placement(self):
        s = event([volunteer("A", preferences=["R"]), volunteer("B")], [shift("P", 0, 60)])
        self.assertEqual(solve(s)["assignment"], {"P": "A"})
        self.assertEqual(solve(s, previous={"P": "B"})["assignment"], {"P": "B"})

    def test_ties_use_active_workload_preference_and_reserves(self):
        s = event([volunteer("A", reserve=True), volunteer("B"), volunteer("C")],
                  [shift("X", 0, 30), shift("Y", 45, 75)])
        self.assertEqual(solve(s)["assignment"], {"X": "B", "Y": "C"})
        s["volunteers"]["A"]["preferences"] = ["R"]
        self.assertEqual(solve(s)["assignment"], {"X": "A", "Y": "B"})

    def test_oracle_small_instances(self):
        rng = random.Random(2026)
        for case in range(65):
            volunteers = [volunteer(f"v{i}", {"R": rng.randint(1, 2), "D": rng.randint(0, 2)},
                                    rest=rng.choice([0, 5]), status=rng.choice(["active", "present", "absent"]),
                                    max_tasks=rng.randint(0, 3), max_minutes=rng.randint(1, 4) * 20,
                                    preferences=rng.sample(["R", "D"], 1), reserve=rng.choice([True, False]),
                                    availability=[[10, rng.choice([60, 120])]])
                          for i in range(rng.randint(1, 3))]
            shifts = []
            for j in range(rng.randint(1, 4)):
                start = rng.choice([0, 10, 30, 60])
                shifts.append(shift(str(j), start, start + rng.choice([15, 30, 45]),
                                    role=rng.choice(["R", "D"]), priority=rng.choice(["Critical", "High", "Normal"]),
                                    location=rng.choice(["A", "B"])))
            s = event(volunteers, shifts, travel=rng.choice([0, 10]))
            previous = None if case % 2 else {p["id"]: volunteers[0]["id"] for p in shifts}
            before = deepcopy(s)
            expected = oracle(s, previous)
            for method in ("backtracking", "optimized"):
                with self.subTest(case=case, method=method):
                    result = solve(s, method, previous)
                    self.assertTrue(result["optimal"])
                    self.assertEqual(result["assignment"], expected)
                    self.assertFalse(validate(s, result["assignment"]))
            self.assertEqual(s, before)

    def test_local_search_improves_idle_time_without_touching_locks(self):
        s = event([volunteer("A"), volunteer("B")],
                  [shift("X", 0, 30), shift("Y", 60, 90), shift("Z", 90, 120)],
                  locks={"X": "A", "Y": "B"})
        # Greedy memakai A untuk Z. Pertukaran ke B mengurangi jeda dari 60 ke 0.
        seed = solve(s, "improved")
        local = solve(s, "local")
        self.assertEqual(seed["assignment"]["Z"], "A")
        self.assertEqual(local["assignment"]["Z"], "B")
        self.assertLess(local["score"], seed["score"])
        self.assertEqual(local["accepted_moves"], 1)
        self.assertFalse(local["optimal"])
        self.assertEqual(validate(s, local["assignment"]), [])
        capped = solve(s, "local", max_nodes=0)
        self.assertEqual(capped["assignment"], seed["assignment"])
        self.assertEqual(capped["status"], "node_limit")

    def test_duration_preference_and_location_lexicographic_order(self):
        s = event([volunteer("A"), volunteer("B")], [shift("x", 0, 20), shift("y", 30, 50)])
        self.assertLess(objective(s, {"x": "A", "y": "B"}), objective(s, {"x": "A", "y": "A"}))
