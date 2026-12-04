"""Bandingkan satu absensi dengan penambahan cadangan berprofil sama."""
from .engine import UNAVAILABLE, solve, validate
from .operations import differences, next_id
from .resilience import absence_snapshot


def compare_reserves(state, absent_id, profile_id, max_extra=3, *, max_nodes=1200, case_seconds=0.3):
    """Cari batas kebutuhan salinan profil untuk mengisi semua kursi Critical.

    Menambah orang tidak menghilangkan solusi lama. Kekurangan yang terbukti
    pada k salinan juga membatasi seluruh k yang lebih kecil. Sebuah jadwal
    saksi memberi batas atas meski pencarian belum terbukti optimal.
    """
    if type(max_extra) is not int or not 1 <= max_extra <= 4:
        raise ValueError("Batas cadangan harus antara 1 dan 4 orang.")
    profile = state["volunteers"].get(profile_id)
    if not profile or profile["status"] in UNAVAILABLE:
        raise ValueError("Pilih profil aktif sebagai contoh cadangan.")
    altered, _ = absence_snapshot(state, absent_id)
    critical_total = sum(p["priority"] == "Critical" for p in state["positions"].values())
    previous = state["assignments"]
    witness = altered["assignments"]
    rows = []
    examples = []
    extra_ids = []
    lower, upper = 0, None
    for copies in range(max_extra + 1):
        if copies:
            vid = next_id(altered["volunteers"], "SIM")
            extra_ids.append(vid)
            altered["volunteers"][vid] = dict(profile, id=vid, name=f"Cadangan simulasi {copies}",
                                              status="active", reserve=True)
        result = solve(altered, previous=previous, incumbent=witness,
                       max_nodes=max_nodes, time_limit=case_seconds)
        witness = result["assignment"]
        errors = validate(altered, witness)
        if errors:
            raise ValueError("Hasil simulasi tidak sah. " + " ".join(errors))
        if critical_total == 0:
            verdict = "not_applicable"
        elif result["critical"] == critical_total:
            verdict = "recoverable"
            if upper is None:
                upper = copies
        elif result["optimal"]:
            verdict = "proven_shortfall"
            lower = copies + 1
        else:
            verdict = "unknown"
        rows.append(dict(copies=copies, coverage=result["coverage"], critical=result["critical"],
                         solver_status=result["status"], verdict=verdict))
        if copies <= 1:
            examples.append(result)
        # Tetap uji k=1 untuk memperlihatkan perbandingan konkret 0 lawan 1.
        if copies >= 1 and (not critical_total or upper is not None):
            break
    if not critical_total:
        status = "not_applicable"
    elif upper is not None:
        status = "minimum_proven" if lower == upper else "bounded"
    else:
        status = "insufficient" if lower > max_extra else "unresolved"
    before, after = examples
    return dict(absent_name=state["volunteers"][absent_id]["name"], profile_name=profile["name"],
                reserve_id=extra_ids[0], before=before, after=after, total=len(state["positions"]),
                critical_total=critical_total, changed_seats=differences(before["assignment"], after["assignment"]),
                reserve_seats=sorted(pid for pid, vid in after["assignment"].items() if vid == extra_ids[0]),
                reserve_plan=dict(limit=max_extra, target=critical_total, lower=lower, upper=upper,
                                  status=status, rows=rows))
