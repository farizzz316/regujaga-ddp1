"""Uji transaksi nyata dengan koneksi terpisah dan berkas SQLite sementara."""
import io
import json
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
import unittest

import _setup
from regujaga.datasets import demo_state
from regujaga.web import create_app, store


class StoreTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = str(Path(self.tmp.name) / "test.db")
        self.app = create_app(dict(DATABASE=self.path, TESTING=True, CSRF_ENABLED=False))
        ctx = self.app.app_context()
        ctx.push()
        self.addCleanup(ctx.pop)
        self.state = demo_state()
        self.eid = store.create_event(self.state)
        self.other = store.create_event(store.empty_state("Acara lain"))
        self.client = self.app.test_client()

    def test_schema_reopen_and_fk(self):
        store.init_db()
        self.assertEqual(store.get_event(self.eid), (self.state, 1))
        with self.assertRaises(sqlite3.IntegrityError):
            with store.connection(write=True) as db:
                db.execute("INSERT INTO versions VALUES(9999,1,'alasan','waktu','{}')")
        self.assertEqual(len(store.list_events()), 2)
        with store.connection(write=True) as db:
            db.execute("PRAGMA user_version=99")
        with self.assertRaises(ValueError):
            store.init_db()

    def test_rollback_even_after_snapshot_insert(self):
        with store.connection(write=True) as db:
            db.execute("""CREATE TRIGGER fail_update BEFORE UPDATE ON events
                          BEGIN SELECT RAISE(ABORT,'uji rollback'); END""")
        with self.assertRaises(sqlite3.IntegrityError):
            store.save_event(self.eid, self.state, 1, "Perubahan")
        self.assertEqual([v["rev"] for v in store.history(self.eid)], [1])
        self.assertEqual(store.get_event(self.eid)[1], 1)

    def test_concurrent_writers_only_one_wins(self):
        gate = Barrier(2)
        def update(name):
            with self.app.app_context():
                state, rev = store.get_event(self.eid)
                gate.wait(timeout=5)
                state["name"] = name
                try:
                    return store.save_event(self.eid, state, rev, "Ubah nama")
                except ValueError:
                    return "stale"
        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertCountEqual(pool.map(update, ("Seminar A", "Seminar B")), [2, "stale"])
        self.assertEqual(len(store.history(self.eid)), 2)
        self.assertEqual(store.version(self.eid, 1)["name"], self.state["name"])

    def test_restore_schedule_checks_current_rules(self):
        state, rev = store.get_event(self.eid)
        pid, vid = next(iter(state["assignments"].items()))
        state["assignments"] = {p: v for p, v in state["assignments"].items() if v != vid}
        state["volunteers"][vid]["status"] = "cancelled"
        store.save_event(self.eid, state, rev, "Pembatalan")
        with self.assertRaises(ValueError):
            store.restore_schedule(self.eid, 1, 2)
        self.assertNotIn(pid, store.get_event(self.eid)[0]["assignments"])
        self.assertEqual(store.get_event(self.other)[1], 1)
        with self.assertRaises(LookupError):
            store.version(self.other, 2)

    def test_drafts_are_isolated_and_check_revisions(self):
        proposal = self.state["assignments"].copy()
        removed = next(iter(proposal))
        proposal.pop(removed)
        did = store.create_draft(self.eid, proposal, {}, 1, "Alternatif")
        self.assertEqual(store.get_event(self.eid)[0]["assignments"], self.state["assignments"])
        with self.assertRaises(LookupError):
            store.process_draft(self.other, did, 1, True)
        preview = self.client.get(f"/e/{self.eid}/history?draft={did}")
        self.assertIn(b"Setujui draf ini", preview.data)
        self.assertIn(removed.encode(), preview.data)
        self.assertEqual(self.client.get(f"/e/{self.other}/history?draft={did}").status_code, 404)
        self.client.post(f"/e/{self.eid}/history", data=dict(action="approve", draft_id=did, rev=1))
        self.assertEqual(store.get_event(self.eid)[0]["assignments"], proposal)
        did = store.create_draft(self.eid, proposal, {}, 2, "Simpan")
        store.restore_schedule(self.eid, 1, 2)
        with self.assertRaises(ValueError):
            store.process_draft(self.eid, did, 3, True)
        store.process_draft(self.eid, did, 3, False)
        self.assertFalse(store.drafts(self.eid))

    def test_backup_web_round_trip_and_token_replay(self):
        path = f"/e/{self.eid}/backup"
        result = self.client.get(path + "?download=1").get_json()
        result["event"]["name"] = "Nama dipulihkan"
        res = self.client.post(path, data=dict(action="preview", rev=1, backup=(
            io.BytesIO(json.dumps(result).encode()), "dari-ketua.json")))
        self.assertEqual(res.status_code, 200)
        self.assertEqual(store.get_event(self.eid)[1], 1)
        token = re.search(rb'name="token" value="([\w-]+)"', res.data)[1].decode()
        for other in [self.other, self.eid, self.eid]:
            response = self.client.post(f"/e/{other}/backup", data=dict(action="restore", rev=1, token=token))
            if response.status_code == 302:
                self.assertEqual(other, self.eid)
            else:
                self.assertEqual(response.status_code, 400)
        self.assertEqual(store.get_event(self.eid)[0], result["event"])
        self.assertEqual(store.get_event(self.eid)[1], 2)
        self.assertEqual(store.get_event(self.other)[1], 1)

    def test_backup_refuses_incomplete_schema_even_at_supported_version(self):
        with store.connection(write=True) as db:
            db.execute("DROP TABLE schedule_drafts")
        dest = Path(self.tmp.name) / "invalid-backup.sqlite3"
        script = Path(__file__).resolve().parents[1] / "scripts" / "backup_db.py"
        result = subprocess.run([sys.executable, str(script), self.path, str(dest)],
                                capture_output=True, text=True, timeout=10)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("schedule_drafts", result.stderr)
        self.assertFalse(dest.exists())

    def test_schema_rejects_missing_primary_and_foreign_keys(self):
        with store.connection(write=True) as db:
            db.execute("PRAGMA foreign_keys=OFF")
            db.execute("ALTER TABLE schedule_drafts RENAME TO schedule_drafts_original")
            db.execute("""CREATE TABLE schedule_drafts (
                id INTEGER, event_id INTEGER, base_rev INTEGER, reason TEXT, payload TEXT
            )""")

        with self.assertRaisesRegex(ValueError, "Kunci utama tabel schedule_drafts"):
            store.init_db()

        # Once the primary key is restored, the absent event/revision relation
        # must also be detected rather than allowing orphan drafts.
        with store.connection(write=True) as db:
            db.execute("DROP TABLE schedule_drafts")
            db.execute("""CREATE TABLE schedule_drafts (
                id INTEGER PRIMARY KEY, event_id INTEGER NOT NULL,
                base_rev INTEGER NOT NULL, reason TEXT NOT NULL, payload TEXT NOT NULL
            )""")
        with self.assertRaisesRegex(ValueError, "Relasi tabel schedule_drafts"):
            store.init_db()

    def test_schema_rejects_split_composite_foreign_keys(self):
        malformed_tables = {
            "events": """CREATE TABLE events (
                id INTEGER PRIMARY KEY, rev INTEGER NOT NULL, name TEXT NOT NULL, status TEXT NOT NULL,
                FOREIGN KEY(id) REFERENCES versions(event_id),
                FOREIGN KEY(rev) REFERENCES versions(rev)
            )""",
            "schedule_drafts": """CREATE TABLE schedule_drafts (
                id INTEGER PRIMARY KEY,
                event_id INTEGER NOT NULL REFERENCES versions(event_id),
                base_rev INTEGER NOT NULL REFERENCES versions(rev),
                reason TEXT NOT NULL, payload TEXT NOT NULL
            )""",
            "import_previews": """CREATE TABLE import_previews (
                token TEXT PRIMARY KEY,
                event_id INTEGER NOT NULL REFERENCES versions(event_id),
                base_rev INTEGER NOT NULL REFERENCES versions(rev),
                expires INTEGER NOT NULL, payload TEXT NOT NULL
            )""",
            "versions": """CREATE TABLE versions (
                event_id INTEGER NOT NULL REFERENCES schedule_drafts(id),
                rev INTEGER NOT NULL, reason TEXT NOT NULL,
                created TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
                payload TEXT NOT NULL, PRIMARY KEY(event_id,rev)
            )""",
        }
        for table, replacement in malformed_tables.items():
            with self.subTest(table=table), tempfile.TemporaryDirectory() as folder:
                db = sqlite3.connect(Path(folder) / "malformed.db")
                try:
                    for statement in store.SCHEMA.split(";"):
                        if statement.strip():
                            db.execute(statement)
                    db.execute("PRAGMA user_version=1")
                    db.execute(f"DROP TABLE {table}")
                    db.execute(replacement)
                    with self.assertRaisesRegex(ValueError, f"Relasi tabel {table}"):
                        store.validate_database_schema(db)
                finally:
                    db.close()

    def test_schema_accepts_valid_composite_foreign_keys_and_deferred_event_fk(self):
        with store.connection() as db:
            store.validate_database_schema(db)
            event_fk = db.execute("PRAGMA foreign_key_list(events)").fetchall()
            self.assertEqual([(row[0], row[1], row[3], row[4]) for row in event_fk],
                             [(0, 0, "id", "event_id"), (0, 1, "rev", "rev")])

            # The events → versions reference is intentionally deferred: a
            # new event and its first version are inserted in one transaction.
            db.execute("SAVEPOINT verify_deferred_event_fk")
            try:
                db.execute("INSERT INTO events(id,rev,name,status) VALUES(10001,1,'uji','Draft')")
                db.execute("INSERT INTO versions(event_id,rev,reason,payload) VALUES(10001,1,'uji','{}')")
            finally:
                db.execute("ROLLBACK TO verify_deferred_event_fk")
                db.execute("RELEASE verify_deferred_event_fk")

    def test_online_backup_keeps_versions_and_refuses_overwrite(self):
        store.save_event(self.eid, self.state, 1, "Uji cadangan basis data")
        dest = Path(self.tmp.name) / "salinan.sqlite3"
        script = Path(__file__).resolve().parents[1] / "scripts" / "backup_db.py"
        args = [sys.executable, str(script), self.path, str(dest)]
        first = subprocess.run(args, capture_output=True, text=True, timeout=10)
        self.assertEqual(first.returncode, 0, first.stderr)
        unchanged = dest.read_bytes()
        self.assertNotEqual(subprocess.run(args, capture_output=True, timeout=10).returncode, 0)
        self.assertEqual(dest.read_bytes(), unchanged)
        self.app.config["DATABASE"] = str(dest)
        self.assertEqual(store.get_event(self.eid), (self.state, 2))
        self.assertEqual([v["rev"] for v in store.history(self.eid)], [2, 1])

    def test_online_backup_includes_committed_wal_and_excludes_uncommitted_changes(self):
        dest = Path(self.tmp.name) / "wal-backup.sqlite3"
        script = Path(__file__).resolve().parents[1] / "scripts" / "backup_db.py"
        writer = sqlite3.connect(self.path)
        self.addCleanup(writer.close)
        self.assertEqual(writer.execute("PRAGMA journal_mode=WAL").fetchone()[0], "wal")
        writer.execute("PRAGMA wal_autocheckpoint=0")
        reader = sqlite3.connect(self.path)
        self.addCleanup(reader.close)
        reader.execute("BEGIN")
        reader.execute("SELECT rev FROM events").fetchall()
        store.save_event(self.eid, self.state, 1, "Revisi sudah commit")
        self.assertGreater(Path(self.path + "-wal").stat().st_size, 0)

        writer.execute("UPDATE events SET name=? WHERE id=?", ("Belum commit", self.eid))
        try:
            result = subprocess.run([sys.executable, str(script), self.path, str(dest)],
                                    capture_output=True, text=True, timeout=10)
            self.assertEqual(result.returncode, 0, result.stderr)
        finally:
            writer.rollback()

        self.app.config["DATABASE"] = str(dest)
        self.assertEqual(store.get_event(self.eid), (self.state, 2))
        self.assertEqual(store.get_event(self.other)[1], 1)
        self.assertEqual(next(e["name"] for e in store.list_events() if e["id"] == self.eid),
                         self.state["name"])

    def test_derived_metadata_is_validated_for_restore(self):
        from regujaga.engine import solve
        run = solve(self.state, method="greedy")
        for modified in ({"elapsed": "cepat"}, {"status": []}, {"score": [{}]}):
            with self.subTest(modified=modified), self.assertRaises(ValueError):
                store.stage_import(self.eid, dict(self.state, last_run={**run, **modified}), 1)
        valid = dict(self.state, last_run=run, benchmarks=[{**run, "violations": 0, "distribution": {}}],
                     benchmark_total=len(self.state["positions"]), benchmark_rev=1, benchmark_limits=[100, 1.0])
        token = store.stage_import(self.eid, valid, 1)
        store.apply_import(self.eid, token, 1)
        self.assertEqual(store.get_event(self.eid)[0]["last_run"], run)
        self.assertEqual(self.client.get(f"/e/{self.eid}/lab").status_code, 200)

    def test_malformed_backup_rejected_before_preview(self):
        for payload in [b'{"format":"missing"}', b'{"x":1,"x":2}', b'{"format":NaN}',
                        json.dumps({"format":"regujaga.event.v1","event":dict(self.state, attendance=[{}])}).encode(),
                        json.dumps({"format":"regujaga.event.v1","event":dict(self.state, benchmarks="bad")}).encode()]:
            response = self.client.post(f"/e/{self.eid}/backup", data={
                "action":"preview","rev":1,"backup":(io.BytesIO(payload),"test.json")})
            self.assertEqual(response.status_code, 400)
        self.assertEqual(store.get_event(self.eid)[1], 1)

    def test_diff_and_valid_restore(self):
        state, rev = store.get_event(self.eid)
        state["assignments"] = {}
        state["location"] = "Aula baru"
        store.save_event(self.eid, state, rev, "Kosongkan")
        page = self.client.get(f"/e/{self.eid}/history?from=1&to=2")
        self.assertIn(next(iter(self.state["assignments"])).encode(), page.data)
        self.client.post(f"/e/{self.eid}/history", data=dict(action="restore", source=1, rev=2))
        restored, rev = store.get_event(self.eid)
        self.assertEqual(restored["assignments"], self.state["assignments"])
        self.assertEqual((restored["location"], rev), ("Aula baru", 3))
