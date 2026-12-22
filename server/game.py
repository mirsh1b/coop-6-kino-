"""Authoritative two-seat session. CLI, HTTP and regression tests share this state machine."""
from __future__ import annotations

import copy
import hashlib
import hmac
import secrets
import threading
import time
import unicodedata

from .media import MediaAccess
from .rendezvous import ColdStart
from .rules import ROLES, StoryError, initial_world, personal_statistics
from .store import SaveError


class Reject(Exception):
    def __init__(self, status, code, message):
        super().__init__(message)
        self.status, self.code, self.message = status, code, message


def stamp():
    return time.monotonic_ns() // 1_000_000


def epoch():
    return time.time_ns() // 1_000_000


def _hash(token):
    return hashlib.sha256(token.encode("ascii")).hexdigest()


def _clean_name(nick):
    if not isinstance(nick, str):
        raise Reject(400, "bad_nick", "Введите позывной от 1 до 28 знаков.")
    nick = unicodedata.normalize("NFC", nick).strip()
    if not 1 <= len(nick) <= 28 or any(unicodedata.category(x).startswith("C") for x in nick):
        raise Reject(400, "bad_nick", "Введите позывной от 1 до 28 печатных знаков.")
    return nick


def _fresh(rev=1, *, extended_cut=False):
    world = initial_world()
    # This edition belongs to a new campaign, never a migration of a loaded
    # one. Absence of the marker retains the pre-existing/extended route.
    if not extended_cut:
        world["flags"]["edition.standard50"] = True
    return {"schema": 1, "campaignId": secrets.token_hex(12), "phase": "lobby",
            "rev": rev, "sceneRev": rev, "scene": None, "elapsedMs": 0, "answers": {},
            "seats": {r: None for r in ROLES}, "manual": [], "newVotes": [], "relayGate": None,
            "display": {"enabled": {}, "confirmed": {}, "recoverEnabled": {}, "recovery": {}},
            "world": world, "metrics": {"cinemaMs": 0, "choiceMs": 0, "startedAt": None, "finishedAt": None}}


class Game:
    VERSION = 1
    OFFLINE_MS = 2400
    FLUSH_MS = 4000

    def __init__(self, campaign, store, assets_dir, clock=stamp, wall=epoch, *, extended_cut=False):
        self.lock = threading.RLock()
        self.c, self.store, self.media = campaign, store, MediaAccess(assets_dir)
        self.clock, self.wall = clock, wall
        restored = store.load()
        self.new_extended_cut = extended_cut
        self.s = restored if restored is not None else _fresh(extended_cut=self.new_extended_cut)
        if (self.s.get("schema") != 1 or self.s.get("phase") not in
                ("lobby", "loading", "playing", "choice", "finished")):
            raise SaveError("Версия сохранения не поддерживается.")
        if self.s["scene"] is not None and self.s["scene"] not in campaign.scenes:
            raise SaveError("Сохранение создано для отсутствующей сцены. Исходные данные не изменены.")
        display = self.s.setdefault("display", {"enabled": {}, "confirmed": {}})
        display.setdefault("recoverEnabled", {})
        display.setdefault("recovery", {})
        self.s.setdefault("relayGate", None)
        if restored is not None and self.s["scene"] and self.s["phase"] in ("loading", "playing", "choice"):
            # Earlier editions may have an extended tail at the same stable scene ID.
            # Only trim positions that no longer exist. Never rescale previous votes,
            # experienced film time or committed world history. No write on opening.
            end = campaign.scenes[self.s["scene"]]["durationMs"]
            if self.s["elapsedMs"] > end:
                self.s["elapsedMs"] = end
                for role, pos in display["confirmed"].items():
                    display["confirmed"][role] = min(pos, end)
                for role, window in list(display["recovery"].items()):
                    window["toMs"] = min(window["toMs"], end)
                    if window["fromMs"] >= window["toMs"]:
                        del display["recovery"][role]
        at_zero=(restored is not None and self.s["phase"] in ("loading","playing") and self.s["elapsedMs"]==0)
        self.startup=ColdStart(at_zero)
        if at_zero:
            self.s["phase"]="loading"
        self._sync_take_bed(self.s["scene"])
        self.relay_capable = set()  # current browser capability; only active gates must persist
        self.seen = {r: None for r in ROLES}
        self.holds = {r: set() for r in ROLES}
        self.awaiting = set(ROLES) if self.s["phase"] in ("loading", "playing", "choice") else set()
        self.last = self.flushed = self.clock()
        self.recovery_receipt_dirty = False
        self.projections = {}
        self.warnings = []

    def _online(self, seat, now):
        last = self.seen[seat]
        return last is not None and now - last < self.OFFLINE_MS

    def _save(self, chapter=None):
        self.warnings = self.store.write(self.s, chapter)
        self.recovery_receipt_dirty = False
        self.flushed = self.clock()

    def _changed(self):
        self.s["rev"] += 1

    def _active_film_clock(self):
        m=self.s["metrics"]
        return m["cinemaMs"] + m["choiceMs"]

    def _sync_take_bed(self, sid):
        take = self.c.scenes[sid].get("take") if sid else None
        existing = self.s.get("takeBed")
        if not take:
            self.s["takeBed"] = None
        elif not existing or existing.get("id") != take["id"]:
            # No wall time in this anchor. Long discussions count; external
            # sleeps, loads, manual pauses and shared connection holds do not.
            start = self._active_film_clock() - take["offsetMs"] - self.s["elapsedMs"]
            self.s["takeBed"] = {"id":take["id"], "start":start}

    def _enter(self, sid):
        # Only a genuinely new film (or a restored, not-yet-advanced cut, at
        # construction) gets this rendezvous. Ordinary cuts and B13 keep speed.
        self.startup=ColdStart(sid is not None and self.s["phase"]=="lobby" and self.s["scene"] is None)
        self.s["sceneRev"] += 1
        self.s.update(scene=sid, elapsedMs=0, answers={}, relayGate=None)
        self._sync_take_bed(sid)
        self.s["display"]["confirmed"] = {}
        self.s["display"]["recovery"] = {}
        self.projections.clear()
        for seat in ROLES:
            self.holds[seat].clear()
            self.media.begin(seat, (self.s["campaignId"], self.s["sceneRev"], self.s["world"]["actors"][seat]))
        if sid is None:
            self.s["phase"] = "finished"
            self.s["metrics"]["finishedAt"] = self.wall()
            self.awaiting.clear()
            return
        self.s["phase"] = "loading"
        self.s["world"]["visited"].append(sid)
        self.awaiting = set(ROLES)
        if self.s["metrics"]["startedAt"] is None:
            self.s["metrics"]["startedAt"] = self.wall()

    def _checkpoint(self, old, new):
        if not new:
            return None
        new_ch = self.c.scenes[new]["chapter"]
        old_ch = self.c.scenes[old]["chapter"] if old else None
        return new_ch if old_ch != new_ch and self.c.chapter_number(new) else None

    def _finish_current(self):
        sid = self.s["scene"]
        w, ans = self.s["world"], self.s["answers"]
        dec = self.c.scenes[sid].get("decision")
        actors_at_choice = dict(w["actors"])
        nxt = self.c.transition(sid, w, ans)
        if dec:
            ident = dec["key"]
            if ident in w["history"]:
                raise StoryError("decision already recorded")
            w["history"][ident] = {"scene": sid, "sceneRev": self.s["sceneRev"], "answers": dict(ans),
                                    "next": nxt, "atMs": self.s["metrics"]["cinemaMs"], "actors": actors_at_choice}
            gate = self.s["relayGate"]
            if gate and gate["done"]:
                w["history"][ident]["spokenRelay"] = gate["owner"]
        self._enter(nxt)
        return self._checkpoint(sid, nxt)

    def _ephemeral(self):
        return (set(self.awaiting), {s: set(v) for s,v in self.holds.items()}, dict(self.seen), copy.deepcopy(self.startup))

    def _recover(self, backup, remembered):
        self.s = backup
        self.awaiting, self.holds, self.seen, self.startup = remembered
        self.projections.clear()
        # A real rollback might have traversed a new scope or minted temporary
        # media tickets. Reauthorize from the restored state, never reuse those.
        self.media.by_seat.clear()
        # A committed native action may legitimately be the next request, before
        # either client polls again. Leave an *empty* restored-scope registry,
        # so freshly authorized reply audio can be issued without reviving tickets.
        if backup["scene"] is not None:
            for role in ROLES:
                self.media.begin(role, (backup["campaignId"], backup["sceneRev"], backup["world"]["actors"][role]))


    def _start_available(self, now):
        return (not self.awaiting and not self.s["manual"] and not any(self.holds.values()) and
                all(self._online(r,now) for r in ROLES))

    def _prepare_cold(self, now):
        c=self.startup
        if not c.eligible or c.released or self.s["phase"]!="loading":
            return False
        dirty=False
        for seat in ROLES:
            if not self._online(seat,now) and (seat in c.ready or c.plan):
                c.invalidate(seat);self.awaiting.add(seat);dirty=True
        if not self._start_available(now):
            return c.invalidate() or dirty
        return c.propose(self.s["sceneRev"]) or dirty

    def _advance(self, now):
        prior, self.last = self.last, now
        s, phase = self.s, self.s["phase"]
        if phase not in ("loading", "playing", "choice"):
            return
        if phase=="loading" and self.startup.eligible and not self.startup.released:
            if self._prepare_cold(now):self._changed()
            c=self.startup
            if (c.plan and c.plan["stage"]=="go" and now>=c.deadline and self._start_available(now)):
                # Do not add any offer/arm/lead time to the cinematic clock.
                self.s["phase"]=phase="playing";c.released=True
                prior=max(prior,c.deadline);self._changed()
        # Even if the host sleeps for minutes, never advance beyond the first
        # missing heartbeat. Never let a local clock jump skip a decision boundary.
        cutoff = min([now] + [v + self.OFFLINE_MS for v in self.seen.values() if v is not None])
        can_run = not self.awaiting and not s["manual"] and not s["display"]["recovery"] and not any(self.holds.values()) and all(
            t is not None for t in self.seen.values())
        delta = max(0, cutoff - prior) if can_run else 0
        if phase == "choice":
            s["metrics"]["choiceMs"] += delta
        elif phase == "playing" and delta:
            length = self.c.scenes[s["scene"]]["durationMs"]
            used = min(delta, max(0, length - s["elapsedMs"]))
            s["elapsedMs"] += used
            s["metrics"]["cinemaMs"] += used
        # Avoid leaving the cut while a peer is gone. For the v1 render-aware
        # clients both must additionally have drawn (not just downloaded) its tail.
        self._try_boundary(now)
        for r in ROLES:
            if not self._online(r, now) and self.s["phase"] in ("playing", "choice"):
                if r not in self.awaiting:
                    self.awaiting.add(r)
                    self._schedule_recovery(r)
                    self._changed()
                    self._save()
        # An authorized seat can present new frames while its partner and the
        # common movie clock remain frozen. Bound how far a process restart
        # can roll back that seat, without writing for unchanged heartbeats.
        if self.s["phase"] in ("playing", "choice") and (delta or self.recovery_receipt_dirty) and now - self.flushed >= self.FLUSH_MS:
            self._save()

    def _schedule_recovery(self, seat, refresh=False, force=False):
        # The healthy peer keeps its frame and does NOT replay the missed sound.
        # The returning peer catches up from its own last actual presentation, at
        # normal speed, while the PHYSICAL world and all decisions remain frozen.
        s = self.s; dto = s["display"]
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

    def _can_recover(self, now):
        return (not self.awaiting and not self.s["manual"] and all(self._online(r,now) for r in ROLES)
                and all(not (holds & {"background","media"}) for holds in self.holds.values()))

    def _frame_aware(self):
        return all(self.s["display"]["enabled"].get(r, False) for r in ROLES)

    def _end_confirmed(self, length):
        return not self._frame_aware() or all(self.s["display"]["confirmed"].get(r, -1) >= max(0, length-50)
                                               for r in ROLES)

    def _try_boundary(self, now):
        s = self.s
        if s["phase"] != "playing":
            return
        length = self.c.scenes[s["scene"]]["durationMs"]
        if s["elapsedMs"] != length or self._reasons(now) or not self._end_confirmed(length):
            return
        backup, temp = copy.deepcopy(s), self._ephemeral()
        try:
            self._changed()
            checkpoint = None
            if self.c.scenes[s["scene"]].get("decision"):
                s["phase"] = "choice"
            else:
                checkpoint = self._finish_current()
            self._save(checkpoint)
        except (SaveError, StoryError):
            self._recover(backup, temp)
            raise

    def _frame(self, role, frame, now, supports_recovery=False):
        if not frame or self.s["phase"] != "playing":
            return
        rev, pos = frame
        if (type(rev) is not int or type(pos) is not int or pos < 0 or
                rev != self.s["sceneRev"] or pos > self.s["elapsedMs"] + 300):
            return
        # Ignore implausible future stamps; never expedite the authoritative
        # clock and never let a stamp from a preceding branch unlock this cut.
        display = self.s["display"]
        display["enabled"][role] = True
        if supports_recovery:
            display["recoverEnabled"][role] = True
        previous=display["confirmed"].get(role,0)
        display["confirmed"][role] = max(previous, min(pos, self.s["elapsedMs"]))
        rc=display["recovery"].get(role)
        if rc and display["confirmed"][role] > previous and self._can_recover(now):
            self.recovery_receipt_dirty = True
        margin=min(50,(rc["toMs"]-rc["fromMs"])//4) if rc else 0
        if rc and self._can_recover(now) and pos >= rc["toMs"] - margin:
            del display["recovery"][role]
            self.holds[role].discard("drift")
            self._changed()
            self._save()
        if self.startup.released and self.startup.plan and all(display["confirmed"].get(r,0)>0 for r in ROLES):
            # Both have now actually presented motion; a reconnect later in the
            # same cut must use the ordinary per-seat recovery, not rerun this GO.
            self.startup.finished_id=self.startup.plan["id"]
            self.startup.eligible=False;self.startup.plan=None
        self._try_boundary(now)

    def _seat_for(self, token):
        if not isinstance(token, str) or not token.isascii() or not 16 <= len(token) <= 128:
            return None
        digest = _hash(token)
        return next((r for r in ROLES if self.s["seats"][r] and
                     hmac.compare_digest(self.s["seats"][r]["digest"], digest)), None)

    def require(self, token):
        role = self._seat_for(token)
        if role is None:
            raise Reject(401, "need_join", "Выберите свободную роль в лобби.")
        return role

    def lobby(self, links):
        with self.lock:
            now = self.clock()
            self._advance(now)
            return {"protocol": 1, "phase": self.s["phase"], "seats": [
                {"role": r, "occupied": bool(self.s["seats"][r]), "online": self._online(r, now),
                 "nick": self.s["seats"][r]["nick"] if self.s["seats"][r] else "",
                 "ready": bool(self.s["seats"][r] and self.s["seats"][r]["ready"])} for r in ROLES],
                "links": links}

    def join(self, payload, old_token=None):
        with self.lock:
            if type(payload.get("protocol")) is not int or payload["protocol"] != self.VERSION:
                raise Reject(409, "protocol", "Обновите страницу: версия клиента отличается.")
            role, nick = payload.get("role"), _clean_name(payload.get("nick"))
            if role not in ROLES:
                raise Reject(400, "bad_role", "Выберите одну из двух ролей.")
            owner = self._seat_for(old_token)
            if owner == role:
                return old_token, self.state(old_token)
            if self.s["phase"] != "lobby" or owner or self.s["seats"][role]:
                raise Reject(409, "seat_taken", "Это место уже занято. Выберите свободное место.")
            token = secrets.token_urlsafe(32)
            backup, temp = copy.deepcopy(self.s), self._ephemeral()
            self.s["seats"][role] = {"nick": nick, "digest": _hash(token), "ready": False}
            self.seen[role] = self.clock()
            self._changed()
            try:
                self._save()
            except SaveError:
                self._recover(backup, temp)
                raise
            return token, self._snapshot(role, self.clock())

    def _touch(self, role, fresh=False):
        now = self.clock()
        self._advance(now)
        rejoined = self.seen[role] is None or not self._online(role, now)
        self.seen[role] = now
        if (fresh or rejoined) and self.s["phase"] in ("playing", "choice", "loading"):
            if self.startup.invalidate(role):self._changed()
            self._schedule_recovery(role, refresh=True)
            if role not in self.awaiting:
                self.awaiting.add(role)
                self._changed()
            if rejoined:
                self.holds[role].clear()
        return now

    def _reasons(self, now):
        if self.s["phase"] in ("lobby", "finished"):
            return []
        reasons = []
        if self.s["manual"]:
            reasons.append("manual")
        if any(not self._online(r, now) for r in ROLES):
            reasons.append("connection")
        if self.awaiting:
            reasons.append("loading")
        if self.s["display"]["recovery"]:
            reasons.append("recovery")
        for reason in ("background", "drift", "media"):
            if any(reason in holds for holds in self.holds.values()):
                reasons.append(reason)
        return reasons

    def _scene_scope(self, role):
        s=self.s
        return s["campaignId"],s["sceneRev"],role,s["world"]["actors"][role]

    def _snapshot(self, role, now, seen_tag=None):
        s = self.s
        other = "vera" if role == "denis" else "denis"
        def info(r):
            entry = s["seats"][r] or {}
            return {"role": r, "character": s["world"]["actors"][r], "nick": entry.get("nick", ""),
                    "ready": entry.get("ready", False), "submitted": r in s["answers"],
                    "online": self._online(r, now)}
        me, partner = info(role), info(other)
        me.update(manualPause=role in s["manual"], holds=sorted(self.holds[role]),
                  needsLoad=role in self.awaiting, newConfirmed=role in s["newVotes"])
        rec = s["display"]["recovery"].get(role)
        me["recovery"] = dict(rec, ready=self._can_recover(now)) if rec else None
        partner["newConfirmed"] = other in s["newVotes"]
        scene, decision, tag = None, None, None
        sid = s["scene"]
        if sid:
            cache = self._scene_scope(role)
            self.media.begin(role, (s["campaignId"], s["sceneRev"], me["character"]))
            if cache not in self.projections:
                projected = self.c.project(sid, role, s["world"], s["answers"],
                                           lambda path: self.media.issue(role, path),
                                           lambda path: self.media.cache_key(role, path))
                # Process-local, seat-local tag: a restart or change of actor can
                # invalidate media grants even when a numeric scene revision matches.
                self.projections[cache] = (secrets.token_urlsafe(16), projected)
            tag, scene = self.projections[cache]
            if s["phase"] == "choice":
                grant = lambda path: self.media.issue(role, path)
                gate = s["relayGate"]
                if not me["submitted"]:
                    decision = self.c.options(sid, role, s["world"], s["answers"], grant)
                    if decision and gate and not gate["done"] and gate["owner"] != role:
                        decision["waitPeerAudio"] = True
                elif not gate or not gate["done"]:
                    cue = self.c.committed_relay(sid, role, s["world"], s["answers"], grant, own=True)
                    if cue is not None:
                        me["relay"] = cue
                        if gate and gate["owner"] == role:
                            me["relayNeedsAck"] = True
        reasons = self._reasons(now)
        out = {"protocol": 1, "rev": s["rev"], "sceneRev": s["sceneRev"], "phase": s["phase"],
               "paused": bool(reasons), "pauseReasons": reasons, "elapsedMs": s["elapsedMs"],
               "serverTimeMs": self.wall(), "self": me, "partner": partner, "scene": scene, "decision": decision}
        if self.startup.plan is not None and sid:
            out["startPlan"]=dict(self.startup.plan)
        if tag is not None:
            out["sceneTag"] = tag
            if seen_tag == tag:
                out["scene"] = None
                out["sceneUnchanged"] = True
        out["endBarrier"] = bool(sid and s["phase"] == "playing" and
                                 s["elapsedMs"] == self.c.scenes[sid]["durationMs"] and
                                 not self._end_confirmed(s["elapsedMs"]))
        if s.get("takeBed") and sid:
            anchor = s["takeBed"]
            out["takeBed"] = {"id":anchor["id"],"activeMs":max(0,self._active_film_clock()-anchor["start"])}
        if s["phase"] == "finished":
            out["statistics"] = personal_statistics(s["world"], role)
        return out

    def state(self, token, fresh=False, frame=None, supports_recovery=False, supports_relay=False, seen_tag=None, ack_tag=None):
        with self.lock:
            role = self.require(token)
            if supports_relay:
                self.relay_capable.add(role)
            now = self._touch(role, fresh)
            if not fresh and frame is not None:
                # A continuing v2 player attaches the scope of the submitted
                # image. After a host restart a numerical sceneRev can be the
                # same, but the prior private projection is no longer current.
                current=self.projections.get(self._scene_scope(role))
                if ack_tag is None or (current is not None and ack_tag==current[0]):
                    self._frame(role, frame, now, supports_recovery)
            return self._snapshot(role, now, None if fresh else seen_tag)

    def action(self, token, body):
        with self.lock:
            role = self.require(token)
            now = self._touch(role)
            s = self.s
            typ, phase = body.get("type"), s["phase"]
            if typ not in ("ready", "pause", "loaded", "hold", "choice", "leave", "new_campaign", "relay_done", "arm"):
                raise Reject(400, "bad_action", "Неизвестная команда.")
            if typ in ("ready", "pause", "hold") and type(body.get("value")) is not bool:
                raise Reject(400, "bad_value", "Некорректное состояние команды.")
            if typ == "choice" and isinstance(body.get("key"), str):
                hist = s["world"]["history"].get(body["key"])
                if hist and hist["sceneRev"] == body.get("rev") and hist["answers"].get(role) == body.get("option"):
                    return self._snapshot(role, now)
            if typ == "relay_done" and type(body.get("rev")) is int and isinstance(body.get("key"), str):
                hist = s["world"]["history"].get(body["key"])
                if hist and hist["sceneRev"] == body["rev"] and hist.get("spokenRelay") == role:
                    return self._snapshot(role, now)  # acknowledgement response lost after transition
            if typ in ("choice", "loaded", "hold", "relay_done", "arm") and (type(body.get("rev")) is not int or body["rev"] != s["sceneRev"]):
                raise Reject(409, "stale_scene", "Сцена уже изменилась. Состояние будет обновлено.")
            # Reject timing races *before* a transaction or media/authority
            # mutation. A native vote may cross a peer's disconnect; an arm or
            # drift command may still carry an otherwise legitimate expired offer.
            # Do not recreate either projection or resurrect an old grant here.
            if typ == "arm":
                c = self.startup
                if c.released and c.finished_id is not None and body.get("id") == c.finished_id:
                    return self._snapshot(role, now)
                if (not c.plan or body.get("id") != c.plan["id"] or
                        c.plan["rev"] != s["sceneRev"]):
                    raise Reject(409, "stale_start", "План старта изменился. Обновите состояние.")
                if role in c.armed:
                    return self._snapshot(role, now)
                if phase != "loading" or not self._start_available(now) or not c.ready.get(role):
                    raise Reject(409, "not_armed", "Сначала дождитесь готовности обоих клиентов.")
            elif (typ == "hold" and "startId" in body and
                    body.get("reason") in ("background", "drift", "media") and
                    phase in ("playing", "loading", "choice")):
                c = self.startup
                if (body["reason"] != "drift" or not c.plan or
                        c.plan["id"] != body["startId"] or not c.released):
                    raise Reject(409, "stale_start", "План старта изменился. Обновите состояние.")
            elif (typ == "choice" and phase == "choice" and role not in s["answers"] and
                    body.get("key") == self.c.scenes[s["scene"]]["decision"]["key"] and self._reasons(now)):
                raise Reject(409, "paused", "Сначала дождитесь возобновления общей сцены.")
            checkpoint = None
            backup, temp = copy.deepcopy(s), self._ephemeral()
            try:
                if typ == "ready":
                    if phase != "lobby":
                        raise Reject(409, "started", "Сеанс уже начался.")
                    s["seats"][role]["ready"] = body["value"]
                    if all(s["seats"][r] and s["seats"][r]["ready"] for r in ROLES):
                        self._enter(self.c.start)
                        checkpoint = self._checkpoint(None, self.c.start)
                elif typ == "leave":
                    if phase != "lobby":
                        raise Reject(409, "started", "Нельзя освободить место во время фильма.")
                    s["seats"][role] = None
                    self.seen[role] = None
                    self.relay_capable.discard(role)
                elif typ == "loaded":
                    if phase not in ("playing", "loading", "choice"):
                        raise Reject(409, "not_loading", "Нет сцены для загрузки.")
                    self.awaiting.discard(role)
                    c=self.startup
                    if c.eligible and not c.released and phase=="loading":
                        # Only real frame-zero + unlocked/decoded audio is allowed
                        # to advertise this capability. V1 clients continue normally.
                        c.ready[role] = c.ready.get(role,False) or body.get("startReady") is True
                        if c.ready[role]:
                            s["display"]["enabled"][role]=True
                            s["display"]["recoverEnabled"][role]=True
                            s["display"]["confirmed"].setdefault(role,0)
                        if not self.awaiting and not all(c.ready.get(r,False) for r in ROLES):
                            c.eligible=False
                    if phase == "loading" and not self.awaiting and not c.eligible:
                        s["phase"] = "playing"
                elif typ == "arm":
                    self.startup.arm(role,now,self.wall())
                elif typ == "hold":
                    if body.get("reason") not in ("background", "drift", "media"):
                        raise Reject(400, "bad_reason", "Неизвестная причина паузы.")
                    if phase not in ("playing", "loading", "choice"):
                        raise Reject(409, "not_playing", "Фильм ещё не начался.")
                    if body["value"]:
                        self.holds[role].add(body["reason"])
                        if body["reason"] == "drift":
                            c=self.startup
                            late=bool(c.released and c.plan and body.get("startId")==c.plan["id"])
                            self._schedule_recovery(role,force=late)
                    else:
                        self.holds[role].discard(body["reason"])
                elif typ == "pause":
                    if phase not in ("playing", "choice", "loading"):
                        raise Reject(409, "not_playing", "Фильм сейчас не идёт.")
                    paused = set(s["manual"])
                    (paused.add if body["value"] else paused.discard)(role)
                    s["manual"] = sorted(paused)
                elif typ == "relay_done":
                    gate = s["relayGate"]
                    if (phase != "choice" or not gate or gate["owner"] != role or
                            gate["key"] != body.get("key")):
                        raise Reject(409, "no_relay", "Нет ожидаемого подтверждения реплики.")
                    if gate["done"]:
                        return self._snapshot(role, now)
                    gate["done"] = True
                elif typ == "choice":
                    if phase != "choice" or body.get("key") != self.c.scenes[s["scene"]]["decision"]["key"]:
                        raise Reject(409, "not_choosing", "Сейчас нет такого решения.")
                    if role in s["answers"]:
                        if s["answers"][role] != body.get("option"):
                            raise Reject(409, "locked", "Подтверждённое решение нельзя изменить.")
                        return self._snapshot(role, now)
                    gate = s["relayGate"]
                    if gate and not gate["done"] and gate["owner"] != role:
                        raise Reject(409, "peer_audio", "Дождитесь окончания реплики.")
                    opts = self.c.options(s["scene"], role, s["world"], s["answers"])
                    if not opts or body.get("option") not in [o["id"] for o in opts["options"]]:
                        raise Reject(400, "invalid_option", "Такой ответ сейчас недоступен.")
                    s["answers"][role] = body["option"]
                    if role in self.relay_capable:
                        cue = self.c.committed_relay(s["scene"],role,s["world"],s["answers"],
                                                     lambda path:self.media.issue(role,path),own=True)
                        # Don't deadlock legacy/incomplete content without playable media.
                        url = cue.get("url") if cue else None
                        if url and self.media.resolve(role, url.removeprefix("/media/")) is not None:
                            s["relayGate"] = {"owner":role,"key":body["key"],"done":False}
                    if all(r in s["answers"] for r in ROLES):
                        checkpoint = self._finish_current()
                elif typ == "new_campaign":
                    if phase != "finished":
                        raise Reject(409, "not_finished", "Текущая кампания ещё не завершена.")
                    if role not in s["newVotes"]:
                        s["newVotes"].append(role)
                    if len(s["newVotes"]) == len(ROLES):
                        seats = s["seats"]
                        self.s = _fresh(s["rev"] + 1, extended_cut=self.new_extended_cut)
                        self.s["seats"] = seats
                        for seat in seats.values():
                            seat["ready"] = False
                        self.projections.clear()
                        self.awaiting.clear()
                        self.holds = {r:set() for r in ROLES}
                        self.media.by_seat.clear()
                        self.startup=ColdStart()
                self._prepare_cold(now)
                self._changed()
                self._save(checkpoint)
            except (SaveError, StoryError, Reject):
                self._recover(backup, temp)
                raise
            if typ == "leave":
                return {"protocol": 1, "left": True}
            return self._snapshot(role, now)

    def media_path(self, token, ticket):
        with self.lock:
            role = self.require(token)
            rel = self.media.authorized_relative(role, ticket)
        # Disk metadata can wait independently of both players' state/choices.
        # A request made after scope revocation cannot obtain the path, while a
        # response already admitted before the cut may finish as before.
        return self.media.resolve_authorized(rel)
