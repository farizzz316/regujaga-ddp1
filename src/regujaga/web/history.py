"""Riwayat jadwal dan cadangan portabel untuk satu acara."""
import json

from flask import Blueprint, Response, flash, redirect, render_template, request, url_for

from . import store

bp = Blueprint("history", __name__)
FORMAT = "regujaga.event.v1"


@bp.route("/e/<int:eid>/history", methods=("GET", "POST"))
def timeline(eid):
    state, rev = store.get_event(eid)
    if request.method == "POST":
        action = request.form.get("action")
        submitted = request.form.get("rev", type=int)
        if action in ("restore", "draft"):
            source = request.form.get("source", type=int)
            if source is None:
                raise ValueError("Pilih revisi sumber.")
            if action == "restore":
                store.restore_schedule(eid, source, submitted)
            else:
                past = store.schedule_version(eid, source)
                store.create_draft(eid, past["assignments"], past["locks"], submitted,
                                   f"Jadwal dari revisi {source}")
        elif action in ("approve", "discard"):
            store.process_draft(eid, request.form.get("draft_id", type=int), submitted, action == "approve")
        else:
            raise ValueError("Pilih tindakan riwayat yang tersedia.")
        flash({"restore": "Jadwal dipulihkan sebagai revisi baru.", "draft": "Draf tersimpan.",
               "approve": "Draf disetujui sebagai revisi baru.", "discard": "Draf dihapus."}[action])
        return redirect(url_for(".timeline", eid=eid))

    past = request.args.get("from", max(1, rev - 1), type=int)
    latest = request.args.get("to", rev, type=int)
    before = store.version(eid, past)
    after = store.version(eid, latest)
    delta = store.assignment_diff(before["assignments"], after["assignments"])
    locks = store.assignment_diff(before["locks"], after["locks"])
    did = request.args.get("draft", type=int)
    pending = store.get_draft(eid, did) if did is not None else None
    pending_delta = store.assignment_diff(state["assignments"], pending["assignments"]) if pending else []
    pending_locks = store.assignment_diff(state["locks"], pending["locks"]) if pending else []
    return render_template("history.html", title="Riwayat jadwal", eid=eid, state=state, rev=rev,
                           entries=store.history(eid), drafts=store.drafts(eid), past=past, latest=latest,
                           delta=delta, locks=locks, before=before, after=after,
                           pending=pending, pending_delta=pending_delta, pending_locks=pending_locks)


def _unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Kunci JSON ganda: {key}.")
        result[key] = value
    return result


def _bad_number(_):
    raise ValueError("Angka dalam JSON harus terhingga.")


@bp.route("/e/<int:eid>/backup", methods=("GET", "POST"))
def backup(eid):
    state, rev = store.get_event(eid)
    if request.method == "GET" and request.args.get("download") == "1":
        body = json.dumps(dict(format=FORMAT, revision=rev, event=state), ensure_ascii=False, indent=2)
        return Response(body, mimetype="application/json",
                        headers={"Content-Disposition": f'attachment; filename="regujaga-{eid}-r{rev}.json"'})
    preview = token = None
    if request.method == "POST":
        submitted = request.form.get("rev", type=int)
        action = request.form.get("action")
        if action == "restore":
            store.apply_import(eid, request.form.get("token", ""), submitted)
            flash("Cadangan dipulihkan ke revisi baru.")
            return redirect(url_for(".timeline", eid=eid))
        if action != "preview":
            raise ValueError("Pilih tindakan cadangan yang tersedia.")
        upload = request.files.get("backup")
        if not upload or not upload.filename.lower().endswith(".json"):
            raise ValueError("Pilih berkas cadangan .json.")
        try:
            doc = json.loads(upload.read().decode("utf-8-sig"), object_pairs_hook=_unique_pairs,
                             parse_constant=_bad_number)
        except (UnicodeError, json.JSONDecodeError, RecursionError) as exc:
            raise ValueError("Berkas bukan cadangan JSON UTF-8 yang valid.") from exc
        if not isinstance(doc, dict) or doc.get("format") != FORMAT or "event" not in doc:
            raise ValueError("Format cadangan ReguJaga tidak dikenali.")
        preview = doc["event"]
        token = store.stage_import(eid, preview, submitted)
    return render_template("history_backup.html", title="Cadangan data", eid=eid, state=state, rev=rev,
                           preview=preview, token=token)
