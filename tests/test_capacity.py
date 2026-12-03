"""Pembanding brute force dan pemeriksaan sertifikat Hall secara independen."""
from copy import deepcopy
from itertools import product
from random import Random
from unittest import TestCase

import _setup
from regujaga.capacity import analyze_capacity


def make_event(edges, names=None):
    # Satu nama keterampilan unik per kursi merealisasikan graf bipartit apa saja.
    vids = names or sorted({vid for candidates in edges.values() for vid in candidates})
    volunteers = {vid: dict(id=vid, name=vid, skills={pid: 1 for pid in edges if vid in edges[pid]},
                            availability=[[0, 1440]], max_tasks=8, max_minutes=1440,
                            rest=0, status="active", preferences=[], reserve=False)
                  for vid in vids}
    positions = {pid: dict(id=pid, skills={pid: 1}, name=pid, start=60, end=120,
                           location="Aula", priority="Normal") for pid in edges}
    return dict(volunteers=volunteers, positions=positions, locks={}, assignments={}, travel=0)


def brute_max(edges):
    greatest = 0
    for choice in product(*(list(edges[pid]) + [None] for pid in sorted(edges))):
        used = [vid for vid in choice if vid is not None]
        if len(set(used)) == len(used):
            greatest = max(greatest, len(used))
    return greatest


class CapacityTest(TestCase):
    def test_small_graphs_match_oracle_and_certificates(self):
        rng = Random(785)
        for _ in range(90):
            names = list("abcd")[:rng.randrange(5)]
            edges = {str(i): [v for v in names if rng.randrange(2)] for i in range(rng.randint(1, 5))}
            s = make_event(edges, names)
            original = deepcopy(s)
            out = analyze_capacity(s)
            self.assertEqual(s, original)
            w, = out["windows"]
            matched = w["matching"]
            self.assertEqual(len(set(matched.values())), len(matched))
            self.assertTrue(all(v in edges[p] for p, v in matched.items()))
            self.assertEqual(w["matched_count"], brute_max(edges))
            neighbors = {v for p in w["witness_seats"] for v in edges[p]}
            self.assertEqual(neighbors, set(w["witness_candidates"]))
            self.assertEqual(len(w["witness_seats"]) - len(neighbors), w["deficit"])
            self.assertEqual(len(edges) - len(matched), w["deficit"])
            self.assertEqual(set(w["unmatched"]), set(edges) - set(matched))

    def test_hall_subset_even_when_total_count_and_each_skill_look_sufficient(self):
        edges = {"camera": ["A"], "sound": ["A"], "stage": ["B", "C"]}
        out = analyze_capacity(make_event(edges))
        self.assertEqual(out["domains"], edges)
        self.assertEqual(out["skill_deficits"], [])
        w, = out["windows"]
        self.assertEqual(w["witness_seats"], ["camera", "sound"])
        self.assertEqual(w["witness_candidates"], ["A"])
        self.assertEqual(w["deficit"], 1)
        # Satu cadangan ideal untuk satu kursi yang terbuka mencukupi secara lokal.
        edges[w["unmatched"][0]].append("Reserve")
        self.assertEqual(brute_max(edges), 3)

    def test_boundaries_locked_and_non_global(self):
        s = make_event({"a": ["v"], "b": ["v"]})
        s["positions"]["b"].update(start=120, end=180, location="Lobi")
        s["travel"] = 20
        # Pada interval berturut-turut keduanya bisa diisi secara lokal, tetapi
        # satu relawan tidak dapat berpindah lokasi tanpa jeda.
        out = analyze_capacity(s)
        self.assertEqual([w["deficit"] for w in out["windows"]], [0, 0])
        self.assertEqual(out["total_windows"], 2)
        s["locks"] = {"a": "v"}
        self.assertEqual(analyze_capacity(s)["domains"]["b"], [])
        s["locks"]["b"] = "v"
        out = analyze_capacity(s)
        self.assertEqual(out["status"], "invalid_locks")
        self.assertFalse(out["windows"])
        self.assertIsNone(out["peak_shortage"])

    def test_limits_never_publish_an_unfinished_matching(self):
        s = make_event({"P": ["A", "B"]})
        for settings in (dict(time_limit=0), dict(max_pairs=0), dict(max_steps=1)):
            with self.subTest(settings=settings):
                out = analyze_capacity(s, **settings)
                self.assertEqual(out["status"], "limited")
                self.assertEqual(out["windows"], [])
                self.assertIsNone(out["peak_shortage"])
        s["positions"]["Q"] = dict(s["positions"]["P"], id="Q", start=240, end=300)
        found_partial = False
        for limit in range(1, 50):
            out = analyze_capacity(s, max_steps=limit)
            if out["status"] == "limited" and out["windows"]:
                found_partial = True
                self.assertEqual(out["total_windows"], 2)
                self.assertEqual(len(out["windows"]), 1)
                break
        self.assertTrue(found_partial)

    def test_candidate_constraints_and_empty_graph(self):
        s = make_event({"p": list("ABCDE")})
        s["volunteers"]["A"]["availability"] = [[60, 110]]
        s["volunteers"]["B"]["max_minutes"] = 40
        s["volunteers"]["C"]["max_tasks"] = 0
        s["volunteers"]["D"]["status"] = "absent"
        s["volunteers"]["E"]["skills"]["p"] = 1
        s["positions"]["p"]["skills"]["p"] = 2
        self.assertEqual(analyze_capacity(s)["domains"], {"p": []})
        empty = analyze_capacity(make_event({}))
        self.assertEqual((empty["windows"], empty["peak_shortage"]), ([], 0))

    def test_completed_assignment_consumes_capacity_and_is_not_future_demand(self):
        s = make_event({"first": ["v"], "later": ["v"]})
        s["positions"]["later"].update(start=120, end=180)
        s["completed"] = s["assignments"] = {"first": "v"}
        s["volunteers"]["v"]["max_tasks"] = 1
        out = analyze_capacity(s)
        self.assertEqual(out["domains"], {"later": []})
        w, = out["windows"]
        self.assertEqual((w["start"], w["demand"], w["deficit"]), (120, 1, 1))
        # Berkas V2 sebelum ada atribut completed memakai checkout dan penghuni saat ini.
        s.pop("completed")
        s["attendance"] = [dict(pid="first", vid="v", check_out="2026-12-08T11:00:00+07:00")]
        self.assertEqual(analyze_capacity(s)["domains"], {"later": []})
        s["locks"]["first"] = "other"
        self.assertEqual(analyze_capacity(s)["status"], "invalid_locks")

    def test_global_schedules_obey_window_witness_lower_bounds(self):
        # Oracle interval enumerates entire assignments; never calls engine validators.
        rng = Random(98)
        for _ in range(25):
            people = ["A", "B", "C"]
            edges = {str(i): [v for v in people if rng.random() < .7] for i in range(4)}
            s = make_event(edges, people)
            for pos in s["positions"].values():
                pos["start"] = rng.choice([30, 60, 90])
                pos["end"] = pos["start"] + 60
                pos["location"] = rng.choice(["Aula", "Lobi"])
            s["travel"] = 15
            for person in s["volunteers"].values():
                person["max_tasks"] = rng.choice([1, 2])
            windows = analyze_capacity(s)["windows"]
            for choice in product(*(edges[p] + [None] for p in edges)):
                assigned = [(s["positions"][p], v) for p, v in zip(edges, choice) if v]
                if any(choice.count(v) > s["volunteers"][v]["max_tasks"] for v in people):
                    continue
                if any(p["end"] + (15 if p["location"] != q["location"] else 0) > q["start"]
                       for p, v in assigned for q, other in assigned
                       if v == other and p["id"] != q["id"] and (p["start"],p["id"]) < (q["start"],q["id"])):
                    continue
                for w in windows:
                    in_use = sum(p["start"] <= w["start"] < p["end"] for p, _ in assigned)
                    self.assertLessEqual(in_use, w["matched_count"])
