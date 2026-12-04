"""Halaman operasional dan persetujuan rencana yang terikat ke versi acara."""
from datetime import datetime

from flask import Blueprint, abort, current_app, flash, redirect, render_template, request, url_for
from itsdangerous import BadData, URLSafeTimedSerializer

from ..operations import (INCIDENT_TYPES, SCENARIOS, WIB, close_incident, mark_attendance, number, record_recovery,
                          recovery, simulate as run_simulation)
from .store import get_event, save_event

bp = Blueprint("operations", __name__)


def page(template, eid, state, rev, title, **context):
    return render_template(template, state=state, eid=eid, rev=rev, title=title, **context)


def current_revision(rev):
    if number(request.form.get("rev"), "Revisi", 0, 2**63-1) != rev:
        abort(409, description="Acara sudah berubah. Muat ulang dan periksa rencana terbaru.")


def signer():
    return URLSafeTimedSerializer(current_app.secret_key, salt="regujaga-recovery-preview-v2")


@bp.route("/e/<int:eid>/incidents", methods=["GET", "POST"])
def incidents(eid):
    state, rev = get_event(eid)
    data = {"type": request.args.get("type", "cancel"), "vid": request.args.get("vid", ""),
            "pid": request.args.get("pid", ""), "scope_pid": request.args.get("scope_pid", "")}
    ctx = dict(types=INCIDENT_TYPES, data=data, preview=None)
    if request.method == "POST":
        try:
            current_revision(rev)
            if request.form.get("action") == "close":
                incident_id = request.form.get("incident_id", "")
                withdrawn = close_incident(state, incident_id)
                save_event(eid, state, rev, f"Insiden {incident_id} ditutup setelah pemeriksaan cakupan")
                flash("Insiden ditutup. " + (f"Kebutuhan ditarik: {', '.join(withdrawn)}." if withdrawn
                                             else "Semua posisi terdampak terisi."), "success")
                return redirect(url_for(".incidents", eid=eid))
            if request.form.get("action") == "apply":
                try:
                    proof = signer().loads(request.form.get("proof", ""), max_age=1800)
                except BadData:
                    abort(400, description="Pratinjau tidak sah atau kedaluwarsa. Hitung kembali.")
                if (proof["eid"], proof["rev"]) != (eid, rev):
                    abort(409, description="Pratinjau sudah kedaluwarsa untuk acara ini.")
                mode = request.form.get("mode")
                if mode not in proof["plans"]:
                    raise ValueError("Pilih salah satu rencana yang dibandingkan.")
                updated = record_recovery(state, proof["data"], proof["plans"][mode], mode, rev)
                save_event(eid, updated, rev, updated["incidents"][-1]["description"])
                flash("Insiden dan jadwal pemulihan telah disimpan.", "success")
                return redirect(url_for(".incidents", eid=eid))
            keys = ("type", "vid", "pid", "scope_pid", "count", "arrival", "start", "end", "name", "skill",
                    "division", "location", "priority")
            data = {key: request.form.get(key, "") for key in keys}
            ctx["data"] = data
            altered, preview = recovery(state, data)
            proof = signer().dumps(dict(eid=eid, rev=rev, data=data,
                                        plans={k: v["assignment"] for k, v in preview["plans"].items()}))
            ctx.update(preview=preview, proof=proof, altered=altered)
        except ValueError as exc:
            flash(str(exc), "error")
            return page("ops_incidents.html", eid, state, rev, "Pusat insiden", **ctx), 400
    return page("ops_incidents.html", eid, state, rev, "Pusat insiden", **ctx)


@bp.route("/e/<int:eid>/simulate", methods=["GET", "POST"])
def simulate(eid):
    state, rev = get_event(eid)
    data = request.form if request.method == "POST" else {}
    result = None
    status = 200
    if request.method == "POST":
        try:
            current_revision(rev)
            result = run_simulation(state, data, request.form.getlist("selected"))
        except ValueError as exc:
            flash(str(exc), "error")
            status = 400
    return page("ops_simulate.html", eid, state, rev, "Simulator skenario", scenarios=SCENARIOS,
                data=data, result=result), status


@bp.route("/e/<int:eid>/attendance", methods=["GET", "POST"])
def attendance(eid):
    state, rev = get_event(eid)
    status = 200
    if request.method == "POST":
        try:
            current_revision(rev)
            pid, vid = request.form.get("pid"), request.form.get("vid")
            mark_attendance(state, pid, vid, request.form.get("action"))
            save_event(eid, state, rev, f"Kehadiran {vid} pada {pid}")
            flash("Kehadiran tersimpan.", "success")
            return redirect(url_for(".attendance", eid=eid))
        except ValueError as exc:
            flash(str(exc), "error")
            status = 400
    instant = datetime.now(WIB)
    today = instant.date().isoformat() == state.get("date")
    clock = 60 * instant.hour + instant.minute
    latest = {(r["pid"], r["vid"]): r for r in state["attendance"]}
    missing = [pid for pid, vid in state["assignments"].items()
               if today and state["positions"][pid]["start"] <= clock < state["positions"][pid]["end"]
               and not latest.get((pid, vid), {}).get("check_in")]
    return page("ops_attendance.html", eid, state, rev, "Kehadiran", latest=latest, missing=missing), status
