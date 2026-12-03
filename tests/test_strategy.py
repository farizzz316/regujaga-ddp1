"""Perbandingan kehilangan kursi dan pemilihan strategi pada satu revisi."""
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from unittest import TestCase, mock

import _setup
from regujaga.datasets import demo_state
from regujaga.engine import solve
from regujaga.strategy import immediate_losses, select_portfolio
from regujaga.web import create_app, store
from regujaga.web.board import _run


def small_state():
    state = demo_state("greedy", size=3)
    state["assignments"] = {}
    for v in state["volunteers"].values():
        v.update(skills={"R": 1}, max_tasks=10, max_minutes=800)
    for i, p in enumerate(state["positions"].values()):
        p.update(priority="Critical" if i < 2 else "Normal", skills={"R": 1},
                 start=480 + 45*i, end=510 + 45*i)
    return state


class StrategyTests(TestCase):
    def test_independent_scenario_enumeration_with_actuals(self):
        rng = Random(101)
        for _ in range(50):
            s = small_state()
            a = {p: rng.choice(list(s["volunteers"])) for p in s["positions"] if rng.randrange(3)}
            completed = {p: v for p, v in a.items() if rng.randrange(3) == 0}
            s["assignments"] = a
            s["completed"] = completed
            expected = []
            for absent in sorted(s["volunteers"]):
                survivors = {p for p, vid in a.items() if p in completed or vid != absent}
                critical = sum(s["positions"][p]["priority"] == "Critical" for p in survivors)
                expected.append((absent, critical, len(survivors)))
            got = immediate_losses(s, a)
            crit = min(expected, key=lambda r: r[1])
            total = min(expected, key=lambda r: r[2])
            self.assertEqual((got["critical_witness"], got["worst_critical"]), crit[:2])
            self.assertEqual((got["total_witness"], got["worst_total"]), (total[0], total[2]))
        s = small_state()
        s["volunteers"]["V001"]["status"] = "absent"
        s["completed"] = s["assignments"] = {"P001": "V001"}
        got = immediate_losses(s, s["assignments"])
        self.assertEqual((got["scenarios"], got["worst_critical"]), (2, 1))

    def test_nominal_and_robust_preferences_can_diverge(self):
        s = small_state()
        s["assignments"] = {p: "V001" for p in s["positions"]}
        alternative = dict(s["assignments"])
        del alternative["P004"]
        alternative["P002"] = "V002"
        out = select_portfolio(s, {"local": dict(assignment=alternative, elapsed=.01)})
        self.assertEqual(out["winners"], dict(nominal="active", robust="local"))
        self.assertEqual(out["rows"][0]["worst_critical"], 0)
        self.assertEqual(out["rows"][1]["worst_critical"], 1)

    def test_tie_retains_active_and_no_active_scenario_is_undefined(self):
        s = small_state()
        for v in s["volunteers"].values():
            v["status"] = "cancelled"
        out = select_portfolio(s, {"greedy": dict(assignment={}, elapsed=.01)})
        self.assertEqual(out["winners"], {"nominal": "active"})
        self.assertIsNone(out["rows"][0]["worst_total"])
        with self.assertRaises(ValueError):
            select_portfolio(s, {"greedy": dict(assignment={"P001": "V001"}, elapsed=0)})

    def test_local_lab_exactly_five_runs_verified_draft_and_stale_or_import_rejected(self):
        with TemporaryDirectory() as tmp:
            app = create_app({"DATABASE": str(Path(tmp) / "lab.sqlite3"),
                              "TESTING": True, "CSRF_ENABLED": False})
            client = app.test_client()
            with app.app_context():
                s = small_state()
                eid = store.create_event(s)
                state, rev = store.get_event(eid)
                with mock.patch("regujaga.web.board.solve", wraps=solve) as counted:
                    rev = _run(app, eid, state, rev, "lab", "optimized", 800, 1)
                    self.assertEqual(counted.call_count, 5)
                form = dict(rev=rev, goal="nominal")
                path = f"/e/{eid}/lab/proposal"
                # Usulan kursi ditentukan dari hasil tersimpan di server.
                response = client.post(path, data={**form, "assignment": "FAKE"})
                self.assertEqual(response.status_code, 303)
                self.assertIn("draft=", response.location)
                self.assertEqual(store.get_event(eid)[0]["assignments"], {})
                drafts = store.drafts(eid)
                proposal = store.get_draft(eid, drafts[0]["id"])
                self.assertTrue(proposal["assignments"])
                self.assertNotIn("FAKE", proposal["assignments"].values())
                state, rev = store.get_event(eid)
                linked = store.create_event(state)
                self.assertEqual(client.post(f"/e/{linked}/lab/proposal",
                                            data={"rev": 1, "goal": "nominal"}).status_code, 400)
                store.save_event(eid, state, rev, "Revisi baru")
                self.assertEqual(client.post(path, data=form).status_code, 400)
                self.assertEqual(client.post(path, data={**form, "rev": rev+1}).status_code, 400)
                self.assertEqual(len(store.drafts(eid)), 1)
