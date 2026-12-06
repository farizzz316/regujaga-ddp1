"""Batas HTTP aplikasi dan ekspor spreadsheet."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import _setup
from regujaga.csv_io import safe_csv_cell
from regujaga.web import create_app, store


class ShellTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.app = create_app({"DATABASE": str(Path(folder.name) / "db.sqlite"), "TESTING": True})
        self.client = self.app.test_client()

    def test_first_visit_offers_events(self):
        response = self.client.get("/", follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.request.path, "/events")
        self.assertIn("csrf_token", response.get_data(as_text=True))

    def test_welcome_reads_demo_without_creating_an_event(self):
        for _ in range(2):
            response = self.client.get("/panduan")
            self.assertEqual(response.status_code, 200)
            self.assertIn("Nara", response.get_data(as_text=True))
        with self.app.app_context():
            self.assertEqual(store.list_events(), [])

    def test_guide_computes_sample_only_when_requested(self):
        with patch("regujaga.web.roster.demo_state", side_effect=AssertionError("unexpected demo")):
            self.assertEqual(self.client.get("/panduan").status_code, 200)
        page = self.client.get("/panduan?contoh=langka")
        self.assertEqual(page.status_code, 200)
        self.assertIn("Setelah Bima batal", page.get_data(as_text=True))
        with self.app.app_context():
            self.assertEqual(store.list_events(), [])

    def test_mutation_needs_session_token(self):
        response = self.client.post("/events", data={"name": "Acara"})
        self.assertEqual(response.status_code, 400)
        self.assertIn("Sesi formulir", response.get_data(as_text=True))

    def test_reject_unknown_host(self):
        self.assertEqual(self.client.get("/", headers={"Host": "invalid.test"}).status_code, 400)

    def test_csv_preserves_numbers_and_protects_text(self):
        self.assertEqual(safe_csv_cell(-3), -3)
        for text in ("=2+2", " +1", "\tRumus", "@A1", "-2"):
            self.assertEqual(safe_csv_cell(text), "'" + text)
        self.assertEqual(safe_csv_cell("Sesi A"), "Sesi A")
