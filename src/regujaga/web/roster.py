"""Formulir koordinasi acara, daftar petugas, kebutuhan shift, dan impor CSV v1."""
import re
from datetime import date
from itertools import groupby
from pathlib import Path
from tempfile import TemporaryDirectory

from flask import Blueprint, abort, current_app, flash, redirect, render_template, request, url_for
from itsdangerous import BadSignature, URLSafeTimedSerializer

from ..csv_io import load_project
from ..datasets import SCENARIOS, demo_state
from .store import connection, create_event, empty_state, get_event, list_events, save_event, validate_state

bp = Blueprint("roster", __name__)
EVENT_STATUS = ("Draft", "Ready", "Ongoing", "Completed", "Archived")
VOL_STATUS = {"active": "Tersedia", "present": "Hadir", "late": "Terlambat",
              "absent": "Tidak hadir", "cancelled": "Batal"}
PRIORITIES = ("Normal", "High", "Critical")


def field(key, required=True):
    value = request.form.get(key, "").strip()
    if required and not value:
        raise ValueError(f"Kolom {key} wajib diisi.")
    if len(value) > 2000:
        raise ValueError(f"Isi {key} terlalu panjang.")
    return value


def items(text):
    return list(dict.fromkeys(x.strip() for x in text.split(";") if x.strip()))


def integer(text, minimum, maximum, label):
    try:
        value = int(text)
    except (ValueError, TypeError) as exc:
        raise ValueError(f"{label} harus bilangan bulat.") from exc
    if not minimum <= value <= maximum:
        raise ValueError(f"{label} harus berada dalam rentang {minimum}–{maximum}.")
    return value


def clock(text):
    if text == "24:00":
        return 1440
    if not re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]", text):
        raise ValueError("Gunakan format waktu HH:MM (misalnya 08:30).")
    hour, minute = map(int, text.split(":"))
    return hour * 60 + minute


def timespan(start, end):
    pair = [clock(start.strip()), clock(end.strip())]
    if pair[0] >= pair[1]:
        raise ValueError("Waktu selesai harus sesudah waktu mulai pada hari yang sama.")
    return pair


@bp.app_template_filter("roster_clock")
def display_time(value):
    return f"{value//60:02}:{value%60:02}"


@bp.app_template_filter("roster_ranges")
def display_ranges(value):
    return "; ".join(f"{display_time(a)}-{display_time(b)}" for a, b in value)


@bp.app_template_filter("roster_skills")
def display_skills(value):
    return "; ".join(f"{name}:{level}" for name, level in value.items())


def parse_skills(text):
    skills = {}
    for token in items(text):
        name, sep, level = token.rpartition(":")
        if not sep:
            name, level = token, "1"
        name = name.strip()
        if not name or name in skills:
            raise ValueError("Nama keterampilan wajib terisi dan unik.")
        skills[name] = integer(level, 1, 5, "Tingkat keterampilan")
    return skills


def availability(text):
    intervals = []
    for token in items(text):
        parts = token.split("-")
        if len(parts) != 2:
            raise ValueError("Contoh ketersediaan: 08:00-11:00; 13:00-17:00.")
        intervals.append(timespan(*parts))
    # Normalisasi gabungan interval, termasuk interval yang bersebelahan.
    merged = []
    for start, end in sorted(intervals):
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    return merged


def choice(value, allowed, label):
    if value not in allowed:
        raise ValueError(f"{label} tidak dikenal.")
    return value


def event_for_request(eid):
    state, rev = get_event(eid)
    if request.method == "POST" and request.form.get("rev", "") != str(rev):
        abort(409, "Data berubah. Muat ulang acara sebelum melanjutkan.")
    return state, rev


def explicit_confirm():
    if request.form.get("confirmed") != "yes":
        raise ValueError("Centang konfirmasi untuk melanjutkan.")


@bp.route("/events", methods=["GET", "POST"])
def events():
    if request.method == "POST":
        action = choice(field("action"), ("demo", "create"), "Tindakan")
        if action == "demo":
            size = integer(field("size"), 2, 500, "Jumlah relawan")
            seed = integer(field("seed"), 0, 2**32 - 1, "Seed")
            state = demo_state(field("scenario"), size, seed)
        else:
            state = empty_state(field("name"))
        eid = create_event(state)
        return redirect(f"/e/{eid}/")
    return render_template("roster_events.html", events=list_events(), scenarios=SCENARIOS,
                           title="Daftar acara", state=None, eid=None)


@bp.route("/e/<int:eid>/settings", methods=["GET", "POST"])
def settings(eid):
    state, rev = event_for_request(eid)
    if request.method == "POST":
        action = choice(field("action"), ("save", "archive", "duplicate"), "Tindakan")
        if action == "duplicate":
            clone = empty_state(field("new_name"))
            for key in ("date", "location", "description", "divisions", "categories",
                        "opens", "closes", "travel", "positions"):
                clone[key] = state[key]
            return redirect(f"/e/{create_event(clone)}/settings")
        if action == "archive":
            explicit_confirm()
            state["status"] = "Archived"
        else:
            new_date = field("date", False)
            if new_date:
                date.fromisoformat(new_date)
            opens, closes = timespan(field("opens"), field("closes"))
            status = choice(field("status"), EVENT_STATUS[:-1], "Status acara")
            state.update(name=field("name"), date=new_date, location=field("location", False),
                         description=field("description", False), status=status,
                         divisions=items(field("divisions", False)), categories=items(field("categories", False)),
                         opens=opens, closes=closes, travel=integer(field("travel"), 0, 1440, "Waktu perpindahan"))
            if any(p["start"] < opens or p["end"] > closes for p in state["positions"].values()):
                raise ValueError("Ada posisi di luar jam operasional baru. Periksa waktu posisinya.")
        state.pop("last_run", None)
        save_event(eid, state, rev, "Pembaruan konfigurasi acara")
        flash("Pengaturan acara tersimpan.")
        return redirect(url_for("roster.settings", eid=eid))
    return render_template("roster_settings.html", state=state, rev=rev, eid=eid,
                           statuses=EVENT_STATUS[:-1], title="Pengaturan acara")


def existing(records, record_id):
    if record_id not in records:
        raise ValueError("ID tidak ditemukan di acara ini.")
    return records[record_id]


def put_record(records, value, is_new):
    key = value["id"]
    if is_new and key in records:
        raise ValueError(f"ID {key} sudah dipakai.")
    if not is_new:
        existing(records, key)
    records[key] = value


def assignment_history(eid, vid):
    """Bandingkan setiap snapshot acara dan kembalikan perubahan posisi orang ini."""
    query = """SELECT v.rev, v.created, a.key AS pid FROM versions v
               LEFT JOIN json_each(v.payload, '$.assignments') a ON a.value=?
               WHERE v.event_id=? ORDER BY v.rev, a.key"""
    changes = []
    previous = set()
    with connection() as db:
        for (rev, when), rows in groupby(db.execute(query, (vid, eid)),
                                          key=lambda r: (r["rev"], r["created"])):
            assigned = {r["pid"] for r in rows if r["pid"] is not None}
            if assigned != previous:
                changes.append((rev, when, sorted(assigned - previous), sorted(previous - assigned)))
            previous = assigned
    return changes[::-1]


@bp.route("/e/<int:eid>/volunteers", methods=["GET", "POST"])
def volunteers(eid):
    state, rev = event_for_request(eid)
    people = state["volunteers"]
    if request.method == "POST":
        action = choice(field("action"), ("add", "edit", "delete", "bulk"), "Tindakan")
        if action == "bulk":
            ids = request.form.getlist("selected")
            if not ids:
                raise ValueError("Pilih minimal satu relawan.")
            value = choice(field("reserve"), ("yes", "no"), "Status cadangan")
            for vid in ids:
                existing(people, vid)["reserve"] = value == "yes"
        elif action == "delete":
            explicit_confirm()
            vid = field("id")
            existing(people, vid)
            if vid in state["assignments"].values() or vid in state["locks"].values():
                raise ValueError("Lepas penugasan dan kunci relawan sebelum menghapus.")
            if any(vid in (row.get("vid"), row.get("volunteer_id")) for row in state.get("attendance", [])):
                raise ValueError("Relawan memiliki riwayat kehadiran. Ubah statusnya melalui pusat insiden.")
            del people[vid]
        else:
            value = dict(id=field("id"), name=field("name"), division=field("division", False),
                         skills=parse_skills(field("skills", False)), preferences=items(field("preferences", False)),
                         availability=availability(field("availability", False)),
                         max_tasks=integer(field("max_tasks"), 0, 10000, "Batas tugas"),
                         max_minutes=integer(field("max_minutes"), 0, 1440, "Batas durasi"),
                         rest=integer(field("rest"), 0, 1440, "Istirahat"),
                         reserve=request.form.get("reserve") == "yes",
                         status=choice(field("status"), VOL_STATUS, "Status kehadiran"),
                         notes=field("notes", False))
            put_record(people, value, action == "add")
        state.pop("last_run", None)
        save_event(eid, state, rev, "Perubahan daftar relawan")
        flash("Daftar relawan tersimpan.")
        return redirect(url_for("roster.volunteers", eid=eid))
    rows = list(people.values())
    q = request.args.get("q", "").strip().casefold()
    when = request.args.get("when", "")
    for key in ("division", "status"):
        if request.args.get(key):
            rows = [r for r in rows if r[key] == request.args[key]]
    if request.args.get("skill"):
        rows = [r for r in rows if request.args["skill"] in r["skills"]]
    if when:
        minute = clock(when)
        rows = [r for r in rows if any(a <= minute < b for a,b in r["availability"])]
    rows = [r for r in rows if q in (r["id"] + " " + r["name"]).casefold()]
    sort = choice(request.args.get("sort", "name"), ("name", "id", "division"), "Urutan")
    rows.sort(key=lambda r: (r[sort].casefold(), r["id"]))
    selection = request.args.get("edit") or request.args.get("profile")
    profile = existing(people, selection) if selection else None
    profile_shifts = [state["positions"][pid] for pid,v in state["assignments"].items() if v == selection]
    return render_template("roster_volunteers.html", state=state, eid=eid, rev=rev, title="Relawan",
                           rows=rows, statuses=VOL_STATUS, profile=profile, shifts=profile_shifts,
                           changes=assignment_history(eid, selection) if request.args.get("profile") else [],
                           skill_names=sorted({s for v in people.values() for s in v["skills"]}),
                           divisions=sorted(set(state["divisions"]) | {v["division"] for v in people.values() if v["division"]}))


@bp.route("/e/<int:eid>/positions", methods=["GET", "POST"])
def positions(eid):
    state, rev = event_for_request(eid)
    seats = state["positions"]
    if request.method == "POST":
        action = choice(field("action"), ("add", "edit", "delete"), "Tindakan")
        pid = field("id")
        if action == "delete":
            explicit_confirm()
            existing(seats, pid)
            if pid in state["assignments"] or pid in state["locks"]:
                raise ValueError("Lepas penugasan dan kunci posisi sebelum menghapus.")
            if any(pid in (row.get("pid"), row.get("position_id")) for row in state.get("attendance", [])):
                raise ValueError("Posisi memiliki riwayat kehadiran.")
            del seats[pid]
        else:
            start, end = timespan(field("start"), field("end"))
            if start < state["opens"] or end > state["closes"]:
                raise ValueError("Shift berada di luar jam operasional acara.")
            value = dict(id=pid, name=field("name"), division=field("division", False),
                         category=field("category", False), location=field("location"), start=start, end=end,
                         skills=parse_skills(field("skills", False)), priority=choice(field("priority"), PRIORITIES, "Prioritas"),
                         notes=field("notes", False))
            count = integer(request.form.get("count", "1"), 1, 100, "Kebutuhan petugas") if action == "add" else 1
            for i in range(1, count + 1):
                key = pid if i == 1 else f"{pid}-{i}"
                put_record(seats, dict(value, id=key), action == "add")
        state.pop("last_run", None)
        save_event(eid, state, rev, "Perubahan kebutuhan petugas")
        flash("Kebutuhan petugas tersimpan.")
        return redirect(url_for("roster.positions", eid=eid))
    rows = sorted(seats.values(), key=lambda p: (p["start"], p["division"], p["id"]))
    division = request.args.get("division", "")
    if division:
        rows = [p for p in rows if p["division"] == division]
    key = request.args.get("edit") or request.args.get("copy")
    return render_template("roster_positions.html", eid=eid, rev=rev, state=state, rows=rows,
                           divisions=sorted({p["division"] for p in seats.values() if p["division"]}),
                           record=existing(seats, key) if key else None, priorities=PRIORITIES, title="Posisi dan shift")


def legacy_rows(people_file, seats_file, opens, closes):
    """Setiap slot lama menjadi satu jam pada jadwal baru."""
    with TemporaryDirectory() as directory:
        paths = []
        for upload, name in ((people_file, "volunteers.csv"), (seats_file, "positions.csv")):
            if not upload or not (upload.filename or "").lower().endswith(".csv"):
                raise ValueError("Unggah sepasang berkas .csv.")
            path = Path(directory) / name
            upload.save(path)
            paths.append(path)
        people, seats = load_project(*paths)
    if not people and not seats:
        raise ValueError("Kedua CSV kosong.")
    if max(len(people), len(seats)) > 1000:
        raise ValueError("Maksimum 1.000 baris per berkas.")
    slots = {s for v in people for s in v.available_slots} | {p.slot for p in seats}
    def sort_slot(slot):
        return tuple((0, int(s)) if s.isdecimal() else (1, s) for s in re.split(r"(\d+)", slot))
    mapping = {s: [opens + 60*i, opens + 60*(i+1)] for i,s in enumerate(sorted(slots,key=sort_slot))}
    if mapping and max(end for _,end in mapping.values()) > closes:
        raise ValueError("Jumlah slot melebihi jam operasional dengan durasi 60 menit per slot.")
    volunteers = {v.id: dict(id=v.id, name=v.name, division="", skills=dict.fromkeys(sorted(v.roles), 1),
                             preferences=[], availability=[mapping[s] for s in mapping if s in v.available_slots],
                             max_tasks=v.max_tasks, max_minutes=1440, rest=0, reserve=False,
                             status="active", notes="") for v in people}
    positions = {p.id: dict(id=p.id, name=p.role, division="", category="", location=p.location,
                            skills={p.role: 1}, start=mapping[p.slot][0], end=mapping[p.slot][1],
                            priority="Normal", notes="") for p in seats}
    return {"volunteers": volunteers, "positions": positions, "mapping": mapping}


@bp.route("/e/<int:eid>/import", methods=["GET","POST"])
def import_legacy(eid):
    state, rev = event_for_request(eid)
    preview = token = None
    if request.method == "POST":
        signer = URLSafeTimedSerializer(current_app.secret_key, salt="regujaga-legacy-import")
        action = choice(field("action"), ("preview","apply"), "Tindakan")
        if action == "preview":
            preview = legacy_rows(request.files.get("volunteers"), request.files.get("positions"),
                                  state["opens"], state["closes"])
        else:
            try:
                payload = signer.loads(request.form.get("token", ""), max_age=1800)
            except BadSignature as exc:
                raise ValueError("Pratinjau kedaluwarsa atau tidak sah. Unggah kembali berkas.") from exc
            if (payload["eid"], payload["rev"]) != (eid, rev):
                abort(409, "Pratinjau dibuat untuk acara atau revisi lain.")
            preview = payload["rows"]
        for table in ("volunteers", "positions"):
            duplicates = state[table].keys() & preview[table].keys()
            if duplicates:
                raise ValueError(f"ID sudah ada di acara ini: {', '.join(sorted(duplicates)[:8])}.")
        state["volunteers"].update(preview["volunteers"])
        state["positions"].update(preview["positions"])
        state.pop("last_run", None)
        validate_state(state)
        if action == "apply":
            save_event(eid, state, rev, "Impor CSV v1")
            flash("Data CSV berhasil ditambahkan ke acara.")
            return redirect(url_for("roster.volunteers", eid=eid))
        token = signer.dumps(dict(eid=eid, rev=rev, rows=preview))
    return render_template("roster_import.html", state=state, rev=rev, eid=eid,
                           title="Impor CSV", preview=preview, token=token)
