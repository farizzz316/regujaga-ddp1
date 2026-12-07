"""Acara sintetis yang dapat dibuat ulang dengan ukuran dan seed yang sama."""
from random import Random

SCENARIOS = {
    "seminar": "Seminar Kampus",
    "festival": "Festival Mahasiswa",
    "sosial": "Bakti Sosial Mahasiswa",
    "kekurangan": "Kekurangan Petugas",
    "pembatalan": "Pembatalan Mendadak",
    "langka": "Keterampilan Langka",
    "bentrok": "Bentrok Antarshift",
    "greedy": "Jebakan Greedy",
}
_NAMES = ("Nara", "Bima", "Sari", "Dian", "Alya", "Rafi", "Putri", "Bayu", "Dimas", "Laras")
_ROSTERS = {
    "seminar": ("Registrasi", "Dokumentasi", "Audiovisual", "Logistik"),
    "festival": ("Tiket", "Panggung", "Dokumentasi", "Logistik"),
    "sosial": ("Distribusi", "Pendataan", "Transportasi", "Logistik"),
}


def demo_state(scenario="seminar", size=8, seed=42):
    """Satu hari acara, satu posisi per kursi; nama dan penugasan sepenuhnya sintetis."""
    from .web.store import empty_state
    if scenario not in SCENARIOS or not 2 <= size <= 500:
        raise ValueError("Pilih skenario terdaftar dan 2–500 relawan.")
    rng = Random(seed)
    state = empty_state(SCENARIOS[scenario])
    roles = _ROSTERS.get(scenario, _ROSTERS["seminar"])
    locations = ("Lobi", "Aula", "Ruang Multimedia", "Sekretariat")
    state.update(date="2026-12-08", location="Kampus Depok", status="Ready",
                 description="Data sintetis untuk latihan koordinasi relawan.",
                 opens=480, closes=1200, divisions=list(roles), categories=["Operasional"])
    people, seats = state["volunteers"], state["positions"]
    for i in range(size):
        role = roles[i % 4]
        skills = {rng.choice(roles): 1, role: 2}
        if scenario in ("langka", "greedy"):
            skills = {role: 2}
        vid = f"V{i+1:03}"
        name = _NAMES[i % len(_NAMES)]
        vol = dict(id=vid, name=name if i < 10 else f"{name} {i//10 + 1}",
                   division=role, skills=skills, preferences=[role],
                   availability=[[480, 1080]], max_tasks=2, max_minutes=240,
                   rest=0, status="active", reserve=i % 7 == 6, notes="")
        if i % 8 < 7:
            vol["avatar"] = f"preset:avatar-{(i % 8) + 1:02d}"
        people[vid] = vol
    count = size + (size // 2 if scenario == "kekurangan" else 2)
    for i in range(count):
        role = roles[i % 4]
        start = 480 + ((i // 4) % 4) * (45 if scenario == "bentrok" else 120)
        if scenario == "kekurangan":
            start = 480
        pid = f"P{i+1:03}"
        seats[pid] = dict(id=pid, name=role, division=role, location=locations[i % 4],
                          start=start, end=start + 90, skills={role: 1}, notes="",
                          category="Operasional", priority=("High", "Normal", "Critical", "Normal")[i % 4])
    if scenario == "langka":
        people["V001"]["skills"]["Interpretasi"] = 3
        for p in list(seats.values())[:3]:
            p.update(name="Interpreter", skills={"Interpretasi": 3}, start=480, end=570)
    if scenario == "greedy":
        for person in people.values():
            person["skills"] = {"Logistik": 1}
        people["V001"]["skills"] = {"Registrasi": 1, "Dokumentasi": 1}
        people["V002"]["skills"] = {"Registrasi": 1}
        for i, p in enumerate(seats.values()):
            role = ("Registrasi", "Dokumentasi")[i] if i < 2 else "Logistik"
            p.update(name=role, skills={role: 1}, start=480 if i < 2 else 600,
                     end=540 if i < 2 else 660, priority="Normal")
    if scenario == "pembatalan":
        people["V001"]["status"] = "cancelled"
    # Jadwal awal sintetis menempatkan paling banyak satu pos per relawan.
    for seat, person in zip(seats.values(), people.values()):
        if (person["status"] == "active" and
                all(person["skills"].get(k, 0) >= level for k, level in seat["skills"].items())):
            state["assignments"][seat["id"]] = person["id"]
    return state
