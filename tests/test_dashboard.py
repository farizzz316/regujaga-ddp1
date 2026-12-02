"""Indikator operasional dan ekspor dihitung dari snapshot acara yang diminta."""
import csv
import io
from pathlib import Path
import tempfile
import unittest

import _setup
from regujaga.datasets import demo_state
from regujaga.web import create_app
from regujaga.web.dashboard import summarize
from regujaga.web.store import create_event, empty_state


class DashboardTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.app = create_app({"DATABASE": str(Path(tmp.name) / "events.db"), "TESTING": True})
        self.client = self.app.test_client()
        self.state = demo_state("seminar", 8, 42)
        self.state["positions"]["P001"]["name"] = "=FORMULA"
        with self.app.app_context():
            self.id = create_event(self.state)
            self.empty = create_event(empty_state("Acara kosong"))

    def test_overview_metrics_and_empty_event(self):
        result = summarize(self.state)
        self.assertEqual(result["filled"], 8)
        self.assertEqual(result["coverage"], 80)
        self.assertEqual(result["total_hours"], 12)
        self.assertEqual(result["avg_load"], 1)
        self.assertEqual(sum(pair[0] for pair in result["divisions"].values()), 8)
        page = self.client.get(f"/e/{self.id}/")
        self.assertEqual(page.status_code, 200)
        self.assertIn("8 dari 10 posisi terisi", page.get_data(as_text=True))
        self.assertIn("0 dari 0 posisi terisi", self.client.get(f"/e/{self.empty}/").get_data(as_text=True))
        self.assertIsNone(summarize(empty_state("Kosong"))["coverage"])

    def test_incidents_include_open_partial_results(self):
        self.state["incidents"] = [
            {"status": "open", "affected": ["P001", "P002"], "recovered": ["P002"], "changed": ["P001"]},
            {"status": "resolved", "affected": ["P003"], "recovered": ["P003"], "changed": []}]
        metrics = summarize(self.state)
        self.assertEqual(metrics["open_incidents"], 1)
        self.assertEqual(metrics["recovery_rate"], 66.7)
        self.assertEqual(metrics["disruptions"], 1)

    def test_csv_filtered_and_formula_safe(self):
        url = f"/e/{self.id}/reports?format=csv&volunteer=V001"
        response = self.client.get(url)
        self.assertIn("attachment", response.headers["Content-Disposition"])
        records = list(csv.DictReader(io.StringIO(response.data.decode("utf-8-sig"))))
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["Posisi"], "'=FORMULA")
        self.assertEqual(records[0]["ID relawan"], "V001")

    def test_all_reports_and_print_view(self):
        for kind in ("schedule", "vacancies", "volunteers", "divisions", "attendance", "incidents",
                     "benchmark", "summary"):
            with self.subTest(kind=kind):
                page = self.client.get(f"/e/{self.id}/reports?kind={kind}")
                self.assertEqual(page.status_code, 200)
                self.assertIn("Cetak / PDF", page.get_data(as_text=True))
        self.assertEqual(self.client.get(f"/e/{self.id}/reports?kind=unknown").status_code, 400)
