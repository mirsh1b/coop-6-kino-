"""Read-only, allowlisted host evidence for a disposable two-client QA run.

Call pair_result(data_dir) after the attempt. Reads only the two latest save
replicas, through the game's own checksum validator, and never opens a client
or writes a save. 'confirmed' is cumulative as of that committed generation;
it is NOT a screen capture, receipt for the last poll, or artistic acceptance.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from server.store import SaveStore

_SEATS = ("denis", "vera")
_PHASES = ("lobby", "loading", "playing", "choice", "finished")
_FIRST_OUTCOMES = ("E01.S02A", "E01.S02B", "E01.S02C", "E01.S02D")


def _number(value):
    if type(value) is not int or value < 0:
        raise ValueError("invalid numeric field")
    return value


def _snapshot(data, label):
    state = data["state"]
    phase = state["phase"]
    if state.get("schema") != 1 or phase not in _PHASES:
        raise ValueError("unsupported session")
    display = state["display"]
    recorded = display["confirmed"]
    windows = display.get("recovery", {})
    if not isinstance(recorded, dict) or not isinstance(windows, dict):
        raise ValueError("invalid display")
    world = state["world"]
    history, visited = world["history"], world["visited"]
    if not isinstance(history, dict) or not isinstance(visited, list):
        raise ValueError("invalid progress")
    first = history.get("E01.C01")
    outcome = None
    if isinstance(first, dict) and first.get("scene") == "E01.S01":
        nxt = first.get("next")
        ans = first.get("answers")
        if (nxt in _FIRST_OUTCOMES and nxt in visited and isinstance(ans, dict)
                and all(seat in ans for seat in _SEATS)):
            outcome = nxt
    return {
        "replica": label, "generation": _number(data["generation"]),
        "phase": phase, "sceneRev": _number(state["sceneRev"]),
        "elapsedMs": _number(state["elapsedMs"]),
        "confirmed": {r: _number(recorded[r]) for r in _SEATS if r in recorded},
        "recovery": {r: {k: _number(windows[r][k]) for k in ("sceneRev", "fromMs", "toMs")}
                     for r in _SEATS if r in windows},
        "firstDecisionResolved": outcome is not None, "outcomeCode": outcome,
    }


def pair_result(save_dir: Path) -> dict:
    checked, snapshots, status = [], [], {}
    for label, name in (("primary", "session.json"), ("mirror", "session.mirror.json")):
        try:
            data = SaveStore._valid(Path(save_dir) / name)
            snap = _snapshot(data, label)
        except FileNotFoundError:
            status[label] = "absent"
        except (OSError, ValueError, UnicodeError, KeyError, TypeError, RecursionError):
            status[label] = "invalid"
        else:
            checked.append(data)
            snapshots.append(snap)
            status[label] = "valid"
    return {"validCopies": len(snapshots), "sameSnapshot": len(checked) == 2 and checked[0] == checked[1],
            "replicas": status, "snapshots": snapshots}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("save_dir", type=Path, help="host save folder of this QA run only")
    print(json.dumps(pair_result(parser.parse_args().save_dir), separators=(",", ":"), allow_nan=False))
