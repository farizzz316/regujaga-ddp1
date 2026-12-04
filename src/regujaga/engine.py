"""Penjadwalan interval untuk aplikasi web. Satu posisi mewakili satu kursi."""
from collections import Counter, defaultdict
from math import isfinite
from time import perf_counter

from .actuals import completed_assignments


PRIORITY = {"Critical": 0, "High": 1, "Normal": 2}
UNAVAILABLE = {"absent", "cancelled"}
METHODS = ("greedy", "improved", "backtracking", "optimized", "local")


def covers(windows, start, end):
    """Gabungan rentang yang bersinggungan juga dapat menutupi satu shift."""
    cursor = start
    for left, right in sorted(windows):
        if left > cursor:
            break
        cursor = max(cursor, right)
        if cursor >= end:
            return True
    return False


def _eligible(vol, pos):
    errors = []
    if vol["status"] in UNAVAILABLE:
        errors.append("Relawan batal atau tidak hadir.")
    if not covers(vol["availability"], pos["start"], pos["end"]):
        errors.append("Waktu shift di luar ketersediaan.")
    missing = [skill for skill, level in pos["skills"].items()
               if vol["skills"].get(skill, 0) < level or skill not in vol["skills"]]
    if missing:
        errors.append("Keterampilan atau level kurang: " + ", ".join(sorted(missing)) + ".")
    return errors


def _workload(vol, pos, others, travel):
    errors = []
    if len(others) >= vol["max_tasks"]:
        errors.append("Batas jumlah tugas terlampaui.")
    minutes = pos["end"] - pos["start"] + sum(p["end"] - p["start"] for p in others)
    if minutes > vol["max_minutes"]:
        errors.append("Batas durasi kerja terlampaui.")
    for p in others:
        gap = max(pos["start"] - p["end"], p["start"] - pos["end"])
        if gap < 0:
            errors.append(f"Waktu bertabrakan dengan {p['id']}.")
        elif gap < vol["rest"]:
            errors.append(f"Istirahat dari/ke {p['id']} terlalu singkat.")
        elif p["location"] != pos["location"] and gap < vol["rest"] + travel:
            errors.append(f"Waktu perpindahan lokasi dari/ke {p['id']} tidak cukup.")
    return errors


def reasons(state, pid, vid, assignment):
    """Kendala lokal untuk menempatkan vid di pid, mengganti isi lama pid."""
    people, positions = state["volunteers"], state["positions"]
    if pid not in positions:
        return [f"Posisi {pid} tidak ditemukan."]
    if vid not in people:
        return [f"Relawan {vid} tidak ditemukan."]
    completed = completed_assignments(state)
    if pid in completed:
        if completed[pid] != vid:
            return ["Shift telah selesai dan petugas aktual tidak dapat diganti."]
        return []
    vol, pos = people[vid], positions[pid]
    peers = [positions[k] for k, v in assignment.items() if v == vid and k != pid and k in positions]
    errors = _eligible(vol, pos) + _workload(vol, pos, peers, state.get("travel", 0))
    if pid in state.get("locks", {}) and state["locks"][pid] != vid:
        errors.append("Kursi terkunci untuk relawan lain.")
    return errors


def validate(state, assignment):
    """Validasi lengkap untuk jadwal otomatis, manual, hasil impor dan restore."""
    errors = []
    for pid, vid in assignment.items():
        errors.extend(f"{pid}: {why}" for why in reasons(state, pid, vid, assignment))
    for pid, vid in completed_assignments(state).items():
        if assignment.get(pid) != vid:
            errors.append(f"{pid}: shift selesai wajib mencatat petugas aktual {vid}.")
    for pid, vid in state.get("locks", {}).items():
        if assignment.get(pid) != vid:
            errors.append(f"{pid}: penugasan terkunci untuk {vid} wajib dipertahankan.")
    return errors


def _preferred(vol, pos):
    return pos["name"] in vol["preferences"] or bool(set(vol["preferences"]).intersection(pos["skills"]))


def objective(state, assignment, previous=None):
    """Biaya leksikografis. Setiap komponen diminimalkan, dari kiri ke kanan."""
    people = state["volunteers"]
    by_person = defaultdict(list)
    counts = Counter()
    matched = reserves = 0
    for pid, vid in assignment.items():
        pos = state["positions"][pid]
        by_person[vid].append(pos)
        counts[pos["priority"]] += 1
        matched += _preferred(people[vid], pos)
        reserves += bool(people[vid]["reserve"])
    count_sq = minute_sq = total_minutes = waiting = moves = 0
    for shifts in by_person.values():
        shifts.sort(key=lambda p: p["start"])
        minutes = sum(p["end"] - p["start"] for p in shifts)
        total_minutes += minutes
        count_sq += len(shifts) ** 2
        minute_sq += minutes ** 2
        for first, second in zip(shifts, shifts[1:]):
            moves += first["location"] != second["location"]
            waiting += second["start"] - first["end"]
    n = sum(v["status"] not in UNAVAILABLE or vid in by_person for vid, v in people.items())
    changes = 0 if previous is None else sum(assignment.get(k) != previous.get(k)
                                              for k in assignment.keys() | previous.keys())
    return (-counts["Critical"], -counts["High"], -len(assignment), changes,
            n * count_sq - len(assignment) ** 2, n * minute_sq - total_minutes ** 2,
            -matched, reserves, moves, waiting)


TRACE_LIMIT = 32
TRACE_MAX_SEATS = 12
TRACE_MAX_PEOPLE = 16


def solve(state, method="optimized", previous=None, max_nodes=10000, time_limit=1.0, *,
          incumbent=None, trace=None):
    """Cari jadwal tanpa memutasi state. Batas waktu dalam detik, node untuk DFS."""
    if method not in METHODS:
        raise ValueError("Metode penjadwalan tidak dikenal.")
    if type(max_nodes) is not int or max_nodes < 0:
        raise ValueError("Batas node harus berupa bilangan bulat nonnegatif.")
    if type(time_limit) not in (float, int) or not isfinite(time_limit) or time_limit < 0:
        raise ValueError("Batas waktu harus berupa angka nonnegatif terhingga.")
    started = perf_counter()
    deadline = started + time_limit
    people, positions = state["volunteers"], state["positions"]
    if trace is not None and (method != "optimized" or len(positions) > TRACE_MAX_SEATS
                              or len(people) > TRACE_MAX_PEOPLE):
        raise ValueError(f"Jejak MRV/LCV tersedia hingga {TRACE_MAX_SEATS} kursi dan {TRACE_MAX_PEOPLE} relawan.")
    locked = {**state.get("locks", {}), **completed_assignments(state)}
    issues = validate(state, locked)
    if issues:
        raise ValueError("Penugasan terkunci tidak valid. " + " ".join(issues))
    pids = sorted(positions)
    vid_order = sorted(people)
    work = locked.copy()
    loads = defaultdict(list)
    for pid, vid in work.items():
        loads[vid].append(positions[pid])
    best = locked.copy()

    def rank(assignment):
        signature = tuple((p not in assignment, assignment.get(p, "")) for p in pids)
        return objective(state, assignment, previous), signature

    best_rank = rank(best)
    # Pengusul jadwal (mis. board atau analisis gangguan) dapat memberikan
    # saksi layak. Verifikasi selalu dilakukan, termasuk pada budget nol.
    if incumbent is not None:
        invalid = validate(state, incumbent)
        if invalid:
            raise ValueError("Jadwal awal tidak valid. " + " ".join(invalid))
        candidate_rank = rank(incumbent)
        if candidate_rank < best_rank:
            best, best_rank = incumbent.copy(), candidate_rank

    def consider():
        nonlocal best, best_rank
        candidate = rank(work)
        if candidate < best_rank:
            best, best_rank = work.copy(), candidate
            if trace is not None and len(trace) < TRACE_LIMIT:
                trace.append(dict(kind="incumbent", node=nodes, assignment=best.copy(),
                                  score=list(best_rank[0])))

    def fits(pid, vid):
        return not _workload(people[vid], positions[pid], loads[vid], state.get("travel", 0))

    def place(pid, vid):
        work[pid] = vid
        loads[vid].append(positions[pid])

    def undo(pid):
        loads[work.pop(pid)].pop()

    nodes = pruned = forced_empty = moves_tested = accepted_moves = 0
    status = "heuristic"
    try:
        def check_time():
            if perf_counter() >= deadline:
                raise TimeoutError

        domains = {}
        for pid, pos in positions.items():
            if pid not in locked:
                check_time()
                domains[pid] = [v for v in vid_order if not _eligible(people[v], pos) and fits(pid, v)]

        if method == "greedy":
            order = list(domains)
        else:
            order = sorted(domains, key=lambda k: (PRIORITY[positions[k]["priority"]], len(domains[k]), k))
        for pid in order:
            check_time()
            choices = [v for v in domains[pid] if fits(pid, v)]
            if choices:
                if method != "greedy":
                    choices.sort(key=lambda v: (previous is not None and previous.get(pid) != v,
                                                len(loads[v]), not _preferred(people[v], positions[pid]),
                                                people[v]["reserve"], v))
                place(pid, choices[0])
        consider()
        if method == "local":
            work = best.copy()
            # Hill climbing: isi kursi kosong atau ganti penghuni satu kursi.
            # Pertahankan hanya perubahan legal dengan biaya yang lebih kecil.
            improving = True
            while improving:
                improving = False
                for pid in order:
                    old = work.get(pid)
                    for vid in domains[pid]:
                        check_time()
                        if vid == old:
                            continue
                        if moves_tested >= max_nodes:
                            status = "node_limit"
                            break
                        moves_tested += 1
                        if reasons(state, pid, vid, work):
                            continue
                        work[pid] = vid
                        cost, signature = rank(work)
                        if cost < best_rank[0]:
                            best = work.copy()
                            best_rank = (cost, signature)
                            accepted_moves += 1
                            improving = True
                            break
                        if old is None:
                            del work[pid]
                        else:
                            work[pid] = old
                    if status == "node_limit":
                        break
                if status == "node_limit":
                    break
        else:
            for pid in reversed(list(work)):
                if pid not in locked:
                    undo(pid)

        def search(remaining):
            """Satu frame DFS. Yield mengirim domain anak ke stack eksplisit."""
            nonlocal nodes, pruned, forced_empty, status
            check_time()
            if nodes >= max_nodes:
                status = "node_limit"
                return
            nodes += 1
            if not remaining:
                consider()
                return
            if method == "optimized":
                # Domain hanya menyusut. Posisi tanpa kandidat pasti kosong di cabang ini.
                viable = {k: vs for k, vs in remaining.items() if vs}
                forced_empty += len(remaining) - len(viable)
                if trace is not None and len(trace) < TRACE_LIMIT and len(remaining) > len(viable):
                    trace.append(dict(kind="empty", node=nodes, assignment=work.copy(),
                                      empty=sorted(remaining.keys() - viable.keys())))
                if not viable:
                    consider()
                    return
                possible = Counter(positions[k]["priority"] for k in (*work, *viable))
                upper_cost = (-possible["Critical"], -possible["High"], -sum(possible.values()))
                if upper_cost > best_rank[0][:3]:
                    pruned += 1
                    if trace is not None and len(trace) < TRACE_LIMIT:
                        trace.append(dict(kind="bound", node=nodes, assignment=work.copy(),
                                          possible=[-x for x in upper_cost],
                                          best=[-x for x in best_rank[0][:3]]))
                    return
                pid = min(viable, key=lambda k: (len(viable[k]), PRIORITY[positions[k]["priority"]], k))
                if trace is not None and len(trace) < TRACE_LIMIT:
                    trace.append(dict(kind="mrv", node=nodes, pid=pid, assignment=work.copy(),
                                      counts={k: len(values) for k, values in viable.items()}))
                rest = {k: values for k, values in viable.items() if k != pid}

                # LCV menghitung opsi yang hilang akibat pilihan ini; hanya domain
                # dari relawan terpilih yang dapat berubah setelah satu penugasan.
                ranked = []
                for vid in viable[pid]:
                    check_time()
                    place(pid, vid)
                    lost = {k for k, values in rest.items() if vid in values and not fits(k, vid)}
                    undo(pid)
                    ranked.append((len(lost), vid, lost))
                for _, vid, lost in sorted(ranked):
                    place(pid, vid)
                    if trace is not None and len(trace) < TRACE_LIMIT:
                        trace.append(dict(kind="lcv", node=nodes, pid=pid, vid=vid, assignment=work.copy(),
                                          lost=sorted(lost),
                                          ranking=[(v, n) for n, v, _ in sorted(ranked)]))
                    child = {k: ([other for other in vs if other != vid] if k in lost else vs)
                             for k, vs in rest.items()}
                    yield child
                    undo(pid)
            else:
                pid = next(iter(remaining))
                rest = {k: vs for k, vs in remaining.items() if k != pid}
                for vid in remaining[pid]:
                    if fits(pid, vid):
                        place(pid, vid)
                        yield rest
                        undo(pid)
            if trace is not None and len(trace) < TRACE_LIMIT:
                trace.append(dict(kind="vacancy", node=nodes, pid=pid, assignment=work.copy()))
            yield rest  # Pertimbangkan kursi kosong walau ada kandidat yang layak.

        if method in {"backtracking", "optimized"}:
            status = "optimal"
            stack = [search(domains)]
            while stack:
                check_time()
                child = next(stack[-1], None)
                if status == "node_limit":
                    break
                if child is None:
                    stack.pop()
                else:
                    stack.append(search(child))
    except TimeoutError:
        status = "time_limit"
        # Penugasan parsial yang sedang dibangun tetap memenuhi semua aturan.
        consider()

    score = best_rank[0]
    return {"assignment": best, "method": method, "optimal": status == "optimal", "status": status,
            "partial": len(best) < len(pids), "coverage": len(best), "critical": -score[0],
            "high": -score[1], "changes": score[3], "max_load": max(Counter(best.values()).values(), default=0),
            "score": list(score), "nodes": nodes, "pruned": pruned, "forced_empty": forced_empty,
            "moves_tested": moves_tested, "accepted_moves": accepted_moves,
            "elapsed": perf_counter() - started}
