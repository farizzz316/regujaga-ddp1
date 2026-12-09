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

from ..actuals import completed_assignments
from .maps import validate_map_config
from .media import validate_avatar_value

SCHEMA_VERSION = 1
SCHEMA_COLUMNS = {
    "events": {"id", "rev", "name", "status"},
    "versions": {"event_id", "rev", "reason", "created", "payload"},
    "schedule_drafts": {"id", "event_id", "base_rev", "reason", "payload"},
    "import_previews": {"token", "event_id", "base_rev", "expires", "payload"},
}
# Required keys are expressed as ordered columns so composite identities cannot
# silently degrade into ordinary columns with the same names.
SCHEMA_PRIMARY_KEYS = {
    "events": ("id",),
    "versions": ("event_id", "rev"),
    "schedule_drafts": ("id",),
    "import_previews": ("token",),
}
SCHEMA_FOREIGN_KEYS = {
    # Each inner tuple is one constraint, with ordered (source, target) columns.
    "events": (("versions", (("id", "event_id"), ("rev", "rev"))),),
    "versions": (("events", (("event_id", "id"),)),),
    "schedule_drafts": (("versions", (("event_id", "event_id"), ("base_rev", "rev"))),),
    "import_previews": (("versions", (("event_id", "event_id"), ("base_rev", "rev"))),),
}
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


def validate_database_schema(db):
    if db.execute("PRAGMA user_version").fetchone()[0] != SCHEMA_VERSION:
        raise ValueError("Versi skema SQLite ReguJaga tidak didukung.")
    for table, required in SCHEMA_COLUMNS.items():
        info = db.execute(f"PRAGMA table_info({table})").fetchall()
        columns = {row[1] for row in info}
        if not required <= columns:
            raise ValueError(f"Skema SQLite tidak sesuai. Tabel {table} ReguJaga tidak lengkap.")
        primary_key = tuple(row[1] for row in sorted(info, key=lambda row: row[5]) if row[5])
        if primary_key != SCHEMA_PRIMARY_KEYS[table]:
            raise ValueError(f"Skema SQLite tidak sesuai. Kunci utama tabel {table} tidak valid.")
        grouped_foreign_keys = {}
        for row in db.execute(f"PRAGMA foreign_key_list({table})"):
            # SQLite reports one row per column; id groups rows in one
            # constraint and seq preserves the order of composite columns.
            grouped_foreign_keys.setdefault(row[0], []).append(row)
        foreign_keys = set()
        for rows in grouped_foreign_keys.values():
            rows.sort(key=lambda row: row[1])
            target_tables = {row[2] for row in rows}
            if len(target_tables) != 1:
                continue
            foreign_keys.add((
                rows[0][2],
                tuple((row[3], row[4]) for row in rows),
            ))
        if not set(SCHEMA_FOREIGN_KEYS[table]) <= foreign_keys:
            raise ValueError(f"Skema SQLite tidak sesuai. Relasi tabel {table} tidak lengkap.")


def init_db():
    path = Path(current_app.config["DATABASE"])
    path.parent.mkdir(parents=True, exist_ok=True)
    with connection(write=True) as db:
        version = db.execute("PRAGMA user_version").fetchone()[0]
        if version == SCHEMA_VERSION:
            validate_database_schema(db)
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
        if "avatar" in v:
            validate_avatar_value(v["avatar"])
    if "map_config" in state:
        validate_map_config(state["map_config"])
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
    if "completed" in state:
        _mapping(state["completed"], "shift selesai")
        checkouts = {(r["pid"], r["vid"]) for r in state["attendance"] if r.get("check_out")}
        for pid, vid in state["completed"].items():
            _text(vid, "relawan shift selesai", True)
            _require((pid, vid) in checkouts and state["assignments"].get(pid) == vid,
                     f"Shift selesai {pid} harus sesuai dengan penugasan dan catatan check-out.")
    slots = state.get("legacy_slots", {})
    _mapping(slots, "pemetaan slot CSV")
    for name, span in slots.items():
        _text(name, "label slot", True)
        _require(isinstance(span, list) and len(span) == 2, "Pemetaan slot CSV invalid.")
        _interval(*span)
        _require(span[1] - span[0] == 60, "Durasi slot CSV harus 60 menit.")
    ranges = sorted(slots.values())
    _require(all(a[1] <= b[0] for a, b in zip(ranges, ranges[1:])), "Pemetaan slot CSV bertabrakan.")
    retired = state.get("retired_ids", {})
    _mapping(retired, "ID arsip")
    for key, codes in retired.items():
        _require(key in ("volunteers", "positions"), "Jenis ID arsip invalid.")
        _labels(codes, key)
        _require(not (set(codes) & state[key].keys()), "ID arsip dipakai kembali.")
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


def delete_event(eid):
    """Hapus satu acara beserta seluruh revisi, draf, pratinjau impor, dan medianya."""
    with connection(write=True) as db:
        row = db.execute("SELECT id FROM events WHERE id=?", (eid,)).fetchone()
        if row is None:
            raise LookupError("Acara tidak ditemukan.")
        db.execute("DELETE FROM schedule_drafts WHERE event_id=?", (eid,))
        db.execute("DELETE FROM import_previews WHERE event_id=?", (eid,))
        db.execute("DELETE FROM versions WHERE event_id=?", (eid,))
        db.execute("DELETE FROM events WHERE id=?", (eid,))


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


def _check_transition(db, eid, previous, proposed):
    # Sinkronkan penanda arsip meskipun JSON yang dipulihkan berasal dari V2.
    result = proposed.copy()
    retired = {}
    for collection in ("volunteers", "positions"):
        stale = set(previous.get("retired_ids", {}).get(collection, ()))
        stale.update(result.get("retired_ids", {}).get(collection, ()))
        stale.update(previous[collection].keys() - result[collection].keys())
        added = result[collection].keys() - previous[collection].keys()
        if added:
            # Riwayat V2 dapat memiliki penghapusan sebelum penanda arsip diperkenalkan.
            found = db.execute("""SELECT DISTINCT entity.key FROM versions v,
                                      json_each(v.payload, ?) entity
                                  WHERE v.event_id=? AND entity.key IN (SELECT value FROM json_each(?))""",
                               ("$." + collection, eid, _encode(sorted(added))))
            stale.update(row[0] for row in found)
        reused = stale & result[collection].keys()
        _require(not reused, f"ID arsip tidak dapat dipakai lagi: {', '.join(sorted(reused)[:5])}.")
        if stale:
            retired[collection] = sorted(stale)
    if retired:
        result["retired_ids"] = retired

    actual = completed_assignments(previous)
    if actual:
        new_actual = completed_assignments(result)
        old_logs = {(r["pid"], r["vid"]): r for r in previous["attendance"] if r.get("check_out")}
        new_logs = {(r["pid"], r["vid"]): r for r in result["attendance"] if r.get("check_out")}
        for pid, vid in actual.items():
            _require(old_logs.get((pid, vid)) == new_logs.get((pid, vid)),
                     f"Catatan durasi dan kehadiran shift selesai {pid} harus dipertahankan.")
            _require(result["assignments"].get(pid) == vid and new_actual.get(pid) == vid,
                     f"Pertahankan penugasan dan check-out untuk shift selesai {pid}.")
            _require(all(previous["positions"][pid][k] == result["positions"][pid][k]
                         for k in ("start", "end", "location")),
                     f"Waktu dan lokasi shift selesai {pid} sudah tercatat.")
        result["completed"] = new_actual
    return result


def _save(db, eid, state, rev, reason):
    _text(reason, "alasan perubahan", True)
    previous, actual = _load(db, eid)
    _match(actual, rev)
    validate_state(state)
    state = _check_transition(db, eid, previous, state)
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


def _schedule_version(db, eid, source):
    past, _ = _load(db, eid, source)
    # Sebelum V3, ID dapat dihapus lalu ditambahkan lagi. Periksa kontinuitas
    # untuk kursi dan orang yang benar-benar akan ditetapkan dari revisi sumber.
    roles = set(past["assignments"].values())
    seats = set(past["assignments"])
    for row in db.execute("SELECT payload FROM versions WHERE event_id=? AND rev>?", (eid, source)):
        snapshot = json.loads(row["payload"])
        if not (roles <= snapshot["volunteers"].keys() and seats <= snapshot["positions"].keys()):
            raise ValueError("Identitas kursi atau relawan pernah dihapus sejak revisi sumber.")
    return past


def schedule_version(eid, source):
    with connection() as db:
        return _schedule_version(db, eid, source)


def restore_schedule(eid, source, rev):
    with connection(write=True) as db:
        state, actual = _load(db, eid)
        _match(actual, rev)
        past = _schedule_version(db, eid, source)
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
        previous, actual = _load(db, eid)
        _match(actual, rev)
        for key in ("volunteers", "positions"):
            for code in previous[key].keys() & state[key].keys():
                if previous[key][code]["name"] != state[key][code]["name"]:
                    raise ValueError(f"ID {code} mengacu ke nama berbeda. Pulihkan ke acara kosong "
                                     "atau periksa identitas dan nama pada roster dahulu.")
        state = _check_transition(db, eid, previous, state)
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
