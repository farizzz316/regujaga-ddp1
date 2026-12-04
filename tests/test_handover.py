"""Uji graf handover dan dominasi pada keluaran recovery."""
import unittest
from copy import deepcopy

import _setup
from regujaga.engine import reasons
from regujaga.handover import compare_proposals, describe_handover
from regujaga.operations import recovery


def example():
    state = {"locks": {}, "travel": 0, "volunteers": {}, "positions": {},
             "assignments": {"front": "A", "media": "B"}}
    for vid, skills in [("A", ["Front"]), ("B", ["Front", "Camera"]), ("C", ["Camera"])]:
        state["volunteers"][vid] = dict(
            id=vid, name=vid, skills=dict.fromkeys(skills, 1), availability=[[0, 1440]],
            status="active", reserve=False, preferences=[], rest=0, max_tasks=6, max_minutes=500)
    for pid, skill in [("front", "Front"), ("media", "Camera")]:
        state["positions"][pid] = dict(id=pid, name=pid, skills={skill: 1},
                                       priority="Critical", start=540, end=600, location="Aula")
    return state


class HandoverGraphTest(unittest.TestCase):
    def test_cancel_requires_two_link_repair(self):
        event = example()
        original = deepcopy(event)
        altered, preview = recovery(event, {"type": "cancel", "vid": "A"})
        self.assertEqual(event, original)
        # Nobody can fill front before the camera shift changes.
        for vid in event["volunteers"]:
            self.assertTrue(reasons(altered, "front", vid, event["assignments"]))
        for plan in preview["plans"].values():
            self.assertEqual(plan["assignment"], {"front":"B", "media":"C"})
            graph = plan["handover"]
            component, = graph["components"]
            self.assertEqual(component["kind"], "chain")
            self.assertEqual(component["path"], [
                ("volunteer", "A"), ("seat", "front"), ("volunteer", "B"),
                ("seat", "media"), ("volunteer", "C")])
            self.assertEqual(graph["people"]["B"], {"released":["media"], "received":["front"]})

    def test_swap_and_branch_with_cycle(self):
        state = example()
        for v in state["volunteers"].values():
            v["skills"] = {"Front":1, "Camera":1}
        new = {"front":"B", "media":"A"}
        cycle, = describe_handover(state, state["assignments"], new)["components"]
        self.assertEqual(cycle["kind"], "cycle")
        self.assertEqual(cycle["path"][0], cycle["path"][-1])
        self.assertEqual(len(cycle["path"]), 5)
        state["positions"]["late"] = dict(state["positions"]["front"], id="late", start=620,end=650)
        new["late"] = "B"
        branch, = describe_handover(state, state["assignments"], new)["components"]
        self.assertTrue(branch["cyclic"])
        self.assertEqual(branch["kind"], "branch")
        self.assertEqual(len(branch["edges"]),5)
        self.assertEqual(branch["sources"], [("seat", "late")])
        self.assertFalse(branch["path"])

    def test_vacancies_are_independent_and_ids_namespaced(self):
        state = example()
        state["positions"]["A"] = dict(state["positions"]["front"], id="A")
        after = {"A":"A", "media":"C"}
        result = describe_handover(state, {}, after)
        self.assertEqual(len(result["components"]),2)
        edges = {edge for c in result["components"] for edge in c["edges"]}
        self.assertEqual(edges, {(("seat","A"),("volunteer","A")),
                                 (("seat","media"),("volunteer","C"))})
        self.assertFalse(describe_handover(state, after, after)["components"])

    def test_reject_infeasible_final_or_released_valid_lock(self):
        state = example()
        with self.assertRaisesRegex(ValueError,"kendala"):
            describe_handover(state, {}, {"front":"B","media":"B"})
        state["locks"]={"media":"B"}
        with self.assertRaisesRegex(ValueError,"terkunci"):
            describe_handover(state, {}, {"media":"C"})


class ProposalTest(unittest.TestCase):
    def setUp(self):
        self.base = dict(critical=1, high=1, covered=2, changed=["a"],peak=90,assignment={"a":"A"})

    def compare(self, **delta):
        return compare_proposals({"minimal":self.base,"global":dict(self.base,**delta)})

    def test_equal_plans_metrics_or_assignments(self):
        self.assertTrue(self.compare()["same_assignment"])
        pair = self.compare(assignment={"a":"B"})
        self.assertEqual(pair["relationship"], "equal")
        self.assertFalse(pair["same_assignment"])

    def test_dominance_both_directions(self):
        for delta, winner in [(dict(critical=0), "minimal"), (dict(peak=50), "global"),
                              (dict(changed=[]), "global")]:
            with self.subTest(delta=delta):
                pair = self.compare(**delta)
                self.assertEqual((pair["relationship"],pair["dominant"]),("dominates",winner))

    def test_greater_coverage_more_disruption(self):
        result = self.compare(covered=3, changed=["a","b"])
        self.assertEqual(result["relationship"], "tradeoff")
        self.assertIsNone(result["dominant"])
        self.assertIn("seluruh kursi terisi",result["advantages"]["global"])
        self.assertIn("perubahan penugasan",result["advantages"]["minimal"])
