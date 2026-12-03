"""Oracle kecil: kursi serentak diuji dengan permutasi relawan."""
from copy import deepcopy
from itertools import permutations
from unittest import TestCase

import _setup
from regujaga.datasets import demo_state
from regujaga.reserves import compare_reserves


def simultaneous(roles):
    state = demo_state("seminar", 4, 42)
    people = state["volunteers"]
    people.clear()
    base_person = next(iter(demo_state()["volunteers"].values()))
    for vid, skills in (("absen", "RB"), ("calon", "RB"), ("ada", "R")):
        people[vid] = dict(base_person, id=vid, name=vid, status="active", skills=dict.fromkeys(skills, 2),
                           availability=[[480, 600]], max_tasks=1, max_minutes=60)
    template = next(iter(state["positions"].values()))
    state["positions"] = {str(i): dict(template, id=str(i), priority="Critical", start=480, end=540,
                                      skills={role: 1}) for i, role in enumerate(roles)}
    state.update(assignments={}, locks={})
    return state


class ReserveTests(TestCase):
    def test_minimum_matches_independent_enumeration(self):
        for roles in ("R", "BB", "RRRB", "BBBBB", "X", "BX"):
            with self.subTest(roles=roles):
                state = simultaneous(roles)
                saved = deepcopy(state)
                possible = None
                for k in range(5):
                    skills = ["RB", "R"] + ["RB"] * k
                    if any(all(role in skills[i] for role, i in zip(roles, ids))
                           for ids in permutations(range(len(skills)), len(roles))):
                        possible = k
                        break
                result = compare_reserves(state, "absen", "calon", 4, max_nodes=200000, case_seconds=4)
                plan = result["reserve_plan"]
                self.assertEqual(plan["upper"], possible)
                self.assertEqual(plan["status"], "insufficient" if possible is None else "minimum_proven")
                self.assertEqual(plan["lower"], 5 if possible is None else possible)
                self.assertEqual(saved, state)
                self.assertNotIn("absen", result["after"]["assignment"].values())

    def test_timeout_does_not_prove_shortfall(self):
        plan = compare_reserves(simultaneous("BB"), "absen", "calon", 2, case_seconds=0)["reserve_plan"]
        self.assertEqual((plan["status"], plan["lower"], plan["upper"]), ("unresolved", 0, None))

    def test_no_target_and_invalid_options(self):
        state = simultaneous("B")
        state["positions"]["0"]["priority"] = "Normal"
        plan = compare_reserves(state, "absen", "calon")["reserve_plan"]
        self.assertEqual(plan["status"], "not_applicable")
        for vid, profile, limit in [("missing", "calon", 1), ("ada", "missing", 2), ("ada", "calon", 5)]:
            with self.assertRaises(ValueError):
                compare_reserves(state, vid, profile, limit)
