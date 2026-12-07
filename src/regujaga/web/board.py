"""Papan penempatan, diagnosis lokal, dan eksperimen pada satu snapshot acara."""
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from threading import Lock
from uuid import uuid4

from flask import (Blueprint, abort, current_app, flash, make_response, redirect,
                   render_template, request, url_for)

from . import format_clock as clock
from ..engine import (TRACE_LIMIT, TRACE_MAX_PEOPLE, TRACE_MAX_SEATS, covers, objective,
                      reasons, solve, validate)
from . import store
from .roster_fields import timespan
from ..strategy import select_portfolio


bp = Blueprint("board", __name__)
METHODS = {"greedy": "Greedy", "improved": "Improved Greedy",
           "backtracking": "Backtracking", "optimized": "Backtracking + MRV/LCV",
           "local": "Hill climbing"}
VIEWS = {"table": "Tabel", "calendar": "Kalender", "timeline": "Linimasa",
         "person": "Per relawan", "division": "Per divisi", "location": "Per lokasi"}
STATUS = {"optimal": "Optimal terbukti", "heuristic": "Heuristik",
          "node_limit": "Batas node tercapai", "time_limit": "Batas waktu tercapai"}
# Maksimum dua pencarian berat untuk seluruh proses lokal. Riwayat pekerjaan
# sementara dipisahkan per aplikasi; jadwal yang disahkan tersimpan di SQLite.
_pool = ThreadPoolExecutor(max_workers=2, thread_name_prefix="regujaga")
_jobs_lock = Lock()


def _page(template, eid, state, rev, title, **kwargs):
    return render_template(template, eid=eid, state=state, rev=rev, title=title,
                           clock=clock, methods=METHODS, statuses=STATUS, **kwargs)


def _revision(rev):
    if request.form.get("rev", type=int) != rev:
        raise ValueError("Data acara telah berubah. Muat ulang sebelum melanjutkan.")


def _limits():
    try:
        nodes = int(request.form.get("nodes", 10000))
        seconds = float(request.form.get("seconds", 1))
    except ValueError as exc:
        raise ValueError("Anggaran pencarian harus berupa angka.") from exc
    if not (0 <= nodes <= 100000 and 0 <= seconds <= 5):
        raise ValueError("Gunakan batas 0–100.000 node dan 0–5 detik per metode.")
    return nodes, seconds


def _run(app, eid, state, rev, kind, method, nodes, seconds):
    with app.app_context():
        if kind in ("schedule", "draft"):
            active = state["assignments"] if kind == "schedule" else None
            result = solve(state, method=method, max_nodes=nodes, time_limit=seconds, incumbent=active)
            errors = validate(state, result["assignment"])
            if errors:
                raise ValueError("Hasil gagal diverifikasi: " + "; ".join(errors))
            if kind == "draft":
                return store.create_draft(eid, result["assignment"], state["locks"], rev,
                                          f"Usulan dari {METHODS[method]}")
            if result["status"] in {"node_limit", "time_limit"} and result["assignment"] == active:
                if store.get_event(eid)[1] != rev:
                    raise ValueError("Revisi berubah selama perhitungan. Muat ulang papan.")
                return None
            state["assignments"] = result["assignment"]
            state["last_run"] = result
            reason = f"Susun jadwal dengan {METHODS[method]}"
        else:
            comparison = []
            runs = {}
            for key in METHODS:
                result = solve(state, method=key, max_nodes=nodes, time_limit=seconds)
                runs[key] = result
                counts = Counter(result["assignment"].values())
                row = {k: v for k, v in result.items() if k != "assignment"}
                row["distribution"] = {vid: counts[vid] for vid in state["volunteers"]}
                row["violations"] = len(validate(state, result["assignment"]))
                comparison.append(row)
            portfolio = select_portfolio(state, runs)
            state["benchmarks"] = comparison
            state["benchmark_rev"] = rev
            state["benchmark_total"] = len(state["positions"])
            state["benchmark_limits"] = [nodes, seconds]
            reason = "Bandingkan lima algoritma pada snapshot acara"
        # Compare-and-swap di transaksi write; pekerjaan lama selalu ditolak.
        saved_rev = store.save_event(eid, state, rev, reason)
        if kind == "lab":
            # Jadwal usulan hanya berasal dari pekerjaan lokal ini. Cadangan JSON
            # atau hasil benchmark lama tidak dapat menyisipkan usulan draf.
            with _jobs_lock:
                cache = app.extensions.setdefault("regujaga_strategies", {})
                cache.pop(eid, None)
                if len(cache) >= 16:
                    del cache[next(iter(cache))]
                cache[eid] = (saved_rev, portfolio)
        return saved_rev


def _submit(eid, kind):
    state, rev = store.get_event(eid)
    destination = "board.lab" if kind == "lab" else "board.schedule"
    try:
        _revision(rev)
        nodes, seconds = _limits()
        if kind == "schedule":
            save = request.form.get("save", "active")
            if save not in ("active", "draft"):
                raise ValueError("Tujuan penyimpanan tidak dikenal.")
            if save == "draft":
                kind = "draft"
        method = request.form.get("method", "optimized")
        if method not in METHODS:
            raise ValueError("Metode penjadwalan tidak dikenal.")
        app = current_app._get_current_object()
        with _jobs_lock:
            jobs = app.extensions.setdefault("regujaga_jobs", {})
            active = [entry for entry in jobs.values() if not entry[2].done()]
            if any(entry[0] == eid for entry in active):
                raise ValueError("Ada perhitungan yang sedang berjalan pada acara ini.")
            if len(active) >= 2:
                raise ValueError("Kedua pekerja sedang menghitung. Coba lagi setelah satu selesai.")
            # Batasi memori dan pertahankan hasil selesai paling baru.
            if len(jobs) >= 64:
                oldest = next(k for k, entry in jobs.items() if entry[2].done())
                del jobs[oldest]
            token = uuid4().hex
            future = _pool.submit(_run, app, eid, state, rev, kind, method, nodes, seconds)
            jobs[token] = (eid, kind, future)
        return redirect(url_for("board.job", eid=eid, token=token), code=303)
    except ValueError as exc:
        flash(str(exc), "error")
        return redirect(url_for(destination, eid=eid), code=303)


@bp.post("/e/<int:eid>/board/optimize")
def optimize(eid):
    return _submit(eid, "schedule")


@bp.post("/e/<int:eid>/lab/run")
def experiment(eid):
    return _submit(eid, "lab")


@bp.get("/e/<int:eid>/jobs/<token>")
def job(eid, token):
    state, rev = store.get_event(eid)
    with _jobs_lock:
        entry = current_app.extensions.get("regujaga_jobs", {}).get(token)
    if not entry or entry[0] != eid:
        abort(404)
    _, kind, future = entry
    destination = "board.lab" if kind == "lab" else "board.schedule"
    if future.done():
        try:
            saved = future.result()
            if kind == "draft":
                flash(f"Draf {saved} tersedia untuk ditinjau pada riwayat jadwal.", "success")
                return redirect(f"/e/{eid}/history")
            if saved is None:
                flash("Batas pencarian tercapai. Jadwal aktif tetap dipertahankan.")
            else:
                flash(f"Perhitungan selesai dan tersimpan pada revisi {saved}.", "success")
        except (ValueError, LookupError) as exc:
            flash(f"Hasil tidak diterapkan. {exc}", "error")
        except Exception:
            current_app.logger.exception("Pekerjaan ReguJaga gagal, acara %s", eid)
            flash("Perhitungan gagal. Periksa log aplikasi.", "error")
        return redirect(url_for(destination, eid=eid))
    response = make_response(_page("board_job.html", eid, state, rev, "Perhitungan berlangsung"))
    response.headers["Refresh"] = "1"
    response.headers["Cache-Control"] = "no-store"
    return response


@bp.get("/e/<int:eid>/board")
def schedule(eid):
    state, rev = store.get_event(eid)
    view = request.args.get("view", "table")
    if view not in VIEWS:
        abort(400)
    location = request.args.get("location", "")
    query = request.args.get("q", "").strip().casefold()
    status = request.args.get("status", "")
    rows = []
    groups = defaultdict(list)
    session_filter = request.args.get("session", "")
    from_time = request.args.get("from_time", "")
    to_time = request.args.get("to_time", "")
    time_error = None
    try:
        lower, upper = timespan(from_time or "00:00", to_time or "24:00")
    except ValueError as exc:
        time_error = str(exc)
        lower, upper = 0, 1440
    sessions = set()
    for p in sorted(state["positions"].values(), key=lambda p: (p["start"], p["id"])):
        session_label = f"{clock(p['start'])}–{clock(p['end'])}"
        sessions.add(session_label)
        if location and p["location"] != location:
            continue
        if time_error:
            continue
        if p["end"] <= lower or p["start"] >= upper:
            continue
        if session_filter and session_label != session_filter:
            continue
        pid = p["id"]
        vid = state["assignments"].get(pid)
        name = state["volunteers"].get(vid, {}).get("name", "Belum terisi")
        locked = pid in state["locks"]
        if ((status == "vacant" and vid) or (status == "filled" and not vid)
                or (status == "locked" and not locked)):
            continue
        fields = (pid, p["name"], p["division"], p["location"], vid or "", name, p["priority"])
        if query and not any(query in field.casefold() for field in fields):
            continue
        row = dict(p, volunteer=name, vid=vid, locked=locked)
        rows.append(row)
        key = {"person": f"{name} ({vid})" if vid else name, "division": p["division"],
               "location": p["location"], "calendar": clock(p["start"] // 60 * 60)}.get(view)
        groups[key].append(row)
    start = min((r["start"] for r in rows), default=0)
    end = max((r["end"] for r in rows), default=1440)
    # Align the ruler to clock boundaries and leave room for legible labels on phones.
    span = end - start
    step = next(n for n in (1, 5, 15, 30, 60, 120, 240) if span <= 6 * n)
    start = start // step * step
    end = (end + step - 1) // step * step
    return _page("board.html", eid, state, rev, "Papan jadwal", rows=rows, seat_groups=groups,
                 location=location, view=view, views=VIEWS, query=request.args.get("q", ""), status=status,
                 sessions=sorted(sessions), session_filter=session_filter, time_error=time_error, from_time=from_time, to_time=to_time,
                 start=start, end=end, ticks=range(start, end + 1, step))


@bp.route("/e/<int:eid>/board/seat", methods=["GET", "POST"])
def seat(eid):
    state, rev = store.get_event(eid)
    pid = request.values.get("pid", "")
    if pid not in state["positions"]:
        abort(404)
    board_filters = {key: request.args[key] for key in ("q", "status", "location", "session", "from_time", "to_time") if request.args.get(key)}
    if request.args.get("view") in VIEWS:
        board_filters["view"] = request.args["view"]
    assignment = state["assignments"]
    locks = state["locks"]
    current = assignment.get(pid)
    if request.method == "POST":
        try:
            _revision(rev)
            action = request.form.get("action", "")
            if action == "unlock" and pid in locks:
                del locks[pid]
            elif action == "lock" and current and pid not in locks:
                locks[pid] = current
            elif action == "assign" and pid not in locks:
                vid = request.form.get("vid", "")
                if vid:
                    if vid not in state["volunteers"]:
                        raise ValueError("Relawan tidak dikenal.")
                    errors = reasons(state, pid, vid, assignment)
                    if errors:
                        raise ValueError("; ".join(errors))
                    assignment[pid] = vid
                else:
                    assignment.pop(pid, None)
            else:
                raise ValueError("Tindakan tidak tersedia. Periksa kunci dan penugasan.")
            errors = validate(state, assignment)
            if errors:
                raise ValueError("; ".join(errors))
            state.pop("last_run", None)
            store.save_event(eid, state, rev, f"Penempatan manual {pid} ({action})")
            flash("Penempatan disimpan.", "success")
        except ValueError as exc:
            flash(str(exc), "error")
        return redirect(url_for("board.seat", eid=eid, pid=pid, **board_filters), code=303)
    candidates = []
    counts = Counter()
    for vid, v in state["volunteers"].items():
        failures = reasons(state, pid, vid, assignment)
        counts.update(failures)
        candidates.append((v, failures))
    candidates.sort(key=lambda item: (len(item[1]), item[0]["name"].casefold(), item[0]["id"]))
    feasible = [v for v, failures in candidates if not failures]
    impact = None
    if current:
        without = {key: value for key, value in assignment.items() if key != pid}
        before = objective(state, without)
        after = objective(state, assignment)
        impact = dict(task_spread=after[4]-before[4], minute_spread=after[5]-before[5],
                      preference=before[6]-after[6])
    return _page("board_seat.html", eid, state, rev, "Detail penempatan", p=state["positions"][pid],
                 vid=current, candidates=candidates, eligible=feasible, counts=counts, impact=impact, board_filters=board_filters)


def matrix_data(state, row_page=1, time_page=1, skill_page=1, witness_page=1):
    from ..capacity import analyze_capacity

    positions = list(state["positions"].values())
    volunteers = list(state["volunteers"].values())
    windows = sorted({(p["start"], p["end"]) for p in positions})
    skills = sorted({k for p in positions for k in p["skills"]} |
                    {k for v in volunteers for k in v["skills"]})
    def page(items, requested, size):
        count = max(1, (len(items) + size - 1) // size)
        index = max(1, min(requested, count))
        return items[(index - 1) * size:index * size], index, count

    volunteers, row_page, row_pages = page(volunteers, row_page, 60)
    windows, time_page, time_pages = page(windows, time_page, 16)
    skills, skill_page, skill_pages = page(skills, skill_page, 16)
    occupied = defaultdict(list)
    for pid, vid in state["assignments"].items():
        occupied[vid].append(state["positions"][pid])
    availability = {}
    for v in volunteers:
        row = []
        for start, end in windows:
            tasks = [p["id"] for p in occupied[v["id"]] if p["start"] < end and start < p["end"]]
            available = (v["status"] not in ("cancelled", "absent")
                         and covers(v["availability"], start, end))
            row.append(", ".join(tasks) if tasks else ("Tersedia" if available else "Tidak tersedia"))
        availability[v["id"]] = row
    diagnosis = analyze_capacity(state)
    domains = diagnosis["domains"] or {}
    worst = max(diagnosis["windows"], key=lambda w: w["deficit"], default=None)
    seat_ids = worst["witness_seats"] if worst else []
    witness_rows, witness_page, witness_pages = page(list(enumerate(seat_ids, 1)), witness_page, 16)
    return dict(windows=windows, skills=skills, availability=availability, diagnosis=diagnosis,
                witness=worst if worst and worst["deficit"] else None,
                witness_rows=witness_rows, witness_page=witness_page, witness_pages=witness_pages,
                view_volunteers=volunteers, row_page=row_page, row_pages=row_pages,
                time_page=time_page, time_pages=time_pages, skill_page=skill_page, skill_pages=skill_pages,
                deficits=diagnosis["skill_deficits"],
                scarcity=sorted(domains.items(), key=lambda item: (len(item[1]), item[0])))


@bp.get("/e/<int:eid>/matrix")
def matrix(eid):
    state, rev = store.get_event(eid)
    matrix_view = matrix_data(state, request.args.get("row", 1, type=int),
                              request.args.get("time", 1, type=int), request.args.get("skill", 1, type=int),
                              request.args.get("witness", 1, type=int))
    return _page("board_matrix.html", eid, state, rev, "Matriks kapasitas", **matrix_view)


def _portfolio_for_revision(eid, rev):
    with _jobs_lock:
        cached = current_app.extensions.get("regujaga_strategies", {}).get(eid)
    if cached and cached[0] == rev:
        return cached[1]
    return None


@bp.post("/e/<int:eid>/lab/proposal")
def strategy_draft(eid):
    state, rev = store.get_event(eid)
    _revision(rev)
    portfolio = _portfolio_for_revision(eid, rev)
    goal = request.form.get("goal")
    if not portfolio or goal not in portfolio["winners"]:
        raise ValueError("Hitung ulang perbandingan Lab pada revisi ini untuk membuat draf.")
    method = portfolio["winners"][goal]
    if method == "active":
        raise ValueError("Pilihan ini sudah merupakan jadwal aktif.")
    assignment = portfolio["assignments"][method]
    draft = store.create_draft(eid, assignment, state["locks"], rev,
                               f"Pilihan {goal} dari Lab · {METHODS[method]}")
    return redirect(url_for("history.timeline", eid=eid, draft=draft, _anchor="usulan"), code=303)


def _is_benchmark_stale(eid, state, rev):
    """Periksa apakah hasil benchmark sudah tertinggal dari perubahan operasional terbaru."""
    if not state.get("benchmarks"):
        return False
    if state.get("benchmark_total") != len(state["positions"]):
        return True
    b_rev = state.get("benchmark_rev")
    if b_rev == rev:
        return False
    if type(b_rev) is not int or b_rev < 1 or b_rev >= rev:
        return True
    try:
        base = store.version(eid, b_rev)
    except LookupError:
        return True
    ignored = {"benchmarks", "benchmark_rev", "benchmark_total", "benchmark_limits", "last_run"}
    cur_op = {k: v for k, v in state.items() if k not in ignored}
    base_op = {k: v for k, v in base.items() if k not in ignored}
    return cur_op != base_op


@bp.route("/e/<int:eid>/lab", methods=["GET", "POST"])
def lab(eid):
    state, rev = store.get_event(eid)
    trace, result = [], None
    if request.method == "POST":
        _revision(rev)
        result = solve(state, method="optimized", max_nodes=1200, time_limit=0.35, trace=trace)
    return _page("board_lab.html", eid, state, rev, "Lab optimasi", events=store.list_events(),
                 portfolio=_portfolio_for_revision(eid, rev),
                 benchmark_stale=_is_benchmark_stale(eid, state, rev),
                 trace=trace, trace_result=result, trace_limit=TRACE_LIMIT,
                 max_people=TRACE_MAX_PEOPLE, max_seats=TRACE_MAX_SEATS)
