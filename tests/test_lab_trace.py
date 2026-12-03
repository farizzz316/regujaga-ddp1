"""Lacak keputusan pencarian aktual tanpa mengubah hasil atau data."""
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path

import _setup
from regujaga.datasets import demo_state
from regujaga.engine import TRACE_LIMIT, solve
from regujaga.web import create_app
from regujaga.web import store


def constrained_event():
    state = demo_state("seminar", 3, 42)
    people = list(state["volunteers"].values())
    seats = list(state["positions"].values())[:3]
    for volunteer, skills in zip(people, (["left", "right"], ["left"], ["right"])):
        volunteer["skills"] = dict.fromkeys(skills, 1)
    for position, skill in zip(seats, ("left", "right", "right")):
        position.update(skills={skill: 1}, start=540, end=600, priority="Critical")
    state["positions"] = {p["id"]: p for p in seats}
    state["assignments"] = {}
    return state


class TraceTest(unittest.TestCase):
    def test_mrv_lcv_and_bound_follow_domains(self):
        state = constrained_event()
        before = deepcopy(state)
        trace = []
        traced = solve(state, trace=trace, time_limit=5)
        plain = solve(state, time_limit=5)
        for field in plain.keys() - {"elapsed"}:
            self.assertEqual(plain[field], traced[field], field)
        self.assertEqual(state, before)
        mrv = next(s for s in trace if s["kind"] == "mrv")
        self.assertEqual(mrv["counts"], {"P001": 2, "P002": 2, "P003": 2})
        self.assertEqual(mrv["pid"], "P001")
        lcv = next(s for s in trace if s["kind"] == "lcv")
        # Hanya V001 yang juga bisa mengisi dua kursi lain pada waktu yang sama.
        self.assertEqual(lcv["ranking"], [("V002", 0), ("V001", 2)])
        self.assertEqual(lcv["assignment"], {"P001": "V002"})
        bound = next(s for s in trace if s["kind"] == "bound")
        self.assertLess(tuple(bound["possible"]), tuple(bound["best"]))
        self.assertLessEqual(len(trace), TRACE_LIMIT)
        for step in trace:
            self.assertNotIn(None, step["assignment"].values())
            self.assertEqual(len(step["assignment"]), len(set(step["assignment"].values())))

    def test_limit_and_cutoff(self):
        s = demo_state("greedy", 8, 42)
        trace = []
        result = solve(s, max_nodes=1200, time_limit=3, trace=trace)
        self.assertEqual(len(trace),TRACE_LIMIT)
        self.assertLessEqual(result["nodes"],1200)
        with self.assertRaisesRegex(ValueError, "kursi"):
            solve(demo_state("seminar", 20, 5), trace=[])

    def test_web_trace_read_only_and_stale_request(self):
        with tempfile.TemporaryDirectory() as tmp:
            app = create_app({"TESTING": True, "CSRF_ENABLED": False, "DATABASE":str(Path(tmp)/"db")})
            with app.app_context():
                eid = store.create_event(constrained_event())
                original, revision = store.get_event(eid)
            client = app.test_client()
            url = f"/e/{eid}/lab"
            self.assertNotIn(b'data-trace-player', client.get(url).data)
            result = client.post(url, data={"rev": revision})
            self.assertEqual(result.status_code, 200)
            self.assertIn(b'data-trace-player', result.data)
            self.assertIn(b'Coba relawan menurut LCV', result.data)
            self.assertIn(b'Pangkas cabang', result.data)
            self.assertEqual(client.post(url,data={"rev":revision+1}).status_code,400)
            with app.app_context():
                self.assertEqual(store.get_event(eid),(original,revision))
