"""Alur keputusan berbasis data dan bukti pratinjau yang tampil untuk koordinator."""
from pathlib import Path
import tempfile
import unittest

import _setup
from regujaga.datasets import demo_state
from regujaga.web import create_app
from regujaga.web.dashboard import summarize
from regujaga.web.store import create_event, empty_state, get_event


class PlanningInterfaceTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.app = create_app({"TESTING": True, "DATABASE": str(Path(folder.name) / "events.db")})
        self.client = self.app.test_client()
        with self.app.app_context():
            self.empty = create_event(empty_state("Kegiatan baru"))
            self.state = demo_state("seminar", 4)
            self.event = create_event(self.state)
        self.path = f"/e/{self.event}/planning"
        self.client.get(self.path)
        with self.client.session_transaction() as session:
            self.csrf = session.get("csrf_token")

    def test_new_and_partial_events_offer_different_next_steps(self):
        fresh = self.client.get(f"/e/{self.empty}/").get_data(as_text=True)
        partial = self.client.get(f"/e/{self.event}/").get_data(as_text=True)
        self.assertIn("Lengkapi identitas acara", fresh)
        self.assertIn("Periksa posisi yang kosong", partial)
        self.assertIn("Periksa tahapan persiapan", fresh)
        self.assertIn(f'/e/{self.event}/board?status=vacant', partial)

    def test_empty_planning_state_has_actionable_explanation(self):
        response = self.client.get(f"/e/{self.empty}/planning")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Acara belum memiliki posisi Critical", response.get_data(as_text=True))
        self.assertNotIn('value="resilience"', response.get_data(as_text=True))

    def test_n1_renders_outcomes_without_mutation(self):
        response = self.client.post(self.path, data={"action": "resilience", "rev": 1, "csrf_token": self.csrf})
        self.assertEqual(response.status_code, 200)
        html = response.get_data(as_text=True)
        for label in ("Target tercapai", "Kekurangan terbukti", "Belum pasti", "Belum diuji"):
            self.assertIn(label, html)
        self.assertIn("Hasil uji N−1", html)
        with self.app.app_context():
            self.assertEqual(get_event(self.event), (self.state, 1))

    def test_profile_preview_shows_both_scenarios_and_search_bound(self):
        response = self.client.post(self.path, data={
            "action": "counterfactual", "rev": 1, "csrf_token": self.csrf,
            "vid": "V001", "reserve_vid": "V002", "max_extra": "2"})
        self.assertEqual(response.status_code, 200)
        html = response.get_data(as_text=True)
        for label in ("Tanpa tambahan", "Dengan satu tambahan", "Jumlah salinan untuk seluruh kursi kritis"):
            self.assertIn(label, html)
        self.assertIn('value="2" selected', html)
        with self.app.app_context():
            self.assertEqual(get_event(self.event), (self.state, 1))

    def test_completed_seats_and_active_utilization_use_different_populations(self):
        for v in self.state["volunteers"].values():
            v["status"] = "cancelled"
        self.state["volunteers"]["V002"]["status"] = "active"
        self.state["completed"] = {"P001": "V001"}
        self.state["assignments"] = {"P001": "V001", "P002": "V002"}
        m = summarize(self.state)
        self.assertEqual((m["filled"], m["completed"], m["active"]), (2, 1, 1))
        self.assertEqual(m["utilization"], 100)
