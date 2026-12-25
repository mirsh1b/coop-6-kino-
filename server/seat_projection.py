"""The private, seat-scoped view of an authoritative Game.
Called by Game while holding its existing lock. Each cache entry and media grant
is owned by that live session; no process-wide data or additional saved state.
"""
import secrets

from .rules import ROLES, personal_statistics


def reasons(game, now):
    if game.s["phase"] in ("lobby", "finished"):
        return []
    reasons = []
    if game.s["manual"]:
        reasons.append("manual")
    if any(not game._online(r, now) for r in ROLES):
        reasons.append("connection")
    if game.awaiting:
        reasons.append("loading")
    if game.s["display"]["recovery"]:
        reasons.append("recovery")
    for reason in ("background", "drift", "media"):
        if any(reason in holds for holds in game.holds.values()):
            reasons.append(reason)
    return reasons


def scene_scope(game, role):
    s=game.s
    return s["campaignId"],s["sceneRev"],role,s["world"]["actors"][role]


def snapshot(game, role, now, seen_tag=None):
    s = game.s
    other = "vera" if role == "denis" else "denis"
    def info(r):
        entry = s["seats"][r] or {}
        return {"role": r, "character": s["world"]["actors"][r], "nick": entry.get("nick", ""),
                "ready": entry.get("ready", False), "submitted": r in s["answers"],
                "online": game._online(r, now)}
    me, partner = info(role), info(other)
    me.update(manualPause=role in s["manual"], holds=sorted(game.holds[role]),
              needsLoad=role in game.awaiting, newConfirmed=role in s["newVotes"])
    rec = s["display"]["recovery"].get(role)
    me["recovery"] = dict(rec, ready=game._can_recover(now)) if rec else None
    partner["newConfirmed"] = other in s["newVotes"]
    scene, decision, tag = None, None, None
    sid = s["scene"]
    if sid:
        cache = game._scene_scope(role)
        game.media.begin(role, (s["campaignId"], s["sceneRev"], me["character"]))
        if cache not in game.projections:
            projected = game.c.project(sid, role, s["world"], s["answers"],
                                       lambda path: game.media.issue(role, path),
                                       lambda path: game.media.cache_key(role, path))
            # Process-local, seat-local tag: a restart or change of actor can
            # invalidate media grants even when a numeric scene revision matches.
            game.projections[cache] = (secrets.token_urlsafe(16), projected)
        tag, scene = game.projections[cache]
        if s["phase"] == "choice":
            grant = lambda path: game.media.issue(role, path)
            gate = s["relayGate"]
            if not me["submitted"]:
                decision = game.c.options(sid, role, s["world"], s["answers"], grant)
                if decision and gate and not gate["done"] and gate["owner"] != role:
                    decision["waitPeerAudio"] = True
            elif not gate or not gate["done"]:
                cue = game.c.committed_relay(sid, role, s["world"], s["answers"], grant, own=True)
                if cue is not None:
                    me["relay"] = cue
                    if gate and gate["owner"] == role:
                        me["relayNeedsAck"] = True
    # Associate elapsed time and epoch with the same instant, and report how
    # much of the round trip is known host-side work, not symmetric transit.
    lag = max(0, game.clock() - now)
    sampled_wall = game.wall() - lag
    reasons = game._reasons(now)
    out = {"protocol": 1, "rev": s["rev"], "sceneRev": s["sceneRev"], "phase": s["phase"],
           "paused": bool(reasons), "pauseReasons": reasons, "elapsedMs": s["elapsedMs"],
           "serverTimeMs": sampled_wall, "self": me, "partner": partner, "scene": scene, "decision": decision}
    if lag:
        out["sampleLagMs"] = lag
    if game.startup.plan is not None and sid:
        out["startPlan"]=dict(game.startup.plan)
        if game.startup.deadline is not None:
            # Pair two host monotonic samples even if its wall clock steps.
            out["startPlan"]["untilGoMs"] = game.startup.deadline - now
    if tag is not None:
        out["sceneTag"] = tag
        if seen_tag == tag:
            out["scene"] = None
            out["sceneUnchanged"] = True
    out["endBarrier"] = bool(sid and s["phase"] == "playing" and
                             s["elapsedMs"] == game.c.scenes[sid]["durationMs"] and
                             not game._end_confirmed(s["elapsedMs"]))
    if s.get("takeBed") and sid:
        anchor = s["takeBed"]
        out["takeBed"] = {"id":anchor["id"],"activeMs":max(0,game._active_film_clock()-anchor["start"])}
    if s["phase"] == "finished":
        out["statistics"] = personal_statistics(s["world"], role)
    return out
