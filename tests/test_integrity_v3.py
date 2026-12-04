"""Regresi lintas modul berdasarkan kegagalan tugas nyata pada audit V2."""
from contextlib import closing
from copy import deepcopy
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest

import _setup
from regujaga import operations
from regujaga.engine import solve, validate
from regujaga.web import create_app, store
from regujaga.web.dashboard import report_data, summarize


def roster():
    state = store.empty_state("Acara uji")
    state["volunteers"]["A"] = dict(id="A", name="Ayu", division="Acara", skills={"Layanan": 1},
                                    preferences=[], availability=[[480, 1020]], max_tasks=3,
                                    max_minutes=200, rest=10, reserve=False, status="active", notes="")
    for pid, start in (("P1", 480), ("P2", 660), ("P3", 840)):
        state["positions"][pid] = dict(id=pid, name="Layanan", division="Acara", location="Aula",
                                       start=start, end=start + 60, skills={"Layanan": 1}, priority="High", notes="")
        state["assignments"][pid] = "A"
    return state


class IntegrityV3Test(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.db = Path(tmp.name) / "s.db"
        self.app = create_app({"DATABASE": str(self.db), "TESTING": True, "CSRF_ENABLED": False})
        ctx = self.app.app_context()
        ctx.push()
        self.addCleanup(ctx.pop)
        self.eid = store.create_event(roster())

    def checkout(self, state):
        operations.mark_attendance(state, "P1", "A", "present", "2026-12-02T08:00:00+07:00")
        operations.mark_attendance(state, "P1", "A", "out", "2026-12-02T09:00:00+07:00")

    def test_completed_shift_survives_day_cancellation_and_scoped_absence(self):
        current = roster()
        self.checkout(current)
        store.save_event(self.eid, current, 1, "Checkout")
        for data, expected in (({"type": "cancel", "vid": "A"}, {"P1": "A"}),
                               ({"type": "absent", "vid": "A", "scope_pid": "P2"}, {"P1": "A", "P3": "A"})):
            with self.subTest(data=data):
                altered, preview = operations.recovery(current, data)
                self.assertNotIn("P1", preview["affected"])
                for mode, plan in preview["plans"].items():
                    self.assertEqual(plan["assignment"], expected)
                    final = operations.record_recovery(current, data, plan["assignment"], mode, 2)
                    self.assertEqual(validate(final, final["assignments"]), [])
                    rows = [r for r in final["attendance"] if r["pid"] == "P1"]
                    self.assertEqual([(r["status"], r["minutes"]) for r in rows], [("present", 60)])
                    headers, report = report_data("attendance", final, summarize(final))
                    self.assertIn(("P1", "A", "present", rows[0]["check_in"], rows[0]["check_out"], 60), report)
                    store.validate_state(final)

    def test_legacy_checkout_freezes_matched_owner_and_restore_checks_actuals(self):
        state = roster()
        self.checkout(state)
        state.pop("completed")  # snapshot ReguJaga 2
        e = store.create_event(state)
        state["volunteers"]["A"].update(status="absent")
        state["assignments"] = {"P1": "A"}
        store.save_event(e, state, 1, "Kehadiran berubah")
        actual, rev = store.get_event(e)
        self.assertEqual(solve(actual)["assignment"], {"P1": "A"})
        with self.assertRaises(ValueError):
            store.stage_import(e, roster(), rev)
        self.assertEqual(store.get_event(e)[1], rev)

    def test_open_checkin_never_gains_an_absent_row(self):
        state = roster()
        operations.mark_attendance(state, "P1", "A", "present")
        with self.assertRaisesRegex(ValueError, "check-in"):
            operations.incident_state(state, {"type": "absent", "vid": "A", "scope_pid": "P1"})
        final = operations.record_recovery(state, {"type": "cancel", "vid": "A"}, {}, "minimal", 1)
        self.assertEqual([r["status"] for r in final["attendance"] if r["pid"] == "P1"], ["present"])
        operations.mark_attendance(final, "P1", "A", "out")
        self.assertNotIn("P1", final["completed"])

    def test_removed_codes_cannot_be_reused_on_create_or_backup_preview(self):
        original = roster()
        empty = store.empty_state("Acara uji")
        store.save_event(self.eid, empty, 1, "Hapus roster")
        state, rev = store.get_event(self.eid)
        self.assertEqual(state["retired_ids"], {"positions": ["P1", "P2", "P3"], "volunteers": ["A"]})
        for key, code in (("positions", "P1"), ("volunteers", "A")):
            attempt = deepcopy(empty)
            attempt[key][code] = original[key][code]
            with self.subTest(key=key):
                with self.assertRaisesRegex(ValueError, "ID arsip"):
                    store.save_event(self.eid, attempt, rev, "ID digunakan ulang")
                with self.assertRaisesRegex(ValueError, "ID arsip"):
                    store.stage_import(self.eid, attempt, rev)
        second_event = store.create_event(original)
        self.assertEqual(store.get_event(second_event)[0], original)

    def test_backup_different_person_with_current_code_needs_empty_event(self):
        backup = roster()
        backup["volunteers"]["A"]["name"] = "Budi"
        with self.assertRaisesRegex(ValueError, "nama berbeda"):
            store.stage_import(self.eid, backup, 1)
        target = store.create_event(store.empty_state("Pemulihan"))
        token = store.stage_import(target, backup, 1)
        store.apply_import(target, token, 1)
        self.assertEqual(store.get_event(target)[0], backup)

    def test_legacy_recycled_id_cannot_restore_or_propose_old_schedule(self):
        # Riwayat V2 asli sebelum larangan reuse. Empat kolom sesuai skema V2.
        empty = store.empty_state("Acara uji")
        reused = roster()
        reused["volunteers"]["A"]["name"] = "Budi"
        reused["assignments"] = {}
        with store.connection(write=True) as db:
            for rev, entry in ((2, empty), (3, reused)):
                db.execute("INSERT INTO versions(event_id,rev,reason,payload) VALUES(?,?,?,?)",
                           (self.eid, rev, "Riwayat V2", json.dumps(entry)))
            db.execute("UPDATE events SET rev=3 WHERE id=?", (self.eid,))
        for action in ("restore", "draft"):
            res = self.app.test_client().post(f"/e/{self.eid}/history",
                                              data={"action": action, "source": 1, "rev": 3})
            self.assertEqual(res.status_code, 400)
        self.assertEqual(store.get_event(self.eid)[0]["assignments"], {})
        from regujaga.web.roster import assignment_history
        self.assertEqual(assignment_history(self.eid, "A"), [])
        reused["assignments"] = {"P1": "A"}
        store.save_event(self.eid, reused, 3, "Penugasan Budi")
        self.assertEqual([(rev, added, removed) for rev, _, added, removed
                          in assignment_history(self.eid, "A")], [(4, ["P1"], [])])

    def test_withdrawn_requirement_closes_without_credit(self):
        state = roster()
        state["incidents"] = [dict(id="I1", status="open", affected=["P1", "P3"], remaining=["P3"])]
        del state["positions"]["P3"], state["assignments"]["P3"]
        self.assertEqual(operations.close_incident(state, "I1"), ["P3"])
        closed = state["incidents"][0]
        self.assertEqual((closed["recovered"], closed["withdrawn"], closed["status"]), (["P1"], ["P3"], "resolved"))
        self.assertEqual(summarize(state)["recovery_rate"], 50.0)

    def test_wrong_database_same_version_fails_during_startup(self):
        path = self.db.parent / "keuangan.db"
        with closing(sqlite3.connect(path)) as db, db:
            db.execute("CREATE TABLE transaksi(nilai INTEGER)")
            db.execute("INSERT INTO transaksi VALUES(120)")
            db.execute("PRAGMA user_version=1")
        previous = path.read_bytes()
        with self.assertRaisesRegex(ValueError, "Skema SQLite"):
            create_app({"TESTING": True, "DATABASE": str(path)})
        self.assertEqual(path.read_bytes(), previous)
