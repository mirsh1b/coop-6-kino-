"""Advance the authoritative shared clock and validate each seat's actual presentation.
The owning Game supplies the lock, saved state, current seats and transaction hooks.
These functions do not create a second clock or a second set of frame receipts.
"""
import copy

from .rules import ROLES, StoryError
from .store import SaveError


def start_available(game, now):
    return (not game.awaiting and not game.s["manual"] and not any(game.holds.values()) and
            all(game._online(r,now) for r in ROLES))


def prepare_cold(game, now):
    c=game.startup
    if not c.eligible or c.released or game.s["phase"]!="loading":
        return False
    dirty=False
    for seat in ROLES:
        if not game._online(seat,now) and (seat in c.ready or c.plan):
            c.invalidate(seat);game.awaiting.add(seat);dirty=True
    if not game._start_available(now):
        return c.invalidate() or dirty
    return c.propose(game.s["sceneRev"]) or dirty


def advance(game, now):
    prior, game.last = game.last, now
    s, phase = game.s, game.s["phase"]
    if phase not in ("loading", "playing", "choice"):
        return
    if phase=="loading" and game.startup.eligible and not game.startup.released:
        if game._prepare_cold(now):game._changed()
        c=game.startup
        if (c.plan and c.plan["stage"]=="go" and now>=c.deadline and game._start_available(now)):
            # Do not add any offer/arm/lead time to the cinematic clock.
            game.s["phase"]=phase="playing";c.released=True
            prior=max(prior,c.deadline);game._changed()
    # Even if the host sleeps for minutes, never advance beyond the first
    # missing heartbeat. Never let a local clock jump skip a decision boundary.
    cutoff = min([now] + [v + game.OFFLINE_MS for v in game.seen.values() if v is not None])
    can_run = not game.awaiting and not s["manual"] and not s["display"]["recovery"] and not any(game.holds.values()) and all(
        t is not None for t in game.seen.values())
    delta = max(0, cutoff - prior) if can_run else 0
    if phase == "choice":
        s["metrics"]["choiceMs"] += delta
        if delta:
            game.clock_or_receipt_dirty = True
    elif phase == "playing" and delta:
        length = game.c.scenes[s["scene"]]["durationMs"]
        used = min(delta, max(0, length - s["elapsedMs"]))
        s["elapsedMs"] += used
        s["metrics"]["cinemaMs"] += used
        if used:
            game.clock_or_receipt_dirty = True
    # Avoid leaving the cut while a peer is gone. For the v1 render-aware
    # clients both must additionally have drawn (not just downloaded) its tail.
    game._try_boundary(now)
    for r in ROLES:
        if not game._online(r, now) and game.s["phase"] in ("playing", "choice"):
            if r not in game.awaiting:
                game.awaiting.add(r)
                game._schedule_recovery(r)
                game._changed()
                game._save()
    # An authorized seat can present new frames while its partner and the
    # common movie clock remain frozen. Bound how far a process restart
    # can roll back that seat, without writing for unchanged heartbeats.
    # At the two-seat tail barrier wall time passes but movie time doesn't.
    # Rewriting both save copies there ties up the host lock for no gain.
    if game.s["phase"] in ("playing", "choice") and game.clock_or_receipt_dirty and now - game.flushed >= game.FLUSH_MS:
        game._save()


def schedule_recovery(game, seat, refresh=False, force=False):
    # The healthy peer keeps its frame and does NOT replay the missed sound.
    # The returning peer catches up from its own last actual presentation, at
    # normal speed, while the PHYSICAL world and all decisions remain frozen.
    s = game.s; dto = s["display"]
    if s["phase"] != "playing" or not dto["recoverEnabled"].get(seat):
        return False
    to = s["elapsedMs"]; start = min(to, max(0, dto["confirmed"].get(seat,0)))
    previous = dto["recovery"].get(seat)
    if previous is not None:
        if refresh:
            previous["fromMs"] = max(previous["fromMs"], start)
        return True
    if to <= start or (to - start < 100 and not force):
        return False
    dto["recovery"][seat] = {"sceneRev": s["sceneRev"], "fromMs": start, "toMs": to}
    return True


def can_recover(game, now):
    return (not game.awaiting and not game.s["manual"] and all(game._online(r,now) for r in ROLES)
            and all(not (holds & {"background","media"}) for holds in game.holds.values()))


def frame_aware(game):
    return all(game.s["display"]["enabled"].get(r, False) for r in ROLES)


def end_confirmed(game, length):
    return not game._frame_aware() or all(game.s["display"]["confirmed"].get(r, -1) >= max(0, length-50)
                                           for r in ROLES)


def try_boundary(game, now):
    s = game.s
    if s["phase"] != "playing":
        return
    length = game.c.scenes[s["scene"]]["durationMs"]
    if s["elapsedMs"] != length or game._reasons(now) or not game._end_confirmed(length):
        return
    backup, temp = copy.deepcopy(s), game._ephemeral()
    try:
        game._changed()
        checkpoint = None
        if game.c.scenes[s["scene"]].get("decision"):
            s["phase"] = "choice"
        else:
            checkpoint = game._finish_current()
        game._save(checkpoint)
    except (SaveError, StoryError):
        game._recover(backup, temp)
        raise


def frame(game, role, frame, now, supports_recovery=False):
    if not frame or game.s["phase"] != "playing":
        return
    rev, pos = frame
    if (type(rev) is not int or type(pos) is not int or pos < 0 or
            rev != game.s["sceneRev"] or pos > game.s["elapsedMs"] + 300):
        return
    # Ignore implausible future stamps; never expedite the authoritative
    # clock and never let a stamp from a preceding branch unlock this cut.
    display = game.s["display"]
    display["enabled"][role] = True
    if supports_recovery:
        display["recoverEnabled"][role] = True
    previous=display["confirmed"].get(role,0)
    display["confirmed"][role] = max(previous, min(pos, game.s["elapsedMs"]))
    rc=display["recovery"].get(role)
    if display["confirmed"][role] > previous and (rc is None or game._can_recover(now)):
        game.clock_or_receipt_dirty = True
    margin=min(50,(rc["toMs"]-rc["fromMs"])//4) if rc else 0
    if rc and game._can_recover(now) and pos >= rc["toMs"] - margin:
        del display["recovery"][role]
        game.holds[role].discard("drift")
        game._changed()
        game._save()
    if game.startup.released and game.startup.plan and all(display["confirmed"].get(r,0)>0 for r in ROLES):
        # Both have now actually presented motion; a reconnect later in the
        # same cut must use the ordinary per-seat recovery, not rerun this GO.
        game.startup.finished_id=game.startup.plan["id"]
        game.startup.eligible=False;game.startup.plan=None
    game._try_boundary(now)
