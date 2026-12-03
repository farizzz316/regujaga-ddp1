"""Penempatan yang benar-benar selesai dan tetap tercantum di papan acara."""


def completed_assignments(state):
    """Checkout lama hanya membekukan penempatan yang masih cocok di snapshot V2."""
    if "completed" in state:
        return dict(state["completed"])
    return {r["pid"]: r["vid"] for r in state.get("attendance", [])
            if r.get("check_out") and state["assignments"].get(r["pid"]) == r["vid"]}
