"""Jelaskan perubahan antarjadwal melalui graf berarah relawan–kursi."""
from collections import defaultdict, deque

from .engine import validate


def describe_handover(state, before, after):
    """Validasi hasil akhir, lalu bentuk sisi relawan lama → kursi → relawan baru.

    ID kursi dan relawan berada di ruang nama terpisah. Kursi kosong menjadi
    ujung graf sendiri sehingga dua pergantian independen tetap terpisah.
    """
    errors = validate(state, after)
    if errors:
        raise ValueError("Jadwal pengganti melanggar kendala. " + " ".join(errors[:4]))

    outgoing = defaultdict(set)
    incoming = defaultdict(set)
    by_person = defaultdict(lambda: {"released": [], "received": []})

    def link(start, end):
        outgoing[start].add(end)
        incoming[end].add(start)

    for pid in sorted(before.keys() | after.keys()):
        old, new = before.get(pid), after.get(pid)
        if old == new:
            continue
        seat = ("seat", pid)
        if old is not None:
            link(("volunteer", old), seat)
            by_person[old]["released"].append(pid)
        if new is not None:
            link(seat, ("volunteer", new))
            by_person[new]["received"].append(pid)

    components = []
    visited = set()
    for node in sorted(outgoing.keys() | incoming.keys()):
        if node in visited:
            continue
        # Komponen lemah: dua perubahan terhubung melalui orang/kursi yang sama.
        component = set()
        stack = [node]
        while stack:
            current = stack.pop()
            if current not in component:
                component.add(current)
                stack.extend((outgoing[current] | incoming[current]) - component)
        visited.update(component)
        components.append(_describe_component(component, outgoing, incoming))

    return {"components": components, "people": dict(sorted(by_person.items()))}


def _describe_component(nodes, outgoing, incoming):
    branching = any(len(outgoing[n]) > 1 or len(incoming[n]) > 1 for n in nodes)
    ordered = sorted(nodes)
    indegree = {n: len(incoming[n]) for n in ordered}
    sources = [n for n in ordered if not indegree[n]]
    sinks = [n for n in ordered if not outgoing[n]]
    # Kahn mendeteksi siklus juga bila ada percabangan yang menempel pada siklus.
    queue = deque(sources)
    removed = 0
    while queue:
        current = queue.popleft()
        removed += 1
        for other in outgoing[current]:
            indegree[other] -= 1
            if indegree[other] == 0:
                queue.append(other)
    cyclic = removed != len(nodes)
    kind = "branch" if branching else ("cycle" if cyclic else "chain")
    path = []
    if not branching:
        current = sources[0] if sources else ordered[0]
        # Komponen tanpa cabang adalah lintasan atau satu siklus sederhana.
        for _ in range(len(nodes)):
            path.append(current)
            if outgoing[current]:
                current = next(iter(outgoing[current]))
        if cyclic:
            path.append(path[0])

    edges = [(n, other) for n in ordered for other in sorted(outgoing[n])]
    return {"kind": kind, "cyclic": cyclic, "sources": sources, "sinks": sinks,
            "path": path, "edges": edges}


def compare_proposals(plans):
    """Bandingkan dua mode aktual pada lima indikator yang ditunjukkan ke pengguna."""
    metrics = (
        ("critical", "kursi kritis terisi", 1),
        ("high", "kursi prioritas tinggi terisi", 1),
        ("covered", "seluruh kursi terisi", 1),
        ("changes", "perubahan penugasan", -1),
        ("peak", "beban puncak (menit)", -1),
    )
    better = {"minimal": [], "global": []}
    for key, label, direction in metrics:
        if key == "changes":
            first, second = len(plans["minimal"]["changed"]), len(plans["global"]["changed"])
        else:
            first, second = plans["minimal"][key], plans["global"][key]
        delta = (first - second) * direction
        if delta:
            better["minimal" if delta > 0 else "global"].append(label)
    winners = [name for name, advantages in better.items() if advantages]
    if len(winners) == 2:
        relationship = "tradeoff"
    elif winners:
        relationship = "dominates"
    else:
        relationship = "equal"
    return {"relationship": relationship, "advantages": better,
            "dominant": winners[0] if relationship == "dominates" else None,
            "same_assignment": plans["minimal"]["assignment"] == plans["global"]["assignment"]}
