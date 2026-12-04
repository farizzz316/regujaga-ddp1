"""Analisis berbatas pada snapshot per acara. Seluruh hasil bersifat baca-saja."""
from threading import BoundedSemaphore

from flask import Blueprint, abort, render_template, request

from ..operations import number
from ..reserves import compare_reserves
from ..resilience import analyze_n_minus_one
from .store import get_event

bp = Blueprint("planning", __name__)
_slots = BoundedSemaphore(2)
CASE_SECONDS = 0.3
CASE_NODES = 1200
ANALYSIS_SECONDS = 3


@bp.route("/e/<int:eid>/planning", methods=["GET", "POST"])
def overview(eid):
    state, rev = get_event(eid)
    analysis = experiment = None
    if request.method == "POST":
        if request.form.get("rev", type=int) != rev:
            abort(409, description="Revisi acara berubah. Muat ulang sebelum menghitung.")
        if not _slots.acquire(blocking=False):
            abort(429, description="Dua analisis sedang berjalan. Coba kembali sesaat lagi.")
        try:
            action = request.form.get("action")
            if action == "resilience":
                analysis = analyze_n_minus_one(state, total_seconds=ANALYSIS_SECONDS,
                                               case_seconds=CASE_SECONDS, max_nodes=CASE_NODES)
            elif action == "counterfactual":
                limit = number(request.form.get("max_extra", 3), "Batas cadangan", 1, 4)
                experiment = compare_reserves(state, request.form.get("vid"),
                                              request.form.get("reserve_vid"), limit,
                                              max_nodes=CASE_NODES, case_seconds=CASE_SECONDS)
            else:
                abort(400, description="Pilih analisis yang tersedia.")
        finally:
            _slots.release()
        if get_event(eid)[1] != rev:
            abort(409, description="Revisi acara berubah selama analisis. Hitung ulang pada data terbaru.")
    return render_template("planning.html", eid=eid, state=state, rev=rev, analysis=analysis,
                           experiment=experiment, case_seconds=CASE_SECONDS, case_nodes=CASE_NODES,
                           analysis_seconds=ANALYSIS_SECONDS, title="Perencanaan cadangan")
