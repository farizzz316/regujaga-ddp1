"""Formulir koordinasi acara, daftar petugas, kebutuhan shift, dan impor CSV/XLSX."""
from datetime import date
from itertools import groupby

from flask import Blueprint, abort, current_app, flash, redirect, render_template, request, url_for
from itsdangerous import BadSignature, URLSafeTimedSerializer

from ..datasets import SCENARIOS, demo_state
from ..engine import solve
from ..operations import recovery
from . import format_clock as display_time
from .roster_fields import availability, choice, clock, integer, items, parse_skills, timespan
from . import roster_import
from .store import EVENT_STATUSES, connection, create_event, empty_state, get_event, list_events, save_event, stage_import, apply_import

bp = Blueprint("roster", __name__)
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


bp.add_app_template_filter(display_time, "roster_clock")


@bp.app_template_filter("roster_ranges")
def display_ranges(value):
    return "; ".join(f"{display_time(a)}-{display_time(b)}" for a, b in value)


@bp.app_template_filter("roster_skills")
def display_skills(value):
    return "; ".join(f"{name}:{level}" for name, level in value.items())


def event_for_request(eid):
    state, rev = get_event(eid)
    if request.method == "POST" and request.form.get("rev", "") != str(rev):
        abort(409, "Data berubah. Muat ulang acara sebelum melanjutkan.")
    return state, rev


def explicit_confirm():
    if request.form.get("confirmed") != "yes":
        raise ValueError("Centang konfirmasi untuk melanjutkan.")


@bp.get("/panduan")
def introduction():
    story = None
    if request.args.get("contoh") == "langka":
        sample = demo_state("langka", 8, 42)
        initial = dict(sample["assignments"])
        scheduled = solve(sample, max_nodes=10000, time_limit=1)
        sample["assignments"] = scheduled["assignment"]
        disrupted, incident = recovery(sample, {"type": "cancel", "vid": "V002"})
        story = dict(sample=sample, initial=initial, scheduled=scheduled,
                     incident=incident, proposed=incident["plans"]["minimal"],
                     disrupted=disrupted["assignments"])
    return render_template("welcome.html", title="Panduan ReguJaga", story=story)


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
            if "legacy_slots" in state:
                clone["legacy_slots"] = dict(state["legacy_slots"])
                clone["legacy_slots_manual"] = state.get("legacy_slots_manual", False)
            return redirect(f"/e/{create_event(clone)}/settings")
        if action == "archive":
            explicit_confirm()
            state["status"] = "Archived"
        else:
            new_date = field("date", False)
            if new_date:
                date.fromisoformat(new_date)
            opens, closes = timespan(field("opens"), field("closes"))
            status = choice(field("status"), EVENT_STATUSES[:-1], "Status acara")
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
                           statuses=EVENT_STATUSES[:-1], title="Pengaturan acara")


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
    """Riwayat profil dimulai sesudah revisi terakhir saat ID ini tidak terdaftar."""
    query = """SELECT v.rev, v.created, a.key AS pid FROM versions v
               LEFT JOIN json_each(v.payload, '$.assignments') a ON a.value=?
               WHERE v.event_id=? AND v.rev > COALESCE((
                 SELECT MAX(old.rev) FROM versions old
                 WHERE old.event_id=? AND NOT EXISTS (
                   SELECT 1 FROM json_each(old.payload, '$.volunteers') person WHERE person.key=?
                 )
               ), 0) ORDER BY v.rev, a.key"""
    changes = []
    previous = set()
    with connection() as db:
        for (rev, when), rows in groupby(db.execute(query, (vid, eid, eid, vid)),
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
    query = request.args.get("q", "").strip().casefold()
    if query:
        rows = [p for p in rows if any(query in str(p.get(key, "")).casefold()
                                      for key in ("id", "name", "location", "division"))]
    priority = request.args.get("priority", "")
    if priority:
        rows = [p for p in rows if p["priority"] == priority]
    key = request.args.get("edit") or request.args.get("copy")
    return render_template("roster_positions.html", eid=eid, rev=rev, state=state, rows=rows,
                           divisions=sorted({p["division"] for p in seats.values() if p["division"]}),
                           record=existing(seats, key) if key else None, priorities=PRIORITIES, title="Posisi dan shift")


@bp.get("/e/<int:eid>/import/template/<kind>")
def import_template(eid, kind):
    get_event(eid)
    return roster_import.template_download(kind)


@bp.route("/e/<int:eid>/import", methods=["GET", "POST"])
def import_legacy(eid):
    state, rev = event_for_request(eid)
    preview = token = None
    if request.method == "POST":
        signer = URLSafeTimedSerializer(current_app.secret_key, salt="roster-preview-v3")
        action = choice(field("action"), ("preview", "apply"), "Tindakan")
        if action == "apply":
            try:
                event_id, revision, key = signer.loads(request.form.get("token", ""), max_age=900)
            except BadSignature as exc:
                raise ValueError("Pratinjau kedaluwarsa atau tidak sah. Unggah kembali berkas.") from exc
            if (event_id, revision) != (eid, rev):
                abort(409, "Pratinjau dibuat untuk acara atau revisi lain.")
            apply_import(eid, key, rev, reason="Impor data relawan dan posisi")
            flash("Data ditambahkan ke acara.")
            return redirect(url_for("roster.volunteers", eid=eid))
        preview = roster_import.parse_files(state, request.files, request.form)
        if preview["mapping"]:
            state["legacy_slots_manual"] = preview["manual"]
            state["legacy_slots"] = {**state.get("legacy_slots", {}), **preview["mapping"]}
        state["volunteers"].update(preview["volunteers"])
        state["positions"].update(preview["positions"])
        state.pop("last_run", None)
        key = stage_import(eid, state, rev)
        token = signer.dumps((eid, rev, key))
    return render_template("roster_import.html", state=state, rev=rev, eid=eid,
                           title="Impor data", preview=preview, token=token)
