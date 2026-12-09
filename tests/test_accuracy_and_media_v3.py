"""Regression tests: Data Accuracy Audit (A), Volunteer Avatar System (B), and Dynamic Event Map System (C)."""
import base64
import csv
import io
import json
from pathlib import Path
import struct
import tempfile
import unittest
import zlib

from PIL import Image

import _setup
from regujaga.datasets import demo_state
from regujaga.engine import solve
from regujaga.operations import record_recovery, recovery
from regujaga.web import create_app, store
from regujaga.web.dashboard import command_center_context, summarize
from regujaga.web.maps import MAP_PRESETS, resolve_map_config


def make_png(width=16, height=16, rgb=(23, 61, 40)):
    """Build a minimal valid PNG image in pure Python."""
    raw_rows = b"".join(b"\x00" + bytes(rgb) * width for _ in range(height))
    def chunk(kind, data):
        crc = zlib.crc32(kind + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", crc)
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(raw_rows)) + chunk(b"IEND", b"")


def make_jpeg(width=24, height=16, rgb=(23, 61, 40)):
    """Build a complete valid JPEG image using Pillow."""
    buf = io.BytesIO()
    Image.new("RGB", (width, height), rgb).save(buf, format="JPEG", quality=90)
    return buf.getvalue()


def make_webp(width=24, height=16, rgb=(23, 61, 40)):
    """Build a complete valid WebP image using Pillow."""
    buf = io.BytesIO()
    Image.new("RGB", (width, height), rgb).save(buf, format="WEBP", quality=90)
    return buf.getvalue()


class DataAccuracyAuditTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db = str(Path(self.tmp.name) / "audit.sqlite3")
        self.app = create_app({"DATABASE": self.db, "TESTING": True, "CSRF_ENABLED": False})
        self.client = self.app.test_client()

    def _event_with(self, positions, volunteers, assignments=None, incidents=None, attendance=None, name="Uji Akurasi"):
        state = store.empty_state(name)
        state.update(date="2026-12-10", location="Kampus", status="Ready", opens=480, closes=1080)
        state["positions"] = {p["id"]: p for p in positions}
        state["volunteers"] = {v["id"]: v for v in volunteers}
        state["assignments"] = dict(assignments or {})
        state["incidents"] = list(incidents or [])
        state["attendance"] = list(attendance or [])
        with self.app.app_context():
            return state, store.create_event(state)

    def _vol(self, vid, name, *, reserve=False, status="active", div="Operasional"):
        return dict(
            id=vid, name=name, division=div, skills={"Umum": 2}, preferences=[],
            availability=[[480, 1080]], max_tasks=4, max_minutes=600, rest=0,
            status=status, reserve=reserve, notes="",
        )

    def _pos(self, pid, start, end, *, priority="Normal", loc="Lobi", div="Operasional"):
        return dict(
            id=pid, name=f"Tugas {pid}", division=div, category="Operasional",
            location=loc, start=start, end=end, skills={"Umum": 1},
            priority=priority, notes="",
        )

    def test_critical_sparkline_never_uses_overall_coverage(self):
        # Session 1 (08:00-09:00): 1 Normal filled, 1 Critical EMPTY -> Overall 50%, Critical 0%
        # Session 2 (10:00-11:00): 1 Normal EMPTY, 1 Critical filled -> Overall 50%, Critical 100%
        vols = [self._vol("V1", "Alya"), self._vol("V2", "Bima")]
        seats = [
            self._pos("P1", 480, 540, priority="Normal", loc="Lobi"),
            self._pos("P2", 480, 540, priority="Critical", loc="Panggung"),
            self._pos("P3", 600, 660, priority="Normal", loc="Lobi"),
            self._pos("P4", 600, 660, priority="Critical", loc="Panggung"),
        ]
        state, eid = self._event_with(seats, vols, {"P1": "V1", "P4": "V2"})
        m = summarize(state)
        cc = command_center_context(state, m, eid=eid)

        self.assertEqual(m["coverage"], 50.0)
        self.assertEqual(m["critical_coverage"], 50.0)
        # Session bars overall are [50, 50], whereas critical sparkline MUST be [0.0, 100.0]
        self.assertEqual([s["pct"] for s in cc["session_bars"]], [50, 50])
        self.assertEqual([s["crit_pct"] for s in cc["critical_sparkline"]], [0.0, 100.0])

        html = self.client.get(f"/e/{eid}/").get_data(as_text=True)
        # In sparkline SVG: y = 37 - 29 * crit_pct/100 -> 0% is y=37.0, 100% is y=8.0
        self.assertIn("6.0,37.0 94.0,8.0", html)
        self.assertIn("S1 (08:00–09:00): 0/1 kritis · 0%", html)
        self.assertIn("S2 (10:00–11:00): 1/1 kritis · 100%", html)
        # Evaluasi Penjadwalan label must match critical coverage (not falsely say Kesiapan Cadangan)
        self.assertNotIn("<b>Kesiapan Cadangan</b>", html)
        self.assertIn("<b>Cakupan Posisi Kritis</b>", html)

    def test_sessions_without_critical_and_all_critical_empty(self):
        vols = [self._vol("V1", "Alya")]
        # Case A: Normal 100% filled, Critical 0% filled in same session
        seats_a = [
            self._pos("P1", 480, 540, priority="Normal"),
            self._pos("P2", 480, 540, priority="Critical"),
        ]
        state_a, eid_a = self._event_with(seats_a, vols, {"P1": "V1"})
        m_a = summarize(state_a)
        cc_a = command_center_context(state_a, m_a, eid=eid_a)
        self.assertEqual(m_a["coverage"], 50.0)
        self.assertEqual(m_a["critical_coverage"], 0.0)
        self.assertEqual(cc_a["critical_sparkline"][0]["crit_pct"], 0.0)

        # Case B: Session 1 has ONLY Normal (filled), Session 2 has NO critical -> NO critical positions at all
        seats_b = [self._pos("P1", 480, 540, priority="Normal"), self._pos("P2", 600, 660, priority="High")]
        state_b, eid_b = self._event_with(seats_b, vols, {"P1": "V1"})
        m_b = summarize(state_b)
        cc_b = command_center_context(state_b, m_b, eid=eid_b)
        self.assertIsNone(m_b["critical_coverage"])
        self.assertEqual(cc_b["critical_sparkline"], [])
        html_b = self.client.get(f"/e/{eid_b}/").get_data(as_text=True)
        self.assertIn("Belum ada posisi kritis pada acara ini", html_b)

    def test_all_filled_all_vacant_empty_event_and_csv_consistency(self):
        vols = [self._vol("V1", "Alya", reserve=True), self._vol("V2", "Bima")]
        seats = [
            self._pos("P1", 480, 540, priority="Critical", loc="Aula", div="Inti"),
            self._pos("P2", 600, 660, priority="Normal", loc="Lobi", div="Umum"),
        ]
        # 1. All filled
        state_full, eid_full = self._event_with(seats, vols, {"P1": "V1", "P2": "V2"})
        m_full = summarize(state_full)
        self.assertEqual(m_full["coverage"], 100.0)
        self.assertEqual(m_full["critical_coverage"], 100.0)
        self.assertEqual(m_full["vacant"], [])

        # Verify summary CSV matches summarize()
        csv_resp = self.client.get(f"/e/{eid_full}/reports?kind=summary&format=csv")
        rows = {r["Indikator"]: r["Nilai"] for r in csv.DictReader(io.StringIO(csv_resp.data.decode("utf-8-sig")))}
        self.assertEqual(rows["Cakupan posisi (%)"], "100.0")
        self.assertEqual(rows["Cakupan kritis (%)"], "100.0")
        self.assertEqual(rows["Total jam"], "2.0")

        # 2. All vacant
        state_vac, eid_vac = self._event_with(seats, vols, {})
        m_vac = summarize(state_vac)
        self.assertEqual(m_vac["coverage"], 0.0)
        self.assertEqual(m_vac["critical_coverage"], 0.0)
        self.assertEqual(m_vac["utilization"], 0.0)
        self.assertIsNone(m_vac["attendance_rate"])

        # 3. Empty event (no data)
        empty = store.empty_state("Kosong Total")
        with self.app.app_context():
            eid_empty = store.create_event(empty)
        self.assertEqual(self.client.get(f"/e/{eid_empty}/").status_code, 200)
        for kind in ("schedule", "vacancies", "volunteers", "divisions", "attendance", "incidents", "benchmark", "summary"):
            self.assertEqual(self.client.get(f"/e/{eid_empty}/reports?kind={kind}").status_code, 200)

    def test_cancellation_assignment_solver_and_recovery_consistency(self):
        state = demo_state("langka", 8, 42)
        state["assignments"] = solve(state, method="optimized", max_nodes=1000, time_limit=1.0)["assignment"]
        with self.app.app_context():
            eid = store.create_event(state)
        before_m = summarize(state)

        # Apply recovery after volunteer cancellation
        _, preview = recovery(state, {"type": "cancel", "vid": "V002"})
        recovered = record_recovery(state, {"type": "cancel", "vid": "V002"}, preview["plans"]["minimal"]["assignment"], "minimal", 1)
        with self.app.app_context():
            rev2 = store.save_event(eid, recovered, 1, "Terapkan pemulihan")
        after_m = summarize(recovered)
        self.assertEqual(after_m["cancelled"], before_m["cancelled"] + 1)
        self.assertEqual(after_m["active"], before_m["active"] - 1)
        self.assertEqual(after_m["filled"], len(recovered["assignments"]))

        # Verify Lab benchmark stale-revision warning appears when state advances after benchmark
        bench = solve(recovered, method="greedy")
        recovered["benchmarks"] = [{**bench, "violations": 0, "distribution": {}}]
        recovered["benchmark_rev"] = rev2
        recovered["benchmark_total"] = len(recovered["positions"])
        recovered["benchmark_limits"] = [100, 1.0]
        with self.app.app_context():
            rev3 = store.save_event(eid, recovered, rev2, "Simpan benchmark")
        lab_fresh = self.client.get(f"/e/{eid}/lab").get_data(as_text=True)
        self.assertNotIn("Jalankan ulang perbandingan untuk data terbaru", lab_fresh)
        recovered["positions"]["P999"] = self._pos("P999", 480, 540)
        with self.app.app_context():
            store.save_event(eid, recovered, rev3, "Tambah posisi baru")
        lab_stale = self.client.get(f"/e/{eid}/lab").get_data(as_text=True)
        self.assertIn("Jalankan ulang perbandingan untuk data terbaru", lab_stale)


class VolunteerAvatarSystemTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db = str(Path(self.tmp.name) / "avatars.sqlite3")
        self.app = create_app({"DATABASE": self.db, "TESTING": True, "CSRF_ENABLED": False})
        self.client = self.app.test_client()
        self.state = demo_state("langka", 8, 42)
        self.state["assignments"] = solve(self.state, method="optimized", max_nodes=1000, time_limit=1.0)["assignment"]
        # Ensure V001 has assignment and V008 has initial fallback
        with self.app.app_context():
            self.eid = store.create_event(self.state)

    def _post_and_close_multipart(self, client, *args, **kwargs):
        """Close Werkzeug's spooled request body after a multipart test request."""
        response = client.post(*args, **kwargs)
        request_stream = response.request.environ.get("wsgi.input")
        if hasattr(request_stream, "close"):
            request_stream.close()
        return response

    def test_upload_replace_persist_backup_restore_delete_and_security(self):
        png_a = make_png(24, 24, (20, 80, 40))
        png_b = make_png(32, 32, (160, 90, 40))

        # 1. Security rejections: SVG, fake extension, oversized, corrupt
        for bad_bytes, fname in [
            (b"<svg xmlns='http://www.w3.org/2000/svg'><script>alert(1)</script></svg>", "xss.png"),
            (png_a, "wrong.jpg"),
            (b"\x89PNG\r\n\x1a\ncorrupt", "bad.png"),
            (b"\x89PNG\r\n\x1a\n" + b"A" * (520 * 1024), "huge.png"),
        ]:
            with self.subTest(fname=fname):
                resp = self._post_and_close_multipart(
                    self.client,
                    f"/e/{self.eid}/volunteers/V008/photo",
                    data={"rev": 1, "action": "upload", "avatar_file": (io.BytesIO(bad_bytes), fname)},
                )
                self.assertEqual(resp.status_code, 400)

        # 2. Valid PNG upload for V008 (initially had no photo -> fallback initials)
        resp = self._post_and_close_multipart(
            self.client,
            f"/e/{self.eid}/volunteers/V008/photo",
            data={"rev": 1, "action": "upload", "avatar_file": (io.BytesIO(png_a), "v8.png")},
        )
        self.assertEqual(resp.status_code, 303)
        av_resp = self.client.get(f"/e/{self.eid}/volunteers/V008/avatar")
        self.assertEqual(av_resp.status_code, 200)
        self.assertEqual(av_resp.data, png_a)
        self.assertEqual(av_resp.headers.get("X-Content-Type-Options"), "nosniff")

        # 3. Replace photo & verify persistence across app restart (fresh create_app on same SQLite)
        resp2 = self._post_and_close_multipart(
            self.client,
            f"/e/{self.eid}/volunteers/V008/photo",
            data={"rev": 2, "action": "upload", "avatar_file": (io.BytesIO(png_b), "v8_new.png")},
        )
        self.assertEqual(resp2.status_code, 303)
        restarted_app = create_app({"DATABASE": self.db, "TESTING": True, "CSRF_ENABLED": False})
        restarted_client = restarted_app.test_client()
        self.assertEqual(restarted_client.get(f"/e/{self.eid}/volunteers/V008/avatar").data, png_b)

        # 4. Edit volunteer metadata preserves uploaded photo
        with restarted_app.app_context():
            cur, cur_rev = store.get_event(self.eid)
        v8 = cur["volunteers"]["V008"]
        skills_text = "; ".join(f"{k}:{val}" for k, val in v8["skills"].items())
        edit_resp = restarted_client.post(
            f"/e/{self.eid}/volunteers",
            data={
                "rev": cur_rev, "action": "edit", "id": "V008", "name": "Bayu Baru",
                "division": v8["division"], "skills": skills_text, "preferences": "",
                "availability": "08:00-18:00", "max_tasks": 2, "max_minutes": 240,
                "rest": 0, "status": "active", "notes": "Diperbarui",
            },
        )
        self.assertEqual(edit_resp.status_code, 302)
        self.assertEqual(restarted_client.get(f"/e/{self.eid}/volunteers/V008/avatar").data, png_b)

        # 5. Backup & restore into another empty event preserves custom photo
        backup_doc = restarted_client.get(f"/e/{self.eid}/backup?download=1").get_json()
        with restarted_app.app_context():
            other_eid = store.create_event(store.empty_state("Acara Restorasi"))
        prev = self._post_and_close_multipart(
            restarted_client,
            f"/e/{other_eid}/backup",
            data={"action": "preview", "rev": 1, "backup": (io.BytesIO(json.dumps(backup_doc).encode()), "b.json")},
        )
        self.assertEqual(prev.status_code, 200)
        import re
        token = re.search(rb'name="token" value="([\w-]+)"', prev.data)[1].decode()
        restored = restarted_client.post(f"/e/{other_eid}/backup", data={"action": "restore", "rev": 1, "token": token})
        self.assertEqual(restored.status_code, 302)
        self.assertEqual(restarted_client.get(f"/e/{other_eid}/volunteers/V008/avatar").data, png_b)

        # 6. Delete photo reverts to initial-based fallback
        with restarted_app.app_context():
            _, latest_rev = store.get_event(self.eid)
        del_resp = restarted_client.post(
            f"/e/{self.eid}/volunteers/V008/photo",
            data={"rev": latest_rev, "action": "remove"},
        )
        self.assertEqual(del_resp.status_code, 303)
        self.assertEqual(restarted_client.get(f"/e/{self.eid}/volunteers/V008/avatar").status_code, 404)

    def test_avatars_integrated_across_all_nine_areas(self):
        # Verify all 9 areas render circular .rj-avatar elements cleanly + drawer card endpoint works
        card = self.client.get(f"/e/{self.eid}/volunteers/V001/card")
        self.assertEqual(card.status_code, 200)
        card_json = card.get_json()
        self.assertEqual(card_json["id"], "V001")
        self.assertTrue(card_json["avatar"]["has_photo"])

        for url in [
            f"/e/{self.eid}/",                        # 1. Command Center
            f"/e/{self.eid}/volunteers",              # 2. Volunteer Management
            f"/e/{self.eid}/volunteers?profile=V001", # 9. Profile Drawer/View
            f"/e/{self.eid}/board",                   # 3. Schedule Board (table)
            f"/e/{self.eid}/board?view=timeline",     # 3. Schedule Board (timeline)
            f"/e/{self.eid}/board?view=person",       # 3. Schedule Board (person)
            f"/e/{self.eid}/board/seat?pid=P001",     # 4 & 8. Assignment Details & Candidate Selection
            f"/e/{self.eid}/attendance",              # 6. Attendance
        ]:
            with self.subTest(url=url):
                html = self.client.get(url).get_data(as_text=True)
                self.assertIn("rj-avatar", html)
                self.assertIn("volunteer-drawer", html)

        # 5 & 8. Chain Recovery & Candidate Selection on Incidents preview
        inc_html = self.client.post(
            f"/e/{self.eid}/incidents",
            data={"rev": 1, "type": "cancel", "vid": "V002"},
        ).get_data(as_text=True)
        self.assertIn("rj-avatar", inc_html)

        # 7. Reserve Planning (N-1 and Counterfactual)
        plan_n1 = self.client.post(f"/e/{self.eid}/planning", data={"rev": 1, "action": "resilience"}).get_data(as_text=True)
        self.assertIn("rj-avatar", plan_n1)
        plan_cf = self.client.post(
            f"/e/{self.eid}/planning",
            data={"rev": 1, "action": "counterfactual", "vid": "V001", "reserve_vid": "V007", "max_extra": "2"},
        ).get_data(as_text=True)
        self.assertIn("rj-avatar", plan_cf)


class DynamicEventMapTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db = str(Path(self.tmp.name) / "maps.sqlite3")
        self.app = create_app({"DATABASE": self.db, "TESTING": True, "CSRF_ENABLED": False})
        self.client = self.app.test_client()
        with self.app.app_context():
            self.eid_fest = store.create_event(demo_state("festival", 8, 42))
            self.eid_sem = store.create_event(demo_state("seminar", 8, 42))

    def test_all_seven_presets_exist_and_legacy_compatibility(self):
        static_root = Path(__file__).resolve().parents[1] / "src" / "regujaga" / "web" / "static"
        self.assertGreaterEqual(len(MAP_PRESETS), 7)
        for key in ("festival", "seminar", "konser", "olahraga", "pameran", "kampus", "sosial"):
            self.assertIn(key, MAP_PRESETS)
            img_path = static_root / MAP_PRESETS[key]["file"]
            self.assertTrue(img_path.is_file(), f"Missing preset asset {img_path}")
            self.assertGreater(img_path.stat().st_size, 10_000)

        # Legacy state without map_config works seamlessly and infers distinct presets per event
        self.assertEqual(resolve_map_config(self.eid_fest, demo_state("festival"))["preset"], "festival")
        self.assertEqual(resolve_map_config(self.eid_sem, demo_state("seminar"))["preset"], "seminar")

    def test_custom_map_upload_marker_coords_isolation_backup_and_delete(self):
        jpeg_map = make_jpeg(1600, 1000)

        # Reject invalid map upload (SVG / bad extension)
        bad = self.client.post(
            f"/e/{self.eid_fest}/map",
            data={"rev": 1, "action": "save", "map_file": (io.BytesIO(b"<svg/>"), "plan.svg")},
        )
        self.assertEqual(bad.status_code, 400)

        # Save custom map + custom relative markers on Festival event ONLY
        markers = json.dumps({"Lobi": {"x": 14.5, "y": 81.25}, "Aula": {"x": 63.0, "y": 24.5}})
        ok = self.client.post(
            f"/e/{self.eid_fest}/map",
            data={
                "rev": 1, "action": "save", "map_mode": "custom", "preset": "konser",
                "markers_json": markers,
                "map_file": (io.BytesIO(jpeg_map), "denah-fest.jpg"),
            },
        )
        self.assertEqual(ok.status_code, 302)

        fest_img = self.client.get(f"/e/{self.eid_fest}/map-image")
        self.assertEqual(fest_img.status_code, 200)
        self.assertEqual(fest_img.data, jpeg_map)
        self.assertEqual(fest_img.headers.get("X-Content-Type-Options"), "nosniff")

        # Event isolation: Seminar event MUST NOT receive Festival's custom image or markers
        self.assertEqual(self.client.get(f"/e/{self.eid_sem}/map-image").status_code, 404)
        fest_html = self.client.get(f"/e/{self.eid_fest}/").get_data(as_text=True)
        sem_html = self.client.get(f"/e/{self.eid_sem}/").get_data(as_text=True)
        self.assertIn("left:14.5%;top:81.25%", fest_html)
        self.assertIn("aspect-ratio: 1600 / 1000;", fest_html)
        self.assertIn("Peta skematis", fest_html)
        self.assertIn("/static/assets/maps/seminar.jpg", sem_html)
        self.assertNotIn("left:14.5%;top:81.25%", sem_html)

        # Backup & restore preserves custom map & markers
        backup_doc = self.client.get(f"/e/{self.eid_fest}/backup?download=1").get_json()
        self.assertEqual(backup_doc["event"]["map_config"]["markers"]["Lobi"], {"x": 14.5, "y": 81.25})
        with self.app.app_context():
            clone_eid = store.create_event(store.empty_state("Tujuan Backup"))
        prev = self.client.post(
            f"/e/{clone_eid}/backup",
            data={"action": "preview", "rev": 1, "backup": (io.BytesIO(json.dumps(backup_doc).encode()), "m.json")},
        )
        import re
        token = re.search(rb'name="token" value="([\w-]+)"', prev.data)[1].decode()
        self.client.post(f"/e/{clone_eid}/backup", data={"action": "restore", "rev": 1, "token": token})
        self.assertEqual(self.client.get(f"/e/{clone_eid}/map-image").data, jpeg_map)

        # Delete clone event permanently and verify complete cleanup while Festival & Seminar remain
        with self.app.app_context():
            _, clone_rev = store.get_event(clone_eid)
        del_ev = self.client.post(
            f"/e/{clone_eid}/settings",
            data={"rev": clone_rev, "action": "delete", "confirmed": "yes"},
        )
        self.assertEqual(del_ev.status_code, 302)
        self.assertEqual(self.client.get(f"/e/{clone_eid}/").status_code, 404)
        self.assertEqual(self.client.get(f"/e/{self.eid_fest}/").status_code, 200)
        self.assertEqual(self.client.get(f"/e/{self.eid_sem}/").status_code, 200)

    def test_real_image_decode_rejects_corrupt_truncated_bomb_and_strips_exif(self):
        good_png = make_png(24, 24, (30, 90, 50))
        good_jpg = make_jpeg(40, 20, (40, 100, 60))
        good_webp = make_webp(24, 24, (40, 100, 60))

        # 1. Header-only fake JPEG (old broken fixture style) MUST be rejected
        sof0 = struct.pack(">BHHB", 8, 16, 24, 1) + b"\x01\x11\x00"
        header_only_jpg = b"\xff\xd8\xff\xc0" + struct.pack(">H", len(sof0) + 2) + sof0 + b"\xff\xd9"

        # 2. Valid headers with truncated or corrupted pixel payloads MUST be rejected
        trunc_png = good_png[:-10]
        trunc_jpg = good_jpg[:-12]
        trunc_webp = good_webp[:-10]

        def png_chunk(kind, data):
            crc = zlib.crc32(kind + data) & 0xFFFFFFFF
            return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", crc)

        ihdr_valid = struct.pack(">IIBBBBB", 16, 16, 8, 2, 0, 0, 0)
        corrupt_png_idat = b"\x89PNG\r\n\x1a\n" + png_chunk(b"IHDR", ihdr_valid) + png_chunk(b"IDAT", b"corrupt-zlib-stream") + png_chunk(b"IEND", b"")
        corrupt_webp = good_webp[:16] + b"\x00" * 16

        # 3. Decompression bomb (header declares 50000 x 50000) MUST be rejected
        ihdr_bomb = struct.pack(">IIBBBBB", 50000, 50000, 8, 2, 0, 0, 0)
        bomb_png = b"\x89PNG\r\n\x1a\n" + png_chunk(b"IHDR", ihdr_bomb) + png_chunk(b"IDAT", zlib.compress(b"\x00" * 16)) + png_chunk(b"IEND", b"")

        for label, payload, fname in [
            ("header_only_jpg", header_only_jpg, "fake.jpg"),
            ("trunc_png", trunc_png, "trunc.png"),
            ("trunc_jpg", trunc_jpg, "trunc.jpg"),
            ("trunc_webp", trunc_webp, "trunc.webp"),
            ("corrupt_png_idat", corrupt_png_idat, "corrupt.png"),
            ("corrupt_webp", corrupt_webp, "corrupt.webp"),
            ("bomb_png", bomb_png, "bomb.png"),
        ]:
            with self.subTest(case=label):
                resp = self.client.post(
                    f"/e/{self.eid_fest}/map",
                    data={"rev": 1, "action": "save", "map_mode": "custom", "map_file": (io.BytesIO(payload), fname)},
                )
                self.assertEqual(resp.status_code, 400)

        # 4. EXIF metadata (camera/software/orientation=6) MUST be stripped and orientation transposed
        im = Image.new("RGB", (40, 20), (20, 80, 40))
        exif = im.getexif()
        exif[274] = 6  # Rotate 90 CW -> transposed to 20x40
        exif[271] = "PrivateCamera"
        exif[305] = "PrivateGPSApp"
        exif_buf = io.BytesIO()
        im.save(exif_buf, format="JPEG", exif=exif)
        ok_exif = self.client.post(
            f"/e/{self.eid_sem}/map",
            data={
                "rev": 1, "action": "save", "map_mode": "custom", "preset": "seminar",
                "map_file": (io.BytesIO(exif_buf.getvalue()), "exif-map.jpg"),
            },
        )
        self.assertEqual(ok_exif.status_code, 302)
        served = self.client.get(f"/e/{self.eid_sem}/map-image")
        self.assertEqual(served.status_code, 200)
        with Image.open(io.BytesIO(served.data)) as clean_img:
            clean_img.load()
            self.assertEqual(clean_img.size, (20, 40))
            self.assertEqual(dict(clean_img.getexif()), {})
            self.assertNotIn("exif", clean_img.info)

        # 5. NaN / malformed marker coordinates MUST be rejected cleanly with 400
        with self.app.app_context():
            _, sem_rev = store.get_event(self.eid_sem)
        bad_markers = self.client.post(
            f"/e/{self.eid_sem}/map",
            data={"rev": sem_rev, "action": "save", "markers_json": '{"Lobi": {"x": null, "y": 50}}'},
        )
        self.assertEqual(bad_markers.status_code, 400)


if __name__ == "__main__":
    unittest.main()
