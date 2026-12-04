"""Diagnosis kapasitas pada kelompok kursi dengan interval yang beririsan."""
from collections import defaultdict, deque
from math import isfinite
from time import perf_counter

from .actuals import completed_assignments
from .engine import reasons


class _Limit(Exception):
    """Hentikan analisis sebelum menerbitkan hasil potongan yang belum tuntas."""


def _matching(domains, charge):
    """Augmentasi BFS, lalu cari saksi Hall dari semua kursi yang belum terisi.

    Kanan menyimpan pekerja, kiri menyimpan kursi. Pada setiap augmentasi,
    pembalikan sisi di lintasan menambah ukuran matching tepat satu.
    """
    assigned = {}
    owner = {}
    for root in domains:
        charge()
        queue = deque([root])
        parent = {}
        available = None
        while queue and available is None:
            seat = queue.popleft()
            for vid in domains[seat]:
                charge()
                if vid in parent:
                    continue
                parent[vid] = seat
                if vid not in owner:
                    available = vid
                    break
                queue.append(owner[vid])
        while available is not None:
            seat = parent[available]
            previous = assigned.get(seat)
            assigned[seat] = available
            owner[available] = seat
            available = previous

    unmatched = sorted(domains.keys() - assigned.keys())
    witness = set(unmatched)
    neighbors = set()
    queue = deque(unmatched)
    while queue:
        seat = queue.popleft()
        for vid in domains[seat]:
            charge()
            if vid not in neighbors:
                neighbors.add(vid)
                partner = owner[vid]  # Tanpa augmenting path, seluruh tetangga terpasang.
                if partner not in witness:
                    witness.add(partner)
                    queue.append(partner)
    return dict(matching=assigned, matched_count=len(assigned), deficit=len(unmatched),
                unmatched=unmatched, witness_seats=sorted(witness), witness_candidates=sorted(neighbors))


def analyze_capacity(state, *, max_pairs=100_000, max_steps=1_000_000, time_limit=1.5):
    """Uji batas kapasitas per interval atomik pada acara satu hari yang tervalidasi.

    Domain mempertahankan tugas terkunci serta beban tugas selesai. Penempatan
    lain dapat berpindah. Setiap solusi global yang sah karena itu menginduksi matching di sini.
    Hasil setiap potongan diterbitkan hanya setelah matching dan saksinya selesai.
    """
    if type(max_steps) is not int or type(max_pairs) is not int or min(max_steps, max_pairs) < 0:
        raise ValueError("Batas pemeriksaan harus berupa bilangan bulat nonnegatif.")
    if type(time_limit) not in (int, float) or not isfinite(time_limit) or time_limit < 0:
        raise ValueError("Batas waktu harus terhingga dan nonnegatif.")
    completed = completed_assignments(state)
    positions = {pid: pos for pid, pos in state["positions"].items() if pid not in completed}
    volunteers = state["volunteers"]
    fixed = {**completed, **state["locks"]}
    # Kursi selesai tetap menyumbang beban, tetapi tidak memerlukan kandidat lagi.
    # Pemeriksaan kandidat di bawah hanya berlaku untuk kursi yang belum selesai.
    eligibility_state = {**state, "completed": {}}
    deadline = perf_counter() + time_limit
    visited = 0
    result = dict(status="complete", reason="", windows=[], total_windows=0, domains=None,
                  peak_shortage=0, skill_deficits=[])

    def charge(n=1):
        nonlocal visited
        visited += n
        if visited > max_steps:
            raise _Limit("Batas operasi analisis tercapai.")
        if perf_counter() >= deadline:
            raise _Limit("Batas waktu analisis tercapai.")

    try:
        # Buat daftar jendela terlebih dahulu agar laporan dapat menyebut cakupan pemeriksaan.
        starts, ends = defaultdict(list), defaultdict(list)
        for pid, p in positions.items():
            starts[p["start"]].append(pid)
            ends[p["end"]].append(pid)
        times = sorted(starts.keys() | ends.keys())
        spans = list(zip(times, times[1:]))
        ongoing = 0
        for start, _ in spans:
            ongoing += len(starts[start]) - len(ends[start])
            result["total_windows"] += int(ongoing > 0)
        if len(positions) * len(volunteers) > max_pairs:
            raise _Limit("Jumlah pasangan kursi–relawan melebihi batas analisis.")
        charge()
        # reasons hanya memerlukan tugas milik kandidat yang diperiksa. Kunci
        # kursi tujuan masih diperiksa langsung pada state['locks'].
        locked_by_person = defaultdict(dict)
        for pid, vid in fixed.items():
            if pid not in state["positions"] or vid not in volunteers or (
                    pid in completed and completed[pid] != vid):
                result.update(status="invalid_locks", reason=f"Penugasan tetap {pid} tidak valid.",
                              peak_shortage=None)
                return result
            locked_by_person[vid][pid] = vid
        for pid, vid in state["locks"].items():
            if pid in completed:
                continue
            charge(1 + len(locked_by_person[vid]))
            errors = reasons(eligibility_state, pid, vid, locked_by_person[vid])
            if errors:
                result.update(status="invalid_locks", reason=f"Kunci {pid}: " + " ".join(errors),
                              peak_shortage=None)
                return result

        domains = {}
        ordered_volunteers = sorted(volunteers)
        for pid in sorted(positions):
            charge()
            candidates = []
            # Satu kursi terkunci harus ditempati pemilik kuncinya.
            for vid in ([fixed[pid]] if pid in fixed else ordered_volunteers):
                charge(1 + len(locked_by_person[vid]))
                if not reasons(eligibility_state, pid, vid, locked_by_person[vid]):
                    candidates.append(vid)
            domains[pid] = candidates
        result["domains"] = domains

        active = set()
        for start, end in spans:
            active.difference_update(ends[start])
            active.update(starts[start])
            if not active:
                continue
            charge(len(active))
            window = _matching({pid: domains[pid] for pid in sorted(active)}, charge)
            # Hitungan per keterampilan mempertahankan tampilan matriks V2.
            demands = defaultdict(int)
            supplies = defaultdict(set)
            for pid in active:
                for skill in positions[pid]["skills"]:
                    charge(1 + len(domains[pid]))
                    demands[skill] += 1
                    supplies[skill].update(domains[pid])
            skill_deficits = [(start, skill, count, len(supplies[skill]))
                             for skill, count in sorted(demands.items())
                             if count > len(supplies[skill])]
            window.update(start=start, end=end, demand=len(active))
            result["windows"].append(window)
            result["skill_deficits"].extend(skill_deficits)
            result["peak_shortage"] = max(result["peak_shortage"], window["deficit"])
    except _Limit as exc:
        result.update(status="limited", reason=str(exc))
        if not result["windows"]:
            result["peak_shortage"] = None
    return result
