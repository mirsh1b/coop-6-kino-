"""Small closed, non-executable story language. All facts and events are host-only."""
from __future__ import annotations

import re

ROLES = ("denis", "vera")
TEAM = ("denis", "vera", "timur", "asya", "lida", "anton", "nina", "major", "marina", "gleb")
LIFE = ("healthy", "wounded", "dead")
_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}\Z")


class StoryError(ValueError):
    """Malformed/unavailable authored scene; never use an unintended fallback ending."""


def key(value):
    if not isinstance(value, str) or not _ID.fullmatch(value):
        raise StoryError("invalid story key")
    return value


def scalar(value):
    if type(value) not in (str, bool, int, float, type(None)) or (isinstance(value, str) and len(value) > 1024):
        raise StoryError("invalid story scalar")
    return value


def initial_world():
    return {"flags": {}, "actors": {r: r for r in ROLES},
            "status": {c: "healthy" for c in TEAM}, "knowledge": {c: {} for c in TEAM},
            "events": {}, "history": {}, "visited": []}


def value_at(path, world, answers):
    if not isinstance(path, str) or "." not in path:
        raise StoryError("missing path namespace")
    ns, ident = path.split(".", 1)
    key(ident)
    if ns == "answer" and ident in ROLES:
        return answers.get(ident)
    if ns == "flag":
        return world["flags"].get(ident)
    if ns == "actor" and ident in ROLES:
        return world["actors"][ident]
    if ns == "state" and ident in TEAM:
        return world["status"].get(ident)
    if ns == "known" and "." in ident:
        char, name = ident.split(".", 1)
        if char in TEAM:
            return world["knowledge"].get(char, {}).get(name)
    raise StoryError("unknown story namespace")


def resolved(value, world, answers):
    if isinstance(value, dict) and set(value) == {"ref"}:
        return value_at(value["ref"], world, answers)
    return scalar(value)


def matches(condition, world, answers, depth=0):
    if condition is None or condition == {}:
        return True
    if depth > 16 or not isinstance(condition, dict) or len(condition) != 1:
        raise StoryError("invalid condition")
    op, arg = next(iter(condition.items()))
    if op in ("all", "any"):
        if not isinstance(arg, list) or len(arg) > 128:
            raise StoryError("invalid compound condition")
        checks = [matches(c, world, answers, depth + 1) for c in arg]
        return all(checks) if op == "all" else any(checks)
    if op == "not":
        return not matches(arg, world, answers, depth + 1)
    if op == "eq" and isinstance(arg, list) and len(arg) == 2:
        left, right = value_at(arg[0], world, answers), resolved(arg[1], world, answers)
        return type(left) is type(right) and left == right
    raise StoryError("unknown condition")


def apply_effects(world, effects, answers, chapter, lead_loss_allowed):
    if not effects:
        return
    if not isinstance(effects, dict) or set(effects) - {"set", "events", "status", "assign", "know"}:
        raise StoryError("unknown effects")
    for name, val in effects.get("set", {}).items():
        world["flags"][key(name)] = resolved(val, world, answers)
    for char, knowledge in effects.get("know", {}).items():
        if char not in TEAM or not isinstance(knowledge, dict):
            raise StoryError("unknown knowledge owner")
        for name, val in knowledge.items():
            world["knowledge"].setdefault(char, {})[key(name)] = resolved(val, world, answers)
    for event in effects.get("events", []):
        if not isinstance(event, dict):
            raise StoryError("invalid event")
        eid = key(event.get("id"))
        row = {k: key(event[k]) for k in ("kind", "subject", "seat", "actor", "source") if k in event}
        if "kind" not in row:
            raise StoryError("missing event kind")
        if "seat" in row and row["seat"] not in (*ROLES, "both", "none"):
            raise StoryError("invalid event attribution")
        previous = world["events"].get(eid)
        if previous is not None:
            canonical = {k:v for k,v in previous.items() if k != "acting"}
            if canonical != row:
                raise StoryError("conflicting irreversible event")
            continue
        parties = ROLES if row.get("seat") == "both" else (row.get("seat"),)
        row["acting"] = {seat: world["actors"][seat] for seat in parties if seat in ROLES}
        world["events"][eid] = row
    for char, state in effects.get("status", {}).items():
        if char not in TEAM or state not in LIFE:
            raise StoryError("invalid character status")
        if world["status"].get(char) == "dead" and state != "dead":
            raise StoryError("irreversible character state")
        if char == "lida" and state != "healthy":
            raise StoryError("headquarters contact must stay available")
        if char in ROLES and state == "dead" and (chapter < 9 or not lead_loss_allowed):
            raise StoryError("protagonist not eligible at this point")
        world["status"][char] = state
    if all(world["status"][r] == "dead" for r in ROLES):
        raise StoryError("both leads cannot be lost")
    assigns = effects.get("assign", {})
    if not isinstance(assigns, dict) or set(assigns) - set(ROLES):
        raise StoryError("invalid seat reassignment")
    for role in ROLES:
        current = world["actors"][role]
        target = assigns.get(role, "available" if world["status"].get(current) == "dead" else current)
        if target == current:
            if world["status"].get(current) == "dead":
                raise StoryError("dead controller")
            continue
        if world["status"][current] != "dead" or chapter < 9:
            raise StoryError("cannot replace an active protagonist")
        other = world["actors"]["denis" if role == "vera" else "vera"]
        pool = [c for c in ("timur", "asya", "lida") if world["status"].get(c) == "healthy" and c != other]
        if target == "available":
            target = pool[0] if pool else None
        if target not in pool:
            raise StoryError("no valid replacement")
        world["actors"][role] = target


PUBLIC_CREDIT_KINDS = frozenset(("rescue", "loss", "breach", "cover", "lie", "humane", "command"))


def personal_statistics(world, seat):
    """Project approved totals only; never leak private flags through a count's name.

    Rescues/losses count different people, not different recordings or scenes.
    Lie/cover/breach totals attributable only to the other seat stay private.
    Public merits return the winner or a tie, not another player's event ledger.
    """
    if seat not in ROLES:
        raise ValueError("seat")
    groups = {g:{} for g in ("self", "both", "total", "afterTransfer")}
    merits = {category:{r:set() for r in ROLES} for category in ("humane", "command")}
    def add(group, kind, mark):
        groups[group].setdefault(kind, set()).add(mark)
    for eid, ev in world.get("events", {}).items():
        kind = ev.get("kind")
        if kind not in PUBLIC_CREDIT_KINDS:
            continue
        mark = ev.get("subject", eid) if kind in ("rescue", "loss") else eid
        owner = ev.get("seat")
        # K4 is one shared scene consequence, not necessarily two humane acts.
        # Keep the immutable event/save intact; attribute only an unambiguous
        # recorded vote. Unknown/partial older ballots retain their old result.
        if eid == "E04.K4" and kind == "humane" and owner == "both" and ev.get("subject") == "timur":
            record = world.get("history", {}).get("E04.C02", {})
            if record.get("scene") == "E04.S02":
                ballot = record.get("answers")
                if ballot == {"denis":"D1", "vera":"V2"}:
                    owner = "denis"
                elif ballot == {"denis":"D2", "vera":"V1"}:
                    owner = "vera"
        if kind in ("rescue", "loss"):
            add("total", kind, mark)
        if owner == seat:
            add("self", kind, mark)
        if owner == "both":
            add("both", kind, mark)
        if owner in (seat,"both") and ev.get("acting",{}).get(seat,seat) != seat:
            add("afterTransfer", kind, mark)
        if kind in merits:
            for r in ROLES:
                if owner in (r,"both"):
                    merits[kind][r].add(mark)
    out = {group:{kind:len(vals) for kind,vals in counts.items()} for group,counts in groups.items()}
    out["commendations"] = {}
    for kind, scores in merits.items():
        d, v = len(scores["denis"]), len(scores["vera"])
        out["commendations"][kind] = "none" if not (d or v) else "both" if d == v else "denis" if d > v else "vera"
    out["afterTransferDecisions"] = sum(1 for entry in world.get("history",{}).values()
          if entry.get("actors",{}).get(seat,seat) != seat and seat in entry.get("answers",{}))
    return out


def credit_style(world, seat, stats=None):
    """Select one director-authored nickname key from witnessed service acts only."""
    summary = stats if stats is not None else personal_statistics(world, seat)
    own, both = summary["self"], summary["both"]
    scores = {
        "humane": own.get("humane", 0) + own.get("rescue", 0) + both.get("humane", 0),
        "command": own.get("command", 0) + both.get("command", 0),
        "cover": own.get("cover", 0) + both.get("cover", 0),
        "independent": own.get("breach", 0),
        "careful": sum(1 for e in world.get("events", {}).values()
                       if e.get("kind") in ("inspection", "matched") and e.get("seat") in (seat,"both")),
    }
    top = max(scores.values(), default=0)
    leaders = [k for k,v in scores.items() if v == top]
    return leaders[0] if top and len(leaders) == 1 else "balanced"
