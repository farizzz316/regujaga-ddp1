"""Integrasi papan operasional, batas pekerjaan dan persetujuan penempatan."""
from pathlib import Path
from urllib.parse import urlencode, urlsplit, parse_qs
from html import unescape
import re
from tempfile import TemporaryDirectory
from threading import Event
from unittest import TestCase, mock

import _setup
from regujaga.datasets import demo_state
from regujaga.engine import solve
from regujaga.web import create_app, format_clock, store
from regujaga.web.board import matrix_data


class BoardTests(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.app = create_app({"DATABASE": str(Path(temp.name) / "board.sqlite3"),
                               "TESTING": True, "CSRF_ENABLED": False})
        self.client = self.app.test_client()
        with self.app.app_context():
            state = demo_state("greedy", size=5)
            state["assignments"] = {}
            self.eid = store.create_event(state)
        self.base = f"/e/{self.eid}"

    def snapshot(self):
        with self.app.app_context():
            return store.get_event(self.eid)

    def edit(self, pid, action, **fields):
        _, rev = self.snapshot()
        return self.client.post(self.base + "/board/seat", data=dict(pid=pid, action=action, rev=rev, **fields))

    def submit(self, path, **fields):
        _, rev = self.snapshot()
        response = self.client.post(self.base + path, data=dict(rev=rev, **fields))
        self.assertEqual(response.status_code, 303)
        url = response.location
        self.assertIn("/jobs/", url)
        future = self.app.extensions["regujaga_jobs"][url.rsplit("/", 1)[1]][2]
        return url, future

    def test_manual_assignment_lock_conflict_unlock_remove(self):
        self.edit("P001", "assign", vid="V001")
        self.edit("P001", "lock")
        self.edit("P001", "assign", vid="V002")
        self.edit("P002", "assign", vid="V001")
        state, rev = self.snapshot()
        self.assertEqual(state["locks"], {"P001": "V001"})
        self.assertEqual(state["assignments"], {"P001": "V001"})
        self.assertEqual(rev, 3)
        page = self.client.get(self.base + "/board/seat?pid=P002").get_data(as_text=True)
        self.assertIn("Waktu bertabrakan dengan P001", page)
        self.edit("P001", "unlock")
        self.edit("P001", "assign", vid="")
        self.assertFalse(self.snapshot()[0]["assignments"])

    def test_zone_uses_exact_location_and_survives_opening_seat(self):
        state, rev = self.snapshot()
        state["positions"]["P001"].update(name="Kursi utama", location="Aula")
        state["positions"]["P002"].update(name="Aula koordinator", location="Aula Barat")
        with self.app.app_context():
            store.save_event(self.eid, state, rev, "Fixture zona")
        dashboard = self.client.get(self.base + "/").get_data(as_text=True)
        self.assertIn("location=Aula", dashboard)
        board = self.client.get(self.base + "/board?location=Aula").get_data(as_text=True)
        self.assertIn("Kursi utama", board)
        self.assertNotIn("Aula koordinator", board)
        detail = self.client.get(self.base + "/board/seat?pid=P001&location=Aula")
        self.assertIn("location=Aula", detail.get_data(as_text=True))

    def test_session_filters_all_matching_seats_and_preserves_snapshot(self):
        before = self.snapshot()
        seats = list(before[0]["positions"].values())
        start, end = seats[0]["start"], seats[0]["end"]
        session = f"{format_clock(start)}–{format_clock(end)}"
        page = self.client.get(self.base + "/board", query_string={"session": session, "view": "timeline"})
        self.assertEqual(page.status_code, 200)
        html = page.get_data(as_text=True)
        for seat in seats:
            with self.subTest(pid=seat["id"]):
                self.assertEqual(f"pid={seat['id']}&amp;view=timeline" in html,
                                 (seat["start"], seat["end"]) == (start, end))
        self.assertEqual(self.snapshot(), before)

    def test_time_range_filters_overlap_and_accepts_end_of_day(self):
        before = self.snapshot()
        seats = list(before[0]["positions"].values())
        boundary = seats[0]["end"]
        filters = dict(view="timeline", status="vacant", from_time=format_clock(boundary), to_time="24:00")
        response = self.client.get(self.base + "/board", query_string=filters)
        self.assertEqual(response.status_code, 200)
        html = response.get_data(as_text=True)
        for seat in seats:
            self.assertEqual(f"pid={seat['id']}&amp;view=timeline" in html, seat["end"] > boundary)
        filters["to_time"] = filters["from_time"]
        invalid = self.client.get(self.base + "/board", query_string=filters)
        self.assertEqual(invalid.status_code, 200)
        self.assertIn('id="time-error"', invalid.get_data(as_text=True))
        self.assertEqual(self.snapshot(), before)

    def test_assignment_save_preserves_all_board_filters(self):
        seat = self.snapshot()[0]["positions"]["P001"]
        filters = dict(view="timeline", q="P001", status="vacant",
                       session=f"{format_clock(seat['start'])}–{format_clock(seat['end'])}",
                       from_time=format_clock(seat["start"]), to_time=format_clock(seat["end"]))
        board = self.client.get(self.base + "/board", query_string=filters)
        self.assertEqual(board.status_code, 200)
        url = self.base + "/board/seat?" + urlencode(dict(pid="P001", **filters))
        response = self.client.post(url, data=dict(pid="P001", action="assign", vid="V001",
                                                  rev=self.snapshot()[1]))
        self.assertEqual(response.status_code, 303)
        params = parse_qs(urlsplit(response.location).query)
        for key, value in filters.items():
            self.assertEqual(params[key], [value])
        self.assertEqual(self.snapshot()[0]["assignments"]["P001"], "V001")
        detail = self.client.get(response.location).get_data(as_text=True)
        back = re.search(r'class="return-link" href="([^"]+)"', detail).group(1)
        self.assertEqual(parse_qs(urlsplit(unescape(back)).query),
                         {key: [value] for key, value in filters.items()})
        self.assertEqual(self.client.get(unescape(back)).status_code, 200)
        filters["from_time"], filters["to_time"] = "11:00", "09:00"
        invalid = self.client.get(self.base + "/board", query_string=filters).get_data(as_text=True)
        self.assertIn('id="time-error"', invalid)
        for value in ("11:00", "09:00", "P001", "timeline", "vacant"):
            self.assertIn(value, invalid)

    def test_position_search_combines_with_division_and_priority(self):
        seat = next(iter(self.snapshot()[0]["positions"].values()))
        filters = dict(q=seat["id"].lower(), division=seat["division"], priority=seat["priority"])
        response = self.client.get(self.base + "/positions", query_string=filters)
        self.assertIn("1 ditampilkan", response.get_data(as_text=True))
        filters["q"] = "tidak cocok"
        self.assertIn("0 ditampilkan", self.client.get(self.base + "/positions", query_string=filters).get_data(as_text=True))

    def test_views_queries_and_explanation(self):
        self.edit("P001", "assign", vid="V001")
        for view in ("table", "calendar", "timeline", "person", "division", "location"):
            with self.subTest(view=view):
                page = self.client.get(self.base + "/board", query_string={"view": view, "q": "Nara"})
                self.assertEqual(page.status_code, 200)
                self.assertIn("P001", page.get_data(as_text=True))
                self.assertNotIn("P002", page.get_data(as_text=True))
        detail = self.client.get(self.base + "/board/seat?pid=P001").get_data(as_text=True)
        self.assertIn("Dampak penempatan pada skor", detail)
        self.assertEqual(self.client.get(self.base + "/board/seat?pid=XXX").status_code, 404)

    def test_matrix_shortage_and_contiguous_availability(self):
        state = demo_state("langka", 5)
        state["volunteers"]["V001"]["availability"] = [[480, 525], [525, 570]]
        state["assignments"] = {}
        data = matrix_data(state)
        self.assertIn((480, "Interpretasi", 3, 1), data["deficits"])
        idx = data["windows"].index((480, 570))
        self.assertEqual(data["availability"]["V001"][idx], "Tersedia")
        self.assertEqual(self.client.get(self.base + "/matrix").status_code, 200)

    def test_bottleneck_graph_shows_actual_candidates_and_matching(self):
        with self.app.app_context():
            eid = store.create_event(demo_state("langka", 8, 42))
        page = self.client.get(f"/e/{eid}/matrix").get_data(as_text=True)
        self.assertIn("3 kursi berbagi 1 kandidat", page)
        for seat in ("P001", "P002", "P003"):
            self.assertIn(f'data-seat="{seat}" data-person="V001"', page)
        self.assertEqual(page.count('class="paired" data-seat='), 1)
        self.assertEqual(page.count('class="possible" data-seat='), 2)
        self.assertIn("Contoh pasangan lokal", page)

    def test_experiment_same_snapshot_then_solver_draft(self):
        url, future = self.submit("/lab/run", nodes=50, seconds=.5)
        future.result(timeout=10)
        self.assertEqual(self.client.get(url, follow_redirects=True).status_code, 200)
        state, _ = self.snapshot()
        self.assertEqual(state["benchmark_rev"], 1)
        self.assertEqual(len(state["benchmarks"]), 5)
        self.assertTrue(all(row["violations"] == 0 for row in state["benchmarks"]))
        self.assertEqual(state["assignments"], {})
        _, future = self.submit("/board/optimize", save="draft", method="improved")
        draft_id = future.result(timeout=10)
        self.assertTrue(draft_id)
        self.assertEqual(self.snapshot()[0]["assignments"], {})
        with self.app.app_context():
            self.assertEqual(len(store.drafts(self.eid)), 1)
        _, future = self.submit("/board/optimize", method="optimized", nodes=300)
        future.result(timeout=10)
        state, _ = self.snapshot()
        self.assertEqual(state["assignments"], state["last_run"]["assignment"])
        self.assertGreater(len(state["assignments"]), 0)

    def test_no_time_keeps_all_82_active_assignments_and_revision(self):
        state = demo_state("bentrok", 80, 42)
        state["assignments"] = solve(state, "improved", time_limit=5)["assignment"]
        self.assertEqual(len(state["assignments"]), 82)
        with self.app.app_context():
            self.eid = store.create_event(state)
        self.base = f"/e/{self.eid}"
        before = self.snapshot()
        url, future = self.submit("/board/optimize", method="optimized", seconds=0, save="active")
        self.assertIsNone(future.result(timeout=10))
        self.assertEqual(self.snapshot(), before)
        page = self.client.get(url, follow_redirects=True)
        self.assertIn("Jadwal aktif tetap dipertahankan", page.get_data(as_text=True))

    def test_slow_worker_cannot_replace_new_revision(self):
        entered, release = Event(), Event()

        def delayed(*args, **kwargs):
            entered.set()
            if not release.wait(timeout=5):
                raise RuntimeError("Pekerja tidak dilepaskan oleh pengujian")
            return solve(*args, **kwargs)

        with mock.patch("regujaga.web.board.solve", side_effect=delayed):
            url, future = self.submit("/board/optimize", method="greedy")
            try:
                self.assertTrue(entered.wait(3))
                self.assertEqual(self.client.get(url).headers["Refresh"], "1")
                self.edit("P001", "assign", vid="V002")
            finally:
                release.set()
            with self.assertRaises(ValueError):
                future.result(timeout=10)
        self.assertEqual(self.snapshot()[0]["assignments"], {"P001": "V002"})
        response = self.client.get(url, follow_redirects=True)
        self.assertIn("Hasil tidak diterapkan", response.get_data(as_text=True))
