"""Private authored E09 alternatives. No alternative path or flag is emitted to a client."""
import re

# Shared data contract for the shipping host and the development-only packer.
CUT_IDS = {f"E09.S04.P{n:02}" for n in range(5,15)} | {f"E09.S05.P{n:02}" for n in range(5,11)}

def paths(shot_id, cut):
    if shot_id not in CUT_IDS or not isinstance(cut, dict) or set(cut) != {"clip", "dressing"}:
        raise ValueError("unsupported E09 station cut")
    dressing = cut["dressing"]
    clip = cut["clip"]
    if (not isinstance(dressing, dict) or set(dressing) != {"model"} or
        not isinstance(dressing["model"], str) or not re.fullmatch(r"assets/visual/[A-Za-z0-9_-]{1,96}\.glb", dressing["model"]) or
        not isinstance(clip, str) or not re.fullmatch(r"assets/visual/clips/[A-Za-z0-9_-]{1,96}\.json", clip)):
        raise ValueError("invalid local E09 station cut")
    return clip, dressing["model"]

def requires_own_station(condition):
    # Only an unconditional requirement along an AND chain can authorize a
    # reversed station's legacy document surface. An OR or negated requirement
    # does not qualify; normal general role and history checks still follow.
    if condition == {"eq": ["flag.inside", "vera"]}:
        return True
    if not isinstance(condition, dict) or set(condition) != {"all"} or not isinstance(condition["all"], list):
        return False
    return any(requires_own_station(term) for term in condition["all"])
