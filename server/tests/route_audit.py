"""Independent presentation/credit and literal wire-disconnect checks for route_probe.

Imports the story author's independent data oracle, not the server's rules or
credit calculators. Temporary checkpoint copies never reach the release package.
"""
from __future__ import annotations
import copy
import json
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path
from queue import Empty, Queue
from route_oracle import World, play, visible
SEATS=("denis","vera")
KINDS={"rescue","loss","breach","cover","lie","humane","command"}


class AuditWorld(World):
    def __init__(self):
        super().__init__();self.actors_at_event={}
    def apply(self,e):
        for row in e.get("events",[]):
            self.actors_at_event.setdefault(row["id"],dict(self.actor))
        super().apply(e)


def metric(w,role,decision_owners):
    ids={cat:{} for cat in ("self","both","total","afterTransfer")}
    merits={kind:{r:set() for r in SEATS} for kind in ("humane","command")}
    def put(group,kind,ident):ids[group].setdefault(kind,set()).add(ident)
    for ident,row in w.events.items():
        kind=row["kind"];seat=row.get("seat")
        if kind not in KINDS:continue
        if (ident,kind,seat,row.get("subject"))==("E04.K4","humane","both","timur"):
            # Count who actually supported the correction, independently from
            # the runtime sum; the authored consequence fired if either did.
            votes=w.choices.get("E04.C02",{})
            supporters=[r for r,opt in (("denis","D1"),("vera","V1")) if votes.get(r)==opt]
            if len(supporters)==1:seat=supporters[0]
        label=row.get("subject",ident) if kind in {"rescue","loss"} else ident
        if kind in {"rescue","loss"}:put("total",kind,label)
        if seat==role:put("self",kind,label)
        if seat=="both":put("both",kind,label)
        if seat in {role,"both"} and w.actors_at_event[ident][role]!=role:put("afterTransfer",kind,label)
        if kind in merits:
            for r in SEATS:
                if seat in {r,"both"}:merits[kind][r].add(label)
    totals={g:{k:len(v) for k,v in rows.items()} for g,rows in ids.items()}
    totals["commendations"]={}
    for k,scores in merits.items():
        a,b=[len(scores[r]) for r in SEATS]
        totals["commendations"][k]=("none" if a==b==0 else "both" if a==b else SEATS[a<b])
    totals["afterTransferDecisions"]=sum(
        1 for key,pair in w.choices.items() if role in pair and decision_owners[key][role]!=role)
    return totals


def nickname_key(w,seat,stats):
    """Derive a single eligible citation from authored events, not from the server output."""
    own,both=stats["self"],stats["both"]
    values={
        "humane":own.get("humane",0)+own.get("rescue",0)+both.get("humane",0),
        "command":own.get("command",0)+both.get("command",0),
        "cover":own.get("cover",0)+both.get("cover",0),
        "independent":own.get("breach",0),
        "careful":sum(ev.get("kind") in {"inspection","matched"} and ev.get("seat") in {seat,"both"}
                      for ev in w.events.values())}
    top=max(values.values())
    ranked=[k for k,v in values.items() if v==top]
    return ranked[0] if top and len(ranked)==1 else "balanced"


def training_sheet(rows, observed, sounds, edit):
    """Conform the approved two-piece radio score independently of the runtime editor.

    Start with eligible source cues only. Work back from the two on-wire
    pieces to the original recording: no extra voice, gap, overlap or replay.
    Keep the raw archive and all other source cues on their authored times.
    """
    assert edit["preset"] == "training-room-radio-v1"
    by_id={row["id"]:row for row in observed}
    assert len(by_id)==len(observed), "duplicate training cue id"
    sheet=[]
    for raw in rows:
        ident=raw["id"];line=raw.get("lineId")
        if line=="E07.L001":
            sheet.append({**raw, "atMs":edit["responseAtMs"]})
        elif line=="E07.L002" and sounds[line].get("url"):
            left,right=by_id.get(ident,{}),by_id.get(ident+".return",{})
            src=sounds[line];cut=edit["splitMs"]
            assert (left.get("sampleOffsetMs",0),left.get("durationMs"),
                    right.get("sampleOffsetMs"),right.get("durationMs"))==(
                    0,cut,cut,src["durationMs"]-cut), "training source discontinuity"
            assert left.get("lineId")==right.get("lineId")==line
            assert left.get("url") and left["url"]==right.get("url"), "not the same granted recording"
            assert left.get("bus")==right.get("bus")==src["bus"]=="radio"
            assert left.get("envelope",[])+right.get("envelope",[])==src["envelope"], "training envelope loss"
            segments=list(left["segments"])
            for part in right["segments"]:
                segments.append({**part,"atMs":part["atMs"]+cut,"endMs":part["endMs"]+cut})
            assert segments==[{k:v[k] for k in ("atMs","endMs","text")} for v in src["segments"]]
            assert left["text"]+" "+right["text"]==src["text"]
            sheet.extend(({**raw,"atMs":edit["dispatchAtMs"]},
                          {**raw,"id":ident+".return","atMs":edit["returnAtMs"]}))
        else:
            sheet.append(raw)
    sheet.sort(key=lambda c:c["atMs"])
    assert [(x["id"],x["atMs"]) for x in sheet]==[(x["id"],x["atMs"]) for x in observed], "training timing or scope"
    return sheet


class Audit:
    def __init__(self,story,route,*,extended_cut=False):
        self.by_scene={};self.decision_actors={}
        def snap(scene,w):
            self.by_scene[scene["id"]]=copy.deepcopy(w)
            if decision:=scene.get("decision"):
                self.decision_actors[decision["key"]]=dict(w.actor)
        initial = AuditWorld()
        if not extended_cut:
            initial.flag["edition.standard50"] = True
        self.after,self.sequence=play(route,world=initial,root=story,snapshot=snap)
        self.archive_views=set();self.credits_cards=set();self.nicknames=set();self.dead_filtered=set();self.character_private=set()
        self.prior_shots={r:{} for r in SEATS}; self.takes={r:[] for r in SEATS}
        self.matched_training=set(); self.matched_take=set();self.matched_own_take=set()
        self.outfits={};self.seen_tiers=set()
        self.switches={sid:[r for r in SEATS if self.by_scene[sid].actor[r]!=self.by_scene[nxt].actor[r]]
                       for sid,nxt in zip(self.sequence,self.sequence[1:])}
    def view(self,camp,sid,role,packet):
        world=self.by_scene[sid];expected=camp.scenes[sid]
        dto=packet["scene"]
        assert packet["self"]["character"]==world.actor[role],(sid,role,"actor")
        exp_shots=[s for s in expected["shots"] if visible(s,world,role)]
        assert [x["id"] for x in exp_shots]==[x["id"] for x in dto["shots"]],(sid,role,"shot projection")
        exp_cues=[]
        for raw in expected["cues"]:
            if not visible(raw,world,role):continue
            bank=camp.foley if raw.get("fxId") else camp.audio
            asset=bank.get(raw.get("fxId") or raw.get("lineId"),{})
            who=asset.get("speaker",raw.get("speaker"))
            if world.status.get(who)=="dead" and not raw.get("archive"):
                self.dead_filtered.add((sid,role,raw["id"])); continue
            exp_cues.append(raw)
        if (sid=="E07.S01" and world.flag.get("edit.trainingRadioV1") is True
                and expected.get("soundEdit",{}).get("preset")=="training-room-radio-v1"):
            exp_cues=training_sheet(exp_cues,dto["cues"],camp.audio,expected["soundEdit"])
        assert [x["id"] for x in exp_cues]==[x["id"] for x in dto["cues"]],(sid,role,"cue projection")
        for raw,got in zip(exp_cues,dto["cues"]):
            if raw.get("ownerCharacter"): self.character_private.add((sid,role,raw["id"]))
            if raw.get("archive"):assert got.get("archive") is True
        for raw,got in zip(exp_shots,dto["shots"]):
            if raw.get("ownerCharacter"):self.character_private.add((sid,role,raw["id"]))
            if camp.ranks:
                original=raw.get("sourceChapter",expected["chapter"]) if raw.get("frame")=="archive" else expected["chapter"]
                # This authored insert is a physical shot in the present-day
                # classroom, not the previous shot projected full screen. The
                # historical uniforms are in the photograph on its wall.
                if (raw.get("insert") or {}).get("id") == "E07.FREEZE":
                    assert raw["cameraId"] == "projector" and raw["frame"] == "archive"
                    assert any(p.get("node") == "lesson_screen" for p in got["visual"]["portraits"])
                    original=expected["chapter"]
                ledger=camp.ranks.get(original,{})
                for actor in got.get("visual",{}).get("cast",[]):
                    character=actor["role"]
                    target=ledger.get("kit") if character in SEATS and (raw.get("frame")=="archive" or
                                                    world.status.get(character)!="dead") else None
                    assert actor.get("uniformTier")==target,(sid,role,"uniform not attached to filmed person/rank")
                    if target:
                        at=(sid,raw["id"],raw.get("variant"),character)
                        assert self.outfits.setdefault(at,target)==target,(sid,role,"uniform changed across peers/reload")
                        self.seen_tiers.add(target)
            key=(got["id"],got.get("variant"),got.get("cameraId"))
            if got.get("frame")!="archive":
                self.prior_shots[role][key]=max(got["durationMs"],self.prior_shots[role].get(key,0))
                if take:=dto.get("take"):
                    begin=take["offsetMs"]+got["atMs"]
                    self.takes[role].append((take["id"],begin,begin+got["durationMs"],key))
            else:
                self.archive_views.add((sid,role,raw["id"]))
                if sid.startswith("E07.") and got["id"].startswith("E01."):
                    assert self.prior_shots[role].get(key,-1)>=got["durationMs"],(sid,role,"training cited unaired shot/variant")
                    self.matched_training.add((sid,role,got["id"]))
                if raw.get("sourceTakeId"):
                    take=got.get("sourceTakeId");at=got.get("sourceOffsetMs")
                    assert take==raw["sourceTakeId"] and at==raw["sourceOffsetMs"],(sid,role,"archive hold")
                    source=(next(r for r in SEATS if r!=role) if sid=="E08.S05" else role)
                    assert any(t==take and lo<=at and at+got["durationMs"]<=hi and k==key
                               for t,lo,hi,k in self.takes[source]),(sid,role,"archive cited an unrecorded angle/time/variant")
                    (self.matched_take if source!=role else self.matched_own_take).add((sid,role,got["id"]))
            card=got.get("insert",{})
            if card.get("kind")!="credits" or got.get("frame")!="credits":continue
            pg=card["page"];want=metric(world,role,self.decision_actors)
            fields={"personal":("self","both"),"team":("total","both"),"merit":("commendations",),"after":("afterTransfer","afterTransferDecisions")}
            assert card["statistics"]=={k:want[k] for k in fields[pg]},(sid,role,"credit",pg)
            names=raw.get("insert",{}).get("pseudonyms",{})
            assert "pseudonyms" not in card
            if pg=="personal" and names:
                selected=names.get(nickname_key(world,role,want),names.get("balanced"))
                assert card.get("pseudonym")==selected,(sid,role,"earned citation")
                self.nicknames.add((sid,role,raw["id"]))
            else:assert "pseudonym" not in card
            self.credits_cards.add((sid,role,raw["id"]))


def head(peer,path):
    peer.http.request("HEAD",path,headers={"Cookie":peer.cookie})
    r=peer.http.getresponse();r.read();return r.status


def audio_prefix(peer,path):
    peer.http.request("GET",path,headers={"Cookie":peer.cookie,"Range":"bytes=0-15"})
    r=peer.http.getresponse();data=r.read()
    return (r.status==206 and (data.startswith(b"OggS") or data.startswith(b"RIFF") and data[8:12]==b"WAVE")
            and r.getheader("Content-Range","").startswith("bytes 0-"))


def drop_response(peer,path,body=None):
    """Offer the whole request to the socket, then disconnect before reading an acknowledgement."""
    headers={"Cookie":peer.cookie,"Origin":peer.origin,"Content-Type":"application/json"}
    peer.http.request("GET" if body is None else "POST",path,headers=headers,
                      body=None if body is None else json.dumps(body).encode())
    peer.http.close()


def old_readable(peer,scene):
    # HEAD only, no rendering, not evidence that the asset is artistically ready.
    paths=[s["url"] for s in scene.get("cues",[]) if s.get("url")]
    for shot in scene.get("shots",[]):
        x=shot.get("visual",{})
        paths += [x[k] for k in ("cardUrl","modelUrl","clipUrl") if k in x]
        paths += [item["modelUrl"] for item in x.get("cast",[]) if "modelUrl" in item]
    return next((p for p in paths if head(peer,p)==200),None)


def reopen_shipping(root,saved,old_peers,roles,expected_sid,old_path,changed,Peer,verify_view):
    """An independent OS process (shipping CLI), using a byte-for-byte checkpoint copy."""
    with tempfile.TemporaryDirectory(prefix="p52-checkpoint-") as scratch:
        data=Path(scratch)/"Проверка сохранения";shutil.copytree(saved,data)
        proc=subprocess.Popen([sys.executable,"-u","-B",str(root/"server/main.py"),"--no-browser","--bind","127.0.0.1",
                               "--port","0","--data-dir",str(data)],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        peers={}
        try:
            q=Queue()
            threading.Thread(target=lambda:q.put(proc.stdout.readline()),daemon=True).start()
            try:line=q.get(timeout=12)
            except Empty:raise AssertionError("shipping process did not reopen the committed checkpoint") from None
            if not line:raise AssertionError("shipping process did not start")
            port=int(line.decode("utf-8").strip().rsplit(":",1)[1].strip("/"))
            for r in SEATS:
                peers[r]=Peer(port);peers[r].cookie=old_peers[r].cookie
                pkt=peers[r].request("/api/state?fresh=1")
                assert pkt["self"]["role"]==r and pkt["self"]["character"]==roles[r]
                assert pkt["scene"]["id"]==expected_sid and pkt["self"]["needsLoad"]
                verify_view(r,pkt)
            if old_path: assert head(peers[changed],old_path)==404
            return True
        finally:
            for p in peers.values():p.http.close()
            if proc.poll() is None:proc.terminate()
            try:proc.wait(3)
            except subprocess.TimeoutExpired:proc.kill();proc.wait()
            for pipe in (proc.stdout,proc.stderr):pipe.close()
