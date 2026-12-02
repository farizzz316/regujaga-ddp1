"""Penyimpanan agregat acara. Setiap perubahan menghasilkan satu revisi atomik."""
from contextlib import contextmanager
from datetime import date, datetime
import json
from math import isfinite
from pathlib import Path
import secrets
import sqlite3
import time

from flask import current_app

SCHEMA_VERSION = 1
SCHEMA = """
CREATE TABLE events (
    id INTEGER PRIMARY KEY,
    rev INTEGER NOT NULL CHECK(rev >= 1),
    name TEXT NOT NULL,
    status TEXT NOT NULL,
    FOREIGN KEY(id,rev) REFERENCES versions(event_id,rev) DEFERRABLE INITIALLY DEFERRED
);
CREATE TABLE versions (
    event_id INTEGER NOT NULL REFERENCES events(id),
    rev INTEGER NOT NULL CHECK(rev >= 1),
    reason TEXT NOT NULL,
    created TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
    payload TEXT NOT NULL,
    PRIMARY KEY(event_id,rev)
);
CREATE TABLE schedule_drafts (
    id INTEGER PRIMARY KEY,
    event_id INTEGER NOT NULL,
    base_rev INTEGER NOT NULL,
    reason TEXT NOT NULL,
    payload TEXT NOT NULL,
    FOREIGN KEY(event_id,base_rev) REFERENCES versions(event_id,rev)
);
CREATE INDEX drafts_by_event ON schedule_drafts(event_id);
CREATE TABLE import_previews (
    token TEXT PRIMARY KEY,
    event_id INTEGER NOT NULL,
    base_rev INTEGER NOT NULL,
    expires INTEGER NOT NULL,
    payload TEXT NOT NULL,
    FOREIGN KEY(event_id,base_rev) REFERENCES versions(event_id,rev)
);
"""
EVENT_STATUSES = ("Draft", "Ready", "Ongoing", "Completed", "Archived")


@contextmanager
def connection(*, write=False):
    db = sqlite3.connect(current_app.config["DATABASE"], timeout=10, isolation_level=None)
    db.row_factory = sqlite3.Row
    try:
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("BEGIN IMMEDIATE" if write else "BEGIN")
        yield db
        db.commit()
    except BaseException:
        db.rollback()
        raise
    finally:
        db.close()


def init_db():
    path = Path(current_app.config["DATABASE"])
    path.parent.mkdir(parents=True, exist_ok=True)
    with connection(write=True) as db:
        version = db.execute("PRAGMA user_version").fetchone()[0]
        if version == SCHEMA_VERSION:
            return
        if version or db.execute("SELECT 1 FROM sqlite_master WHERE name NOT LIKE 'sqlite_%'").fetchone():
            raise ValueError("Skema SQLite tidak dikenali. Gunakan basis data ReguJaga yang sesuai.")
        # executescript() dapat melakukan COMMIT implisit pada beberapa versi Python.
        for statement in SCHEMA.split(";"):
            if statement.strip():
                db.execute(statement)
        db.execute("PRAGMA user_version=1")


def empty_state(name):
    return dict(name=name, date="", location="", description="", status="Draft",
                divisions=[], categories=[], opens=0, closes=1440, travel=0,
                volunteers={}, positions={}, assignments={}, locks={}, incidents=[], attendance=[])


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _text(value, field, nonempty=False):
    _require(isinstance(value, str) and (not nonempty or value.strip()), f"{field} harus berupa teks yang sesuai.")


def _number(value, field, limit=None):
    _require(type(value) is int and value >= 0 and (limit is None or value <= limit),
             f"Nilai {field} di luar rentang.")


def _list(value, field):
    _require(isinstance(value, list), f"{field} harus berupa daftar.")


def _labels(value, field):
    _list(value, field)
    for item in value:
        _text(item, field, True)


def _interval(start, end):
    _number(start, "mulai", 1440)
    _number(end, "selesai", 1440)
    _require(start < end, "Awal interval harus mendahului akhir.")


def _mapping(value, field):
    _require(isinstance(value, dict), f"{field} harus berupa objek.")


def _skills(skills):
    _mapping(skills, "keterampilan")
    for skill, level in skills.items():
        _text(skill, "nama keterampilan", True)
        _number(level, "level", 5)
        _require(level >= 1, "Level keterampilan harus 1–5.")


def validate_state(state):
    from ..engine import validate
    _mapping(state, "acara")
    _text(state.get("name"), "Nama acara", True)
    for key in ("location", "description", "date"):
        _text(state.get(key), key)
    if state["date"]:
        try:
            date.fromisoformat(state["date"])
        except ValueError as exc:
            raise ValueError("Tanggal acara harus berupa YYYY-MM-DD.") from exc
    _require(state.get("status") in EVENT_STATUSES, "Status acara tidak dikenal.")
    _labels(state.get("divisions"), "divisions")
    _labels(state.get("categories"), "categories")
    _number(state.get("travel"), "travel", 1440)
    _interval(state.get("opens"), state.get("closes"))
    for collection in ("volunteers", "positions"):
        _mapping(state.get(collection), collection)
        for code, item in state[collection].items():
            _text(code, "ID", True)
            _mapping(item, code)
            _require(item.get("id") == code, "ID entitas dan kunci berbeda.")
            for key in ("name", "division", "notes"):
                _text(item.get(key), key, nonempty=(key == "name"))
            _skills(item.get("skills"))
    for v in state["volunteers"].values():
        _require(v.get("status") in ("active", "present", "late", "absent", "cancelled"),
                 "Status relawan tidak dikenal.")
        _require(type(v.get("reserve")) is bool, "Status cadangan harus berupa boolean.")
        for key in ("max_tasks", "max_minutes", "rest"):
            _number(v.get(key), key)
        _labels(v.get("preferences"), "preferences")
        _list(v.get("availability"), "availability")
        for pair in v["availability"]:
            _require(isinstance(pair, (list, tuple)) and len(pair) == 2, "Interval ketersediaan invalid.")
            _interval(*pair)
    for p in state["positions"].values():
        _text(p.get("location"), "lokasi")
        _require(p.get("priority") in ("Normal", "High", "Critical"), "Prioritas invalid.")
        _interval(p.get("start"), p.get("end"))
        _require(state["opens"] <= p["start"] and p["end"] <= state["closes"],
                 "Posisi berada di luar jam operasional acara.")
    for field in ("assignments", "locks"):
        _mapping(state.get(field), field)
        for pid, vid in state[field].items():
            _require(pid in state["positions"] and isinstance(vid, str) and vid in state["volunteers"],
                     "Posisi atau relawan penugasan tidak ditemukan.")
    for pid, vid in state["locks"].items():
        _require(state["assignments"].get(pid) == vid, f"Penugasan terkunci {pid} harus dipertahankan.")
    _validate_logs(state)
    errors = validate(state, state["assignments"])
    if errors:
        raise ValueError(" · ".join(errors[:8]))


def _validate_logs(state):
    for key in ("incidents", "attendance"):
        _list(state.get(key), key)
        for row in state[key]:
            _mapping(row, key)
            _text(row.get("status"), "status", True)
            _text(row.get("at"), "waktu catatan", True)
            if key == "attendance":
                _text(row.get("pid"), "posisi", True)
                _text(row.get("vid"), "relawan", True)
                _number(row.get("minutes"), "durasi kehadiran")
                _require(row["status"] in ("present","late","absent","cancelled"), "Status kehadiran invalid.")
                for field in ("check_in", "check_out"):
                    if row.get(field) is not None:
                        _text(row[field], field)
                        stamp = datetime.fromisoformat(row[field].replace("Z", "+00:00"))
                        _require(stamp.tzinfo is not None, "Jam kehadiran membutuhkan zona waktu.")
            else:
                _require(row["status"] in ("open","resolved"), "Status insiden invalid.")
                _text(row.get("id"), "id insiden", True)
                for field in ("type", "description", "at", "mode"):
                    _text(row.get(field), field, True)
                for field in ("affected", "recovered", "remaining", "changed", "people"):
                    _labels(row.get(field), field)
    if state.get("last_run") is not None:
        _validate_metrics(state["last_run"])
    if "benchmarks" in state:
        runs = state["benchmarks"]
        _list(runs, "hasil benchmark")
        if runs:
            _number(state.get("benchmark_total"), "jumlah posisi benchmark")
            _number(state.get("benchmark_rev"), "revisi benchmark")
            limits = state.get("benchmark_limits")
            _require(isinstance(limits, list) and len(limits) == 2, "Batas benchmark tidak valid.")
            _number(limits[0], "batas node")
            _require(type(limits[1]) in (float, int) and 0 <= limits[1] < 1e12, "Batas waktu invalid.")
            for run in runs:
                _validate_metrics(run)
                _require(run["coverage"] <= state["benchmark_total"], "Cakupan benchmark invalid.")
                _number(run.get("violations"), "pelanggaran")
                _mapping(run.get("distribution"), "distribusi beban")
                for count in run["distribution"].values():
                    _number(count, "beban")


def _validate_metrics(run):
    _mapping(run, "hasil solver")
    _require(run.get("method") in ("greedy", "improved", "backtracking", "optimized", "local"),
             "Metode algoritma tidak dikenal.")
    for key in ("coverage", "critical", "nodes", "pruned", "max_load"):
        _number(run.get(key), key)
    elapsed = run.get("elapsed")
    _require(type(elapsed) in (float, int) and 0 <= elapsed < 1e12 and isfinite(elapsed),
             "Durasi pencarian invalid.")
    _require(run.get("status") in ("optimal", "heuristic", "node_limit", "time_limit"),
             "Status pencarian tidak dikenal.")
    _list(run.get("score"), "skor pencarian")
    _require(all(type(v) is int for v in run["score"]), "Skor pencarian invalid.")


def _encode(state):
    return json.dumps(state, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def create_event(state):
    validate_state(state)
    with connection(write=True) as db:
        eid = db.execute("INSERT INTO events(rev,name,status) VALUES(1,?,?)",
                         (state["name"], state["status"])).lastrowid
        db.execute("INSERT INTO versions(event_id,rev,reason,payload) VALUES(?,1,?,?)",
                   (eid, "Acara dibuat", _encode(state)))
        return eid


def list_events():
    with connection() as db:
        return [dict(r) for r in db.execute("SELECT id,rev,name,status FROM events ORDER BY id DESC")]


def _load(db, eid, rev=None):
    if rev is None:
        row = db.execute("""SELECT v.payload,v.rev FROM versions v JOIN events e
                            ON v.event_id=e.id AND v.rev=e.rev WHERE e.id=?""", (eid,)).fetchone()
    else:
        row = db.execute("SELECT payload,rev FROM versions WHERE event_id=? AND rev=?", (eid, rev)).fetchone()
    if row is None:
        raise LookupError("Acara atau revisi tidak ditemukan.")
    return json.loads(row["payload"]), row["rev"]


def get_event(eid):
    with connection() as db:
        return _load(db, eid)


def version(eid, rev):
    with connection() as db:
        return _load(db, eid, rev)[0]


def _match(actual, submitted):
    _require(type(submitted) is int and actual == submitted,
             "Revisi acara berubah. Muat ulang halaman dan periksa perubahan.")


def _save(db, eid, state, rev, reason):
    _text(reason, "alasan perubahan", True)
    current = db.execute("SELECT rev FROM events WHERE id=?", (eid,)).fetchone()
    if current is None:
        raise LookupError("Acara tidak ditemukan.")
    _match(current["rev"], rev)
    validate_state(state)
    db.execute("INSERT INTO versions(event_id,rev,reason,payload) VALUES(?,?,?,?)",
               (eid, rev + 1, reason, _encode(state)))
    db.execute("UPDATE events SET rev=?,name=?,status=? WHERE id=?",
               (rev + 1, state["name"], state["status"], eid))
    return rev + 1


def save_event(eid, state, rev, reason):
    with connection(write=True) as db:
        return _save(db, eid, state, rev, reason)


def history(eid):
    with connection() as db:
        return [dict(r) for r in db.execute("""SELECT rev AS id,rev,created,reason FROM versions
                                               WHERE event_id=? ORDER BY rev DESC""", (eid,))]


def assignment_diff(before, after):
    return [(pid, before.get(pid), after.get(pid)) for pid in sorted(before.keys() | after.keys())
            if before.get(pid) != after.get(pid)]


def _apply_schedule(state, assignments, locks):
    # Kunci aktif milik koordinator juga mengikat pemulihan revisi lama.
    for pid, vid in state["locks"].items():
        _require(assignments.get(pid) == vid, f"Konflik dengan kunci aktif pada {pid}.")
    state["assignments"] = dict(assignments)
    state["locks"] = {**locks, **state["locks"]}
    state.pop("last_run", None)
    validate_state(state)


def restore_schedule(eid, source, rev):
    with connection(write=True) as db:
        state, actual = _load(db, eid)
        _match(actual, rev)
        past, _ = _load(db, eid, source)
        _apply_schedule(state, past["assignments"], past["locks"])
        return _save(db, eid, state, actual, f"Pemulihan jadwal dari revisi {source}")


def create_draft(eid, assignment, locks, rev, reason):
    _text(reason, "alasan draf", True)
    with connection(write=True) as db:
        state, actual = _load(db, eid)
        _match(actual, rev)
        _apply_schedule(state, assignment, locks)
        return db.execute("""INSERT INTO schedule_drafts(event_id,base_rev,reason,payload)
                             VALUES(?,?,?,?)""", (eid, rev, reason, _encode(
                                 dict(assignments=assignment, locks=state["locks"])))).lastrowid


def drafts(eid):
    with connection() as db:
        return [dict(r) for r in db.execute("""SELECT id,base_rev,reason FROM schedule_drafts
                                               WHERE event_id=? ORDER BY id DESC""", (eid,))]


def get_draft(eid, did):
    with connection() as db:
        row = db.execute("""SELECT base_rev,reason,payload FROM schedule_drafts
                            WHERE event_id=? AND id=?""", (eid, did)).fetchone()
        if row is None:
            raise LookupError("Draf tidak ditemukan.")
        return dict(id=did, rev=row["base_rev"], reason=row["reason"], **json.loads(row["payload"]))


def process_draft(eid, did, rev, approve):
    with connection(write=True) as db:
        state, actual = _load(db, eid)
        _match(actual, rev)
        row = db.execute("SELECT * FROM schedule_drafts WHERE id=? AND event_id=?", (did, eid)).fetchone()
        if not row:
            raise LookupError("Draf tidak ditemukan.")
        if approve:
            _match(row["base_rev"], actual)
            proposal = json.loads(row["payload"])
            _apply_schedule(state, proposal["assignments"], proposal["locks"])
            _save(db, eid, state, rev, "Persetujuan draf: " + row["reason"])
        db.execute("DELETE FROM schedule_drafts WHERE id=?", (did,))


def stage_import(eid, state, rev):
    validate_state(state)
    token = secrets.token_urlsafe(24)
    now = int(time.time())
    with connection(write=True) as db:
        _, actual = _load(db, eid)
        _match(actual, rev)
        db.execute("DELETE FROM import_previews WHERE expires <= ?", (now,))
        db.execute("INSERT INTO import_previews VALUES(?,?,?,?,?)", (token, eid, rev, now + 900, _encode(state)))
    return token


def apply_import(eid, token, rev, reason="Pemulihan data dari cadangan JSON"):
    with connection(write=True) as db:
        row = db.execute("SELECT * FROM import_previews WHERE token=? AND event_id=? AND expires>?",
                         (token, eid, int(time.time()))).fetchone()
        if row is None:
            raise ValueError("Pratinjau sudah dipakai atau kedaluwarsa. Unggah dan periksa kembali.")
        _match(row["base_rev"], rev)
        result = _save(db, eid, json.loads(row["payload"]), rev, reason)
        db.execute("DELETE FROM import_previews WHERE token=?", (token,))
        return result
