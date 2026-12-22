"""Load private authored content; project only the permitted view of the current cut."""
from __future__ import annotations

import json
import math
import re
from pathlib import Path
from server.court_surround import city_for
from server.e06_shoreline import shoreline_cut
from .e09_return_lamp import return_lamp
from server.e08_wrap_exit import wrap_exit

from .receipt_desk import field_desk
from .rules import ROLES, StoryError, apply_effects, credit_style, key, matches, personal_statistics


def _object_file(path):
    value = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(value, dict):
        raise StoryError("object expected")
    return value


def _path_below(root, name):
    if not isinstance(name, str) or "\\" in name or "\x00" in name:
        raise StoryError("invalid catalog path")
    path = (root / name).resolve()
    if not path.is_relative_to(root.resolve()) or not path.is_file():
        raise StoryError("missing catalog component")
    return path



def _load_visual_units(root):
    """Combine private per-chapter production maps without replacing a shot."""
    art = root / "art"
    base_file = art / "catalog.json"
    units = art / "units"
    # Private authored files, never public static routes. Read only normal
    # chapter names, not editor backups, temporary fragments or directories.
    if units.is_symlink() or art.is_symlink():
        raise StoryError("invalid private art directory")
    extras = sorted(units.glob("E[0-9][0-9].json"))

    def unique(pairs):
        obj = {}
        for name, value in pairs:
            if name in obj:
                raise StoryError("duplicate key in private art")
            obj[name] = value
        return obj

    def read(path):
        value = json.loads(_path_below(root, path.relative_to(root).as_posix()).read_text(
            encoding="utf-8-sig"), object_pairs_hook=unique)
        if not isinstance(value, dict):
            raise StoryError("object expected in private art")
        return value

    base = read(base_file) if base_file.is_file() else {}
    if not extras:
        return base  # existing stand-alone catalog format, including no artwork yet
    if base and (type(base.get("schema")) is not int or base["schema"] != 1
                 or not isinstance(base.get("shots"), dict)):
        raise StoryError("invalid private art catalog")
    shots = dict(base.get("shots", {}))
    for file in extras:
        group = read(file)
        if type(group.get("schema")) is not int or group["schema"] != 1 or not isinstance(group.get("shots"), dict):
            raise StoryError("invalid private art unit")
        for shot, row in group["shots"].items():
            if not key(shot).startswith(file.stem + ".") or shot in shots or not isinstance(row, dict):
                raise StoryError("conflicting private art shot")
            shots[shot] = row
    return dict(base, schema=1, shots=shots)

def visible(row, role, world, answers):
    # Test the audience first: even malformed foreign entries mustn't disclose
    # their text, IDs, preload links or condition results to this seat.
    return (row.get("visibility") in ("both", role)
            and row.get("ownerCharacter", world["actors"][role]) == world["actors"][role]
            and matches(row.get("when"), world, answers))


def _pick(mapping, fields):
    return {f: mapping[f] for f in fields if f in mapping}


class Campaign:
    def __init__(self, compiled, audio=None, foley=None, visual=None, cast=None, ranks=None):
        if compiled.get("schema") != 1 or not isinstance(compiled.get("scenes"), dict):
            raise StoryError("unsupported campaign format")
        self.scenes = compiled["scenes"]
        self.start = compiled.get("start")
        if self.start not in self.scenes:
            raise StoryError("missing first scene")
        self.audio = audio or {}
        self.foley = foley or {}
        self.visual = (visual or {}).get("shots", visual or {})
        self.cast = cast or {}
        self.ranks = (ranks or {}).get("episodes", {})
        if ranks and (ranks.get("schema")!=1 or set(ranks.get("seats",()))!=set(ROLES) or
                      any(not isinstance(x,dict) or x.get("kit") not in {"trainee","patrol","elite"}
                          or not isinstance(x.get("rank"),str) for x in self.ranks.values())):
            raise StoryError("invalid rank wardrobe data")
        for sid, scene in self.scenes.items():
            key(sid)
            if scene.get("id") != sid or type(scene.get("durationMs")) is not int or scene["durationMs"] <= 0:
                raise StoryError("invalid scene input")
            for outcome in scene.get("outcomes", []):
                if outcome.get("next") is not None and outcome["next"] not in self.scenes:
                    raise StoryError("unresolved scene destination")

    @classmethod
    def from_disk(cls, root):
        root = Path(root)
        story_dir = root / "story"
        data = _object_file(story_dir / "campaign.json")
        if "episodes" in data:
            merged = {}
            for file in data["episodes"]:
                ep = _object_file(_path_below(story_dir, file))
                if ep.get("schema") != 1 or not isinstance(ep.get("scenes"), dict):
                    raise StoryError("episode schema")
                if merged.keys() & ep["scenes"].keys():
                    raise StoryError("duplicate scene")
                merged.update(ep["scenes"])
            data = dict(data, scenes=merged)
        assets = []
        for relative in ("audio/catalog.json", "audio/foley.json", "art/catalog.json", "story/cast.json", "story/ranks.json"):
            file = root / relative
            if relative == "art/catalog.json":
                assets.append(_load_visual_units(root))
            else:
                assets.append(_object_file(file) if file.is_file() else {})
        return cls(data, *assets)

    def chapter_number(self, scene_id):
        ch = self.scenes[scene_id].get("chapter", "")
        return int(ch[1:]) if re.fullmatch(r"E(?:0[1-9]|10)", ch) else 0

    def options(self, scene_id, role, world, answers, grant=None):
        decision = self.scenes[scene_id].get("decision")
        if not decision:
            return None
        order = decision.get("order", "parallel")
        first = {"denisFirst": "denis", "veraFirst": "vera"}.get(order)
        if first and first != role and first not in answers:
            return None
        # A simultaneous ballot must not reveal the other's choice through a
        # disappearing option. Only an explicitly sequenced second response
        # may be conditioned on the first answer.
        allowed = {r: v for r, v in answers.items() if r == role or (first and r == first and r != role)}
        side = decision[role]
        options = [_pick(o, ("id", "label")) for o in side["options"]
                   if matches(o.get("when"), world, allowed)]
        if not options:
            raise StoryError("no valid decision options")
        result = {"key": decision["key"], "prompt": side.get("prompt", ""), "options": options}
        if first and first != role and grant is not None:
            cue = self.committed_relay(scene_id, role, world, answers, grant)
            if cue is not None:
                result["relay"] = cue
        return result

    def committed_relay(self, scene_id, role, world, answers, grant, *, own=False):
        decision = self.scenes[scene_id].get("decision")
        if not decision:
            return None
        first = {"denisFirst":"denis", "veraFirst":"vera"}.get(decision.get("order"))
        if not first or first not in answers or own != (first == role):
            return None
        allowed = {first:answers[first]}
        chosen = next((o for o in decision[first]["options"] if o["id"] == answers[first]
                       and matches(o.get("when"), world, allowed)), None)
        if not chosen or not chosen.get("relay"):
            return None
        raw = {"visibility":"both", **chosen["relay"], "atMs":0, "id":decision["key"] + ".relay"}
        if not visible(raw, role, world, allowed):
            return None
        cue = self._cue(raw, world, grant, 0)
        if cue is not None:
            cue["key"] = decision["key"]
        return cue

    def transition(self, scene_id, world, answers):
        scene = self.scenes[scene_id]
        chapter = self.chapter_number(scene_id)
        can_lose = chapter >= 9 and "E09.C01" in world["history"]
        for rule in scene.get("rules", []):
            if matches(rule.get("when"), world, answers):
                apply_effects(world, rule.get("effects"), answers, chapter, can_lose)
        outcomes = scene.get("outcomes", [])
        if not outcomes:
            return None
        for outcome in outcomes:
            if matches(outcome.get("when"), world, answers):
                apply_effects(world, outcome.get("effects"), answers, chapter, can_lose)
                return outcome.get("next")
        raise StoryError("no matching transition")

    def _cue(self, raw, world, grant, scene_duration, *, has_take=False):
        is_fx = bool(raw.get("fxId"))
        lid = raw.get("fxId") if is_fx else raw.get("lineId")
        asset = (self.foley if is_fx else self.audio).get(lid, {})
        who = asset.get("speaker", raw.get("speaker"))
        if who and world["status"].get(who) == "dead" and not raw.get("archive"):
            return None
        cue = _pick(raw, ("id", "atMs", "lineId", "fxId", "archive"))
        for k in ("text", "speaker", "bus", "durationMs", "envelope", "envelopeHz"):
            if k in asset:
                cue[k] = asset[k]
            elif k in raw:
                cue[k] = raw[k]
        # PTT on/off belongs to this single authorized radio file. Only the
        # measured word interval is exposed, not voice/source or mix metadata.
        if not is_fx:
            span=cue.get("durationMs");lo=asset.get("speechStartMs");hi=asset.get("speechEndMs")
            if all(type(x) in (int,float) and math.isfinite(x) for x in (span,lo,hi)) and span>=0:
                cue["speechStartMs"]=max(0,min(round(span),round(lo)))
                cue["speechEndMs"]=max(cue["speechStartMs"],min(round(span),round(hi)))
        if who and isinstance(self.cast.get(who), str):
            cue["speakerLabel"] = self.cast[who]
        if asset.get("segments") and not is_fx:
            cue["segments"] = [_pick(seg, ("atMs", "endMs", "text")) for seg in asset["segments"]]
        if is_fx and asset.get("loop") is True and raw.get("loop") is True:
            cue["loop"] = True
            span = max(0, scene_duration - cue.get("atMs", 0))
            cue["durationMs"] = min(span, raw.get("durationMs", span))
            if raw.get("holdBed") is True:
                cue["holdBed"] = True
                if has_take and cue.get("bus")=="ambience" and raw.get("bedSwitch") is True:
                    at,fade=cue.get("atMs"),raw.get("fadeMs",0)
                    if type(at) is not int or not 0<at<scene_duration or type(fade) is not int or not 0<=fade<=cue["durationMs"]:
                        raise StoryError("invalid timed bed change")
                    cue.update(bedSwitch=True,fadeMs=fade)
        if asset.get("url"):
            cue["url"] = grant(asset["url"].lstrip("/"))
        else:
            cue["missingAudio"] = True
        return cue

    def _insert(self, item, shot, chapter, role, world):
        if (item.get("visibility", role) not in ("both", role)
                or item.get("ownerCharacter", world["actors"][role]) != world["actors"][role]
                or not matches(item.get("when"), world, {})):
            return None
        card = _pick(item, ("kind", "title", "id"))
        lines = []
        for ln in item.get("lines", []):
            if isinstance(ln, str):
                lines.append(ln)
            elif (isinstance(ln, dict) and isinstance(ln.get("text"), str)
                    and ln.get("visibility", role) in ("both", role)
                    and ln.get("ownerCharacter", world["actors"][role]) == world["actors"][role]
                    and matches(ln.get("when"), world, {})):
                lines.append(ln["text"])
        card["lines"] = lines
        zone=item.get("safeZone")
        if (shot.get("frame")=="phone" and item.get("kind")=="phone" and isinstance(zone,list) and len(zone)==4
                and all(type(v) in (int,float) and math.isfinite(v) and 0<=v<=1 for v in zone)):
            x,y,w,h=zone
            if w>0 and h>0 and x+w<=1.000000001 and y+h<=1.000000001:
                card["safeZone"]=list(zone)
        if chapter != "E10" or shot.get("frame") != "credits" or item.get("kind") != "credits":
            return card
        page = item.get("page", "personal")
        allowed = {"personal":("self","both"), "team":("total","both"), "merit":("commendations",),
                   "after":("afterTransfer","afterTransferDecisions")}
        if page not in allowed:
            raise StoryError("unknown credit card page")
        stats = personal_statistics(world, role)
        card["page"] = page
        card["statistics"] = _pick(stats, allowed[page])
        if page == "personal":
            names = item.get("pseudonyms", {})
            if isinstance(names,dict):
                label = names.get(credit_style(world, role, stats), names.get("balanced"))
                if isinstance(label,str) and label.strip():
                    card["pseudonym"] = label
        return card

    def _archive_source(self, raw, world, here):
        if raw.get("frame") != "archive" or "sourceTakeId" not in raw:
            return {}
        take_id = key(raw["sourceTakeId"])
        start, duration = raw.get("sourceOffsetMs"), raw["durationMs"]
        if type(start) is not int or start < 0:
            raise StoryError("invalid archive source offset")
        # A replay can cite only film time actually visited on this route, not
        # an unaired branch or a forthcoming angle. A single take can span
        # several authored scenes. Nothing here changes the world or its clock.
        pieces = []
        for sid in world.get("visited", []):
            if sid == here:
                break
            scene = self.scenes.get(sid, {})
            t = scene.get("take", {})
            if t.get("id") == take_id:
                left = t["offsetMs"]
                pieces.append((left, min(t["totalMs"],left+scene["durationMs"])))
        end = start
        for lo, hi in sorted(pieces):
            if lo <= end < hi:
                end = hi
            if end >= start+duration:
                return {"sourceTakeId":take_id,"sourceOffsetMs":start}
        return {}

    @staticmethod
    def _models(item, target, grant, stable):
        model = item.get("model") or item.get("modelUrl")
        if not model:
            return  # a lite path alone cannot introduce a new set or actor
        model = model.lstrip("/")
        target["modelUrl"] = grant(model)
        if stable:
            target["modelKey"] = stable(model)
        lite = item.get("lite")
        if lite is None:
            return
        if not isinstance(lite,str) or not re.fullmatch(r"/?assets/visual/lod/[A-Za-z0-9_-]+\.glb",lite):
            raise StoryError("invalid alternate stage model")
        path = lite.lstrip("/")
        target["liteUrl"] = grant(path)
        if stable:
            target["liteKey"] = stable(path)

    @staticmethod
    def _performance(base, raw):
        if not base:
            return base
        table = base.get("performances", {})
        if not isinstance(table, dict):
            raise StoryError("invalid performance table")
        variant = raw.get("variant")
        selected = table.get(variant) if isinstance(variant, str) else None
        if selected is None:
            return None if base.get("variantOnly") is True else base
        if not isinstance(selected,dict):
            raise StoryError("invalid current performance")
        # A take may have matched costumes and cast across branches, while
        # movements and a document genuinely differ. Never accept an override
        # of those common assets, or send the table to either browser.
        return {**base, **_pick(selected,("clip","portraits"))}

    @staticmethod
    def _print_post(base, shot_id, world):
        if not base or 'insideVeraCut' not in base:
            return base
        from .inside_post import paths, requires_own_station
        cut = base['insideVeraCut']
        try:
            paths(shot_id, cut)
        except ValueError as exc:
            raise StoryError("invalid print station cut") from exc
        flags = world.get('flags')
        if not isinstance(flags, dict) or flags.get('inside') != 'vera':
            return base  # existing primary lens remains valid for old saves
        # Never inherit the other desk's previously unguarded screen. An
        # artist may add explicitly scoped rows to regular host-only portraits.
        portraits = [p for p in base.get('portraits', []) if isinstance(p, dict) and requires_own_station(p.get('when'))]
        return {**base, **cut, 'portraits': portraits}

    @staticmethod
    def _closing_archive_desk(base, shot_id, world):
        """One saved E05 result selects one physical closing take on the host.
        IDs, timeline, choice and saves stay unchanged. No state table is projected.
        Pre-tone saves with a valid persisted answer pair recover the existing
        storyboard result; unknown or malformed historical state stays neutral.
        """
        if not base or 'archiveToneCuts' not in base:
            return base
        table = base['archiveToneCuts']
        if (shot_id not in ('E05.S02.P21', 'E05.S02.P22') or not isinstance(table, dict)
                or set(table) != {'clean', 'improv', 'suspect'}):
            raise StoryError("invalid archive desk cut table")
        for tone, cut in table.items():
            if (not isinstance(cut, dict) or set(cut) != {'clip', 'dressing'}
                    or cut['clip'] != f"assets/visual/clips/e05_ledger_end_{tone}_{shot_id[-2:]}.json"
                    or cut['dressing'] != {'model': f'assets/visual/e05_ledger_end_{tone}.glb'}):
                raise StoryError("invalid archive desk cut")
        flags = world.get('flags')
        if not isinstance(flags, dict):
            return base
        tone = flags.get('cover.tone')
        if not isinstance(tone, str) or tone not in table:
            pair = flags.get('cover.pair')
            tone = ({'11':'clean','22':'clean','33':'clean','12':'improv','23':'improv',
                     '32':'improv','13':'suspect','21':'suspect','31':'suspect'}.get(pair)
                    if isinstance(pair, str) else None)
        return {**base, **table[tone]} if tone is not None else base

    @staticmethod
    def _family_call_stage(base, raw, world):
        """Grant only the authored home/Denis call, after the host resolved consent.
        A refused, substituted or unimplemented call must not see the original take.
        """
        if not base or 'familyCallCut' not in base:
            return base
        if 'callTakes' in base:
            from .family_call import choose
            return choose(base, raw['id'], world)
        shot = raw['id']
        cut = base['familyCallCut']
        if (shot not in ('E10.S04.P01', 'E10.S04.P02', 'E10.S04.P03',
                        'E10.S04.P04', 'E10.S04.P05', 'E10.S04.P06') or cut != 'home_denis'):
            raise StoryError("invalid family call cut")
        actors, status, flags = world.get('actors', {}), world.get('status', {}), world.get('flags', {})
        if (flags.get('family') != 'home' or flags.get('caller') != 'denis'
                or flags.get('E10.C03.denis') not in ('D1', 'D2')
                or any(actors.get(seat) != seat or status.get(seat) != 'healthy' for seat in ROLES)):
            return None
        return base

    def _portraits(self, visual, role, world, allowed, grant, stable, scene_id, shot_id):
        rows = visual.get("portraits", [])
        if not isinstance(rows,list):raise StoryError("invalid portrait rows")
        out=[];nodes=set()
        for row in rows:
            if not isinstance(row,dict):raise StoryError("invalid portrait")
            if not visible(row, role, world, allowed):
                continue
            node,path=row.get("node"),row.get("photo")
            if not isinstance(node,str) or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9._-]{0,63}",node):
                raise StoryError("invalid portrait mount")
            if (not isinstance(path,str) or not re.fullmatch(r"/?assets/visual/portraits/[A-Za-z0-9_-]{1,48}\.webp",path)
                    or node in nodes):
                raise StoryError("invalid or duplicate portrait surface")
            path=path.lstrip("/")
            # A stop photograph is mounted inside the present-day training room.
            # A stale flag is not evidence that the depicted first-chapter outcome occurred.
            if path.startswith('assets/visual/portraits/e07_archive_'):
                v=world.get('flags',{}).get('opening.publicClip')
                if not isinstance(v,str) or v not in ('A','B','C','D'):continue
                allowed_shots=(f'E07.S01.P{30+"ABCD".index(v)}','E07.S01.P15' if role=='denis' else 'E07.S01.P16')
                if (scene_id!='E07.S01' or shot_id not in allowed_shots or node!='lesson_screen' or
                    path!=f'assets/visual/portraits/e07_archive_{v.lower()}_{role[0]}.webp'):continue
                prev=world.get('visited',[])
                if scene_id in prev:prev=prev[:prev.index(scene_id)]
                if f'E01.S02{v}' not in prev:continue
            atlas=row.get("atlas")
            archive_tags=("cell", "lens", "correction")
            if atlas is not None or any(path.startswith(f"assets/visual/portraits/e10_{v}_") for v in archive_tags):
                index = next((i for i, v in enumerate(archive_tags)
                              if path == f"assets/visual/portraits/e10_{v}_{role[0]}.webp"), None)
                if index is None or role not in ROLES:
                    raise StoryError("invalid historical screen")
                tag=archive_tags[index]; seat=ROLES.index(role)
                old_shot=f"E01.S04.P{1+index*2+seat:02}"
                presentation=f"E10.S02.P{7+index*2+seat:02}"
                decision=f"D{index+1}";expected={"cols":10,"rows":12,"fps":12,"frames":120}
                if (scene_id!="E10.S02" or shot_id!=presentation or node!="contest_screen" or
                    type(atlas) is not dict or atlas!=expected or any(type(x) is not int for x in atlas.values())):
                    raise StoryError("invalid historical screen")
                prior=world.get("visited",[])
                if scene_id in prior:prior=prior[:prior.index(scene_id)]
                source=next((x for x in self.scenes.get("E01.S04",{}).get("shots",[]) if x.get("id")==old_shot),None)
                # Legacy saves may lack the answer record; their original per-role flag and
                # a prior visit still have to agree. An explicit contradictory history never wins a grant.
                episode=world.get("history",{}).get("E01.C02")
                if (episode is not None and (not isinstance(episode,dict) or episode.get("scene")!="E01.S03" or
                    not isinstance(episode.get("answers"),dict) or episode["answers"].get("denis")!=decision)):
                    continue
                if ("E01.S04" not in prior or world["flags"].get("zolo.clip")!=tag or
                    not source or source.get("variant")!=decision or not visible(source,role,world,allowed)):
                    continue
            nodes.add(node)
            entry={"node":node,"photoUrl":grant(path)}
            if atlas is not None:entry["atlas"]=atlas
            if stable:entry["photoKey"]=stable(path)
            out.append(entry)
        return out

    def project(self, scene_id, role, world, answers, grant, stable=None):
        scene = self.scenes[scene_id]
        # Never pass live answers to playback cues for simultaneous choices.
        # Cards are projected separately with explicit turn order.
        allowed = {}
        out = _pick(scene, ("id", "chapter", "title", "durationMs", "cameraLock"))
        take = scene.get("take")
        if take:
            out["take"] = _pick(take, ("id", "offsetMs", "totalMs"))
            out.update(takeId=take["id"], takeOffsetMs=take["offsetMs"], takeDurationMs=take["totalMs"])
        shots, cues = [], []
        for raw in scene.get("shots", []):
            if not visible(raw, role, world, allowed):
                continue
            shot = _pick(raw, ("id", "atMs", "durationMs", "kind", "cameraId", "variant",
                               "frame", "callSign", "cameraLabel"))
            shot.update(self._archive_source(raw, world, scene_id))
            if raw.get("insert"):
                insert = self._insert(raw["insert"], raw, scene.get("chapter"), role, world)
                if insert is not None:
                    shot["insert"] = insert
            # Optional pre-rendered shot or object URL. Paths always become
            # per-seat capabilities, never point to a complete source directory.
            if raw.get("url"):
                shot["url"] = grant(raw["url"].lstrip("/"))
            visual = self._performance(raw.get("visual", self.visual.get(raw["id"])), raw)
            visual = field_desk(visual, raw, world)
            visual = self._closing_archive_desk(visual, raw["id"], world)
            visual = return_lamp(visual, raw, world)
            visual = shoreline_cut(visual, raw["id"], world)
            visual = wrap_exit(visual, raw["id"], world)
            visual = self._print_post(visual, raw["id"], world)
            visual = self._family_call_stage(visual, raw, world)
            if raw.get("sourceTakeId") and not shot.get("sourceTakeId"):
                # Missing historical coverage can never grant a future take file.
                visual = None
            if visual:
                vis = {"type": "stage", "shotId": raw["id"], "role": role, **_pick(visual, ("set", "setup")),
                       **_pick(raw, ("variant", "cameraId"))}
                self._models(visual, vis, grant, stable)
                if "dressing" in visual:
                    # One fixed local high prop set for a currently visible plan, never the source row or raw path.
                    dressing=visual["dressing"]
                    if (not vis.get("modelUrl") or not isinstance(dressing,dict) or set(dressing)!={"model"}
                            or not isinstance(dressing["model"],str)
                            or not re.fullmatch(r"/?assets/visual/[A-Za-z0-9_-]{1,96}\.glb",dressing["model"])):
                        raise StoryError("invalid dressing model")
                    layer={}
                    self._models(dressing,layer,grant,stable)
                    vis["dressing"]=layer
                    public_city=city_for(raw["id"], visual)
                    if public_city:
                        vis["surround"]={}
                        self._models(public_city,vis["surround"],grant,stable)
                portraits=self._portraits(visual, role, world, allowed, grant, stable, scene_id, raw["id"])
                if portraits:vis["portraits"]=portraits
                if visual.get("clip"):
                    path=visual["clip"]
                    if not isinstance(path,str) or not re.fullmatch(r"/?assets/visual/clips/[A-Za-z0-9_-]{1,96}\.json",path):
                        raise StoryError("invalid motion clip")
                    path=path.lstrip("/")
                    vis["clipUrl"] = grant(path)
                    if stable:
                        vis["clipKey"] = stable(path)
                if visual.get("card"):
                    vis["cardUrl"] = grant(visual["card"].lstrip("/"))
                vis["cast"] = []
                for item in visual.get("cast", []):
                    if item.get("visibility", role) not in ("both", role) or not matches(item.get("when"), world, allowed):
                        continue
                    actor = {"role": item["role"]}
                    principal=item["role"]
                    if principal in ROLES and self.ranks:
                        ch=scene.get("chapter");archive=raw.get("frame")=="archive"
                        # During the freeze the camera is inside the current classroom;
                        # historical uniforms are already in its projector photograph.
                        classroom_freeze=(scene_id=="E07.S01" and raw["id"] in
                                           ("E07.S01.P30","E07.S01.P31","E07.S01.P32","E07.S01.P33"))
                        if archive and "sourceChapter" in raw and not classroom_freeze:
                            source=raw["sourceChapter"]
                            witnessed={self.scenes[s].get("chapter") for s in world.get("visited",[]) if s in self.scenes}
                            ch=source if source in witnessed else None
                        entry=self.ranks.get(ch)
                        if entry and (archive or world["status"].get(principal)!="dead"):
                            actor["uniformTier"]=entry["kit"]
                    self._models(item, actor, grant, stable)
                    vis["cast"].append(actor)
                shot["visual"] = vis
            shots.append(shot)
        for raw in scene.get("cues", []):
            if not visible(raw, role, world, allowed):
                continue
            cue = self._cue(raw, world, grant, scene["durationMs"], has_take=bool(take))
            if cue:
                cues.append(cue)
        switches=[c for c in cues if c.get("bedSwitch")]
        if switches and (len(switches)!=1 or len([c for c in cues if c.get("holdBed") and c.get("atMs")==0])!=1):
            raise StoryError("one timed bed change must follow one authorized starting bed")
        out["shots"], out["cues"] = shots, cues
        return out
