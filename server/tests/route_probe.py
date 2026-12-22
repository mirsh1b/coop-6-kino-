"""Accelerated transport regression against M3's independent authored-data oracle.

Runs THE host's real HTTP API with two cookie jars, a temporary save directory, and
an injected monotonic clock. No shipping speed control, test-only HTTP endpoint,
render, audio or normal-speed QA is implied. Point --root at an immutable build.
"""
from __future__ import annotations

import argparse
import hashlib
import http.client
import json
import statistics
import sys
import tempfile
import threading
import time
from http.cookies import SimpleCookie
from pathlib import Path

SRC = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(SRC))
sys.path.insert(0,str(SRC/"story/tests"))
from route_audit import Audit, metric, head, audio_prefix, drop_response, old_readable, reopen_shipping
from server.campaign import Campaign
from server.game import Game
from server.main import LANServer
from server.store import SaveStore

SEATS=("denis","vera")


class Peer:
    def __init__(self, port):
        self.http=http.client.HTTPConnection("127.0.0.1",port,timeout=8)
        self.origin=f"http://127.0.0.1:{port}"
        self.cookie=""
        self.rtts=[]

    def request(self,path,payload=None,expected=200,binary=False):
        headers={"Accept":"application/json","Cookie":self.cookie}
        if payload is not None:headers.update({"Content-Type":"application/json","Origin":self.origin})
        begin=time.perf_counter()
        self.http.request("GET" if payload is None else "POST",path,
             body=None if payload is None else json.dumps(payload,ensure_ascii=False).encode(),headers=headers)
        resp=self.http.getresponse();data=resp.read()
        if path.startswith("/api/state"):self.rtts.append((time.perf_counter()-begin)*1000)
        if val:=resp.getheader("Set-Cookie"):
            cookie=SimpleCookie();cookie.load(val)
            self.cookie="; ".join(k+"="+v.value for k,v in cookie.items())
        if resp.status!=expected:
            code=(json.loads(data).get("error","reply") if not binary else "media")
            raise AssertionError(f"HTTP {resp.status}; expected {expected}; {code}")
        return data if binary else json.loads(data)

    def state(self):return self.request("/api/state")
    def act(self,typ,**values):return self.request("/api/action",{"type":typ,**values})


def fingerprint(root):
    idx=root/"story/campaign.json"; raw=idx.read_bytes()
    h=hashlib.sha256(raw)
    for name in json.loads(raw)["episodes"]:h.update((root/"story"/name).read_bytes())
    return h.hexdigest()


def run(root,route,choice_ms=15000,wire_media=False,ordered_transport=False,observe=None,*,extended_cut=False,payoff_anchors=()):
    root=Path(root).resolve()
    digest=fingerprint(root)
    audit=Audit(root/"story",route,extended_cut=extended_cut);expected,sequence=audit.after,audit.sequence
    camp=Campaign.from_disk(root)
    now=[100000]
    matrix={};wire_checked=set();wire_missing=set()
    # Optional: compare an explicitly authored K1-K5 payoff across a fresh host.
    # No special frame receipt, altered choice, shipping control, or QA sign-off.
    anchors=set(payoff_anchors)
    verified=set()
    count={"scenes":0,"perspectives":0,"privateCuePairs":0,"decisions":0,"retries":0,"resumeChecks":0,
           "roleSwitches":0,"wireDropsAtReassignment":0,"shippingCheckpointReopens":0,"oldAssetRevocations":0,"newOwnerOnlyMedia":0,"relayCues":0,"missingProjectedLines":set(),"takeEditMs":{}}
    with tempfile.TemporaryDirectory(prefix="p52-packet-") as tmp:
        def make():
            return Game(camp,SaveStore(Path(tmp)),root/"assets",lambda:now[0],lambda:now[0],extended_cut=extended_cut)
        g=make()
        server=LANServer(("127.0.0.1",0),root,g)
        thread=threading.Thread(target=lambda:server.serve_forever(poll_interval=.02),daemon=True);thread.start()
        p={r:Peer(server.server_port) for r in SEATS}
        def both(query="/api/state"):
            return {r:v.request(query) for r,v in p.items()}
        def verify_packet(s,sid,r):
            assert s["self"]["role"]==r and s["scene"]["id"]==sid
            assert not ({"digest","secret","option","answer","votes"} & set(s["partner"]))
            assert not ({"flags","world","knowledge","history","rules","actors"} & set(s))
            audit.view(camp,sid,r,s)
            view=s["scene"]
            assert not ({"flags","rules","decision","outcomes","next","effects"} & set(view))
            for cue in view.get("cues",[]):
                assert "when" not in cue and "visibility" not in cue and "voiceId" not in cue
                if "url" in cue:
                    assert cue["url"].startswith("/media/")
                    marker=(r,sid,cue.get("lineId"),cue["id"])
                    if wire_media and cue.get("lineId") and marker not in wire_checked|wire_missing:
                        if audio_prefix(p[r],cue["url"]):
                            other=next(x for x in SEATS if x!=r)
                            assert head(p[other],cue["url"])==404,(sid,r,"other role accessed a per-seat ticket")
                            wire_checked.add(marker)
                        else:
                            wire_missing.add(marker);count["missingProjectedLines"].add(cue["lineId"])
                elif cue.get("lineId"):
                    count["missingProjectedLines"].add(cue["lineId"])
                    if wire_media:wire_missing.add((r,sid,cue["lineId"],cue["id"]))
            for shot in view.get("shots",[]):
                assert not ({"when","visibility"} & set(shot))
                vis=shot.get("visual",{})
                for k in ("modelUrl","cardUrl"):
                    if k in vis: assert vis[k].startswith("/media/")
                for c in vis.get("cast",[]):assert not c.get("modelUrl") or c["modelUrl"].startswith("/media/")
        def resume_all():
            nonlocal g
            g=make();server.game=g
            states=both("/api/state?fresh=1")
            for r in SEATS:
                assert states[r]["self"]["role"]==r
                if states[r]["self"]["needsLoad"]:p[r].act("loaded",rev=states[r]["sceneRev"])
            count["resumeChecks"]+=1
        def payoff_reload(anchor, side, sid):
            def signature(role,view):
                # New process-local tickets/cache keys are expected. Compare the
                # authorized assets, not cookie/token values; never print them.
                def semantic(value):
                    if isinstance(value,dict):
                        return {k:semantic(v) for k,v in value.items()
                                if k not in ("modelKey","liteKey","photoKey","clipKey")}
                    if isinstance(value,list):return [semantic(v) for v in value]
                    if isinstance(value,str) and value.startswith("/media/"):
                        path=g.media.authorized_relative(role,value.split("/")[-1])
                        assert path is not None,(anchor,side,role,"ungranted projection")
                        return ("asset",path)
                    return value
                return (view["self"]["role"],view["self"]["character"],view["self"]["submitted"],
                        view["sceneRev"],view["elapsedMs"],semantic(view["scene"]),semantic(view.get("decision")))
            assert (anchor,side) not in verified
            before=both(); world=json.dumps(g.s["world"],sort_keys=True)
            assert all(v["scene"]["id"]==sid for v in before.values())
            if side=="before":
                assert all(x["phase"]=="choice" for x in before.values()) and anchor not in g.s["world"]["history"]
            if side=="after":
                assert g.s["world"]["history"][anchor]["answers"]==expected.choices[anchor]
            signatures={r:signature(r,before[r]) for r in SEATS}
            resume_all()  # re-open the actual SaveStore, both role cookies return via HTTP
            after=both()
            assert json.dumps(g.s["world"],sort_keys=True)==world,(anchor,side,"world changed on reopen")
            for r in SEATS:
                assert signatures[r]==signature(r,after[r]),(anchor,side,r,"restored projection differs")
            verified.add((anchor,side))
        def transfer_boundary(sid,next_sid,changed,prior):
            # The replacement client's socket has closed before its first new
            # packet. Only the surviving peer may observe the initial transition.
            other=next(r for r in SEATS if r!=changed)
            deadline=time.monotonic()+2
            while True:
                w=p[other].state()
                if w["scene"]["id"]==next_sid:break
                if time.monotonic()>=deadline:raise AssertionError("wire-dropped submission was not committed")
                time.sleep(.005)
            old_events=dict(g.s["world"]["events"]);actors=dict(audit.by_scene[next_sid].actor)
            assert w["partner"]["character"]==actors[changed] and w["phase"]=="loading"
            for step in (800,800,900):
                now[0]+=step;w=p[other].state()
            assert w["elapsedMs"]==0 and not w["partner"]["online"] and "connection" in w["pauseReasons"]
            assert reopen_shipping(root,Path(tmp),p,actors,next_sid,prior,changed,Peer,
                                   lambda r,x:audit.view(camp,next_sid,r,x))
            count["shippingCheckpointReopens"]+=1
            re=p[changed].request("/api/state?fresh=1")
            assert re["self"]["character"]==actors[changed] and re["self"]["role"]==changed
            if prior:
                assert head(p[changed],prior)==404;count["oldAssetRevocations"]+=1
            owned={c["id"] for c in camp.scenes[next_sid]["cues"] if c.get("ownerCharacter")==actors[changed]}
            for cue in re["scene"]["cues"]:
                if cue["id"] in owned and cue.get("url") and head(p[changed],cue["url"])==200:
                    assert head(p[other],cue["url"])==404
                    count["newOwnerOnlyMedia"]+=1
            assert g.s["world"]["events"]==old_events
            count["wireDropsAtReassignment"]+=1

        try:
            for r in SEATS:p[r].request("/api/join",{"protocol":1,"role":r,"nick":"QA "+r})
            for r in SEATS:p[r].act("ready",value=True)
            last_actors={r:r for r in SEATS}
            for index,sid in enumerate(sequence):
                switched=audit.switches.get(sid,[])
                assert len(switched)<=1
                next_sid=sequence[index+1] if index+1<len(sequence) else None
                if anchors and index:
                    prior_dec=camp.scenes[sequence[index-1]].get("decision")
                    if prior_dec and prior_dec["key"] in anchors:
                        payoff_reload(prior_dec["key"],"after",sid)
                if sid in anchors:
                    payoff_reload(sid,"witness",sid)
                states=both()
                assert {s["phase"] for s in states.values()}<={"loading","playing"}
                for r in SEATS:verify_packet(states[r],sid,r)
                if observe:
                    for r in SEATS:observe("entrance",sid,r,states[r],g.media)
                if sid=="E10.S01":
                    matrix["working"]=[q.get("variant") for q in states["denis"]["scene"]["shots"] if q["atMs"]==26000]
                    matrix["reserve"]=g.s["world"]["flags"].get("reserve.verified",False)
                if sid=="E10.S02":
                    matrix["deployment"]=[q.get("variant") for q in states["vera"]["scene"]["shots"] if q["atMs"]==0]
                if sid=="E05.S02":
                    matrix["coverReply"]=[q.get("lineId") for q in states["vera"]["scene"]["cues"] if q.get("speaker")=="archivist" and q["atMs"]==13000]
                count["scenes"]+=1;count["perspectives"]+=2
                rev=states["denis"]["sceneRev"]
                actual={r:states[r]["self"]["character"] for r in SEATS}
                if actual!=last_actors:
                    count["roleSwitches"]+=1;resume_all()
                    restored=both()
                    assert all(restored[r]["self"]["character"]==actual[r] for r in SEATS)
                last_actors=actual
                cs={r:{c["id"] for c in states[r]["scene"]["cues"]} for r in SEATS}
                count["privateCuePairs"]+=int(bool(cs["denis"]^cs["vera"]))
                for r in SEATS:
                    if states[r]["self"]["needsLoad"]:p[r].act("loaded",rev=rev)
                if sid in {"E07.S01","E08.S05"}:
                    # Reopening an archive may reissue tickets but never changes
                    # the witnessed take, its private projection or event counts.
                    before_store=json.dumps(g.s["world"],sort_keys=True)
                    resume_all(); repeated=both()
                    assert json.dumps(g.s["world"],sort_keys=True)==before_store
                    for r in SEATS:
                        audit.view(camp,sid,r,repeated[r])
                old_ticket=old_readable(p[switched[0]],states[switched[0]]["scene"]) if switched else None
                dur=camp.scenes[sid]["durationMs"]
                if take:=camp.scenes[sid].get("take"):
                    count["takeEditMs"][take["id"]]=count["takeEditMs"].get(take["id"],0)+dur
                # These are virtual frame stamps, not a visual pass. They test
                # protocol order with the same renderer-aware tail barrier.
                pos=0
                both(f"/api/state?rev={rev}&playedMs=0")
                while pos<dur:
                    step=min(2100,dur-pos);now[0]+=step;pos+=step
                    target=f"/api/state?rev={rev}&playedMs={pos}"
                    if pos==dur and switched and not camp.scenes[sid].get("decision"):
                        lost=switched[0];other=next(r for r in SEATS if r!=lost)
                        p[other].request(target);drop_response(p[lost],target)
                        transfer_boundary(sid,next_sid,lost,old_ticket)
                    else:both(target)
                if not (dec:=camp.scenes[sid].get("decision")):continue
                key=dec["key"];want=expected.choices[key]
                if key in anchors:payoff_reload(key,"before",sid)
                if key=="E09.C03":
                    q=both();outside=g.s["world"]["flags"]["outside"]
                    matrix["two"]="TWO" in [o["id"] for o in q[outside]["decision"]["options"]]
                    inside=next(r for r in SEATS if r!=outside)
                    assert all(o["id"]!="TWO" for o in q[inside]["decision"]["options"])
                if key=="E09.C02":
                    who=g.s["world"]["flags"]["inside"];q=both()
                    assert q[next(r for r in SEATS if r!=who)]["decision"] is None
                    matrix["firstRole"]=who
                    matrix["signalOptions"]=[o["id"] for o in q[who]["decision"]["options"] if o["id"].startswith("S")]

                if ordered_transport:
                    # Only currently enabled clients advertise this capability; the
                    # staged ACK below is a transport assertion, never a listening review.
                    before_choice=both("/api/state?relay=1")
                    assert all("relay" not in before_choice[r]["self"] for r in SEATS)
                count["decisions"]+=1
                first="vera" if dec.get("order")=="veraFirst" else "denis"
                if switched and dec.get("order","parallel")=="parallel":
                    first=next(r for r in SEATS if r!=switched[0])
                second="denis" if first=="vera" else "vera"
                # Give each choice its explicit virtual discussion period. Never
                # add this to measured wall-clock QA; it is a separate estimate.
                remaining=choice_ms
                while remaining:
                    step=min(2100,remaining);remaining-=step;now[0]+=step;both()
                packet=p[first].state()
                opt=packet["decision"]
                assert opt["key"]==key and want[first] in {v["id"] for v in opt["options"]}
                p[first].act("choice",rev=rev,key=key,option=want[first])
                p[first].act("choice",rev=rev,key=key,option=want[first]);count["retries"]+=1
                # Reconstruct the controller from disk after a sealed first
                # answer, without replacing the two browser cookie identities.
                if count["decisions"]%4==1:resume_all()
                packet=p[second].state();assert packet["partner"]["submitted"] is True
                if observe:
                    observe("firstSealed",sid,first,p[first].state(),g.media)
                    observe("firstSealed",sid,second,packet,g.media)
                opt=packet["decision"]
                assert opt["key"]==key and want[second] in {v["id"] for v in opt["options"]}
                if opt.get("relay"):
                    count["relayCues"]+=1
                    if ordered_transport:
                        assert dec.get("order")!="parallel" and before_choice[second]["decision"] is None
                        mine=p[first].state()["self"]
                        own,other=mine["relay"],opt["relay"]
                        assert own["lineId"]==other["lineId"] and own["url"]!=other["url"],(key,"seat-specific relay")
                        assert own["text"]==other["text"] and "lineId" not in opt["options"][0]
                        assert all(audio_prefix(p[who],c["url"]) and head(p[not_who],c["url"])==404
                                   for who,not_who,c in ((first,second,own),(second,first,other)) )
                        assert mine["relayNeedsAck"] and opt["waitPeerAudio"],key
                        held=p[second].request("/api/action",{"type":"choice","rev":rev,"key":key,"option":want[second]},expected=409)
                        assert held["error"]=="peer_audio"
                        p[first].act("relay_done",rev=rev,key=key);p[first].act("relay_done",rev=rev,key=key)
                        ready=p[second].state()["decision"]
                        assert not ready.get("waitPeerAudio") and ready["relay"]["lineId"]==other["lineId"]
                        assert "relay" not in p[first].state()["self"]
                        assert p[second].state()["self"]["submitted"] is False
                        if key=="E09.C02":matrix["sentLine"]=own["lineId"]
                        count["orderedRelayReceipts"]=count.get("orderedRelayReceipts",0)+1
                elif ordered_transport:assert "relay" not in p[first].state()["self"]
                if switched:
                    lost=switched[0]
                    if lost==first:
                        p[first].http.close()
                        p[second].act("choice",rev=rev,key=key,option=want[second])
                    else:
                        drop_response(p[second],"/api/action",{"type":"choice","rev":rev,"key":key,"option":want[second]})
                    transfer_boundary(sid,next_sid,lost,old_ticket)
                else:p[second].act("choice",rev=rev,key=key,option=want[second])
                p[first].act("choice",rev=rev,key=key,option=want[first]);count["retries"]+=1
                assert len(g.s["world"]["history"])==count["decisions"]
            if anchors:
                required={(anchor,edge) for anchor in anchors
                          for edge in (("witness",) if anchor in camp.scenes else ("before","after"))}
                assert verified==required,("payoff checkpoint never exercised",sorted(required-verified))
                count["verifiedPayoffReopens"]=len(verified)
            end=both()
            assert all(s["phase"]=="finished" for s in end.values())
            if observe:
                for r in SEATS:observe("ended","FIN",r,end[r],g.media)
            assert g.s["world"]["flags"]==expected.flag
            assert g.s["world"]["actors"]==expected.actor
            assert all(g.s["world"]["status"][k]==expected.status.get(k,"healthy") for k in g.s["world"]["status"])
            assert set(g.s["world"]["events"])==set(expected.events)
            assert all({k:v for k,v in g.s["world"]["events"][i].items() if k!="acting"}
                       =={k:v for k,v in e.items() if k!="id"} for i,e in expected.events.items())
            assert {k:h["answers"] for k,h in g.s["world"]["history"].items()}==expected.choices
            assert g.s["world"]["visited"]==sequence
            assert fingerprint(root)==digest, "Campaign changed during this run; rerun an immutable revision."
            for seat in SEATS:
                assert end[seat]["statistics"]==metric(expected,seat,audit.decision_actors),(seat,"terminal credit reconciliation")
                if expected.actor[seat]!=seat and any(x.startswith("E10.") for x in sequence):
                    assert end[seat]["statistics"]["afterTransferDecisions"]>=2,(seat,"successor needs two choices")
            for k in ("ramp.result","dark.nina","dark.timur","signal","signal.recognised","cover.pair","cover.tone"):
                if k in g.s["world"]["flags"]:matrix[k]=g.s["world"]["flags"][k]
            count.update(matrixEvidence=matrix,uniformProjectionMatches=len(audit.outfits),witnessedUniformTiers=sorted(audit.seen_tiers),
                         archiveClipsMatchedToOwnRecordedTime=len(audit.matched_own_take),archiveViewsChecked=len(audit.archive_views),stagedCreditCardsChecked=len(audit.credits_cards),
                         earnedCitationsChecked=len(audit.nicknames),endingActors=dict(expected.actor),
                         endingCode=g.s["world"]["flags"].get("ending"),
                         trainingClipsMatchedToOwnHistory=len(audit.matched_training),
                         archiveClipsMatchedToPartnerRecordedTime=len(audit.matched_take),
                         ownerScopedRowsMatched=len(audit.character_private),suppressedDeadLiveLines=len(audit.dead_filtered),
                         terminalCreditSheets=2, successorChoices=end["denis"]["statistics"]["afterTransferDecisions"]+
                         end["vera"]["statistics"]["afterTransferDecisions"])
            runtime=dict(g.s["metrics"])
            # Reopen the result and retry an already sealed answer; neither it
            # nor the archive/form UI can change the recorded outcome. A new
            # run requires both votes, and must reset all actor/world state.
            sealed=json.dumps(g.s["world"],sort_keys=True)
            saved=SaveStore(Path(tmp)).load()
            assert json.dumps(saved["world"],sort_keys=True)==sealed
            if g.s["world"]["history"]:
                chosen,hist=next(iter(g.s["world"]["history"].items()))
                for r in SEATS:
                    p[r].act("choice",rev=hist["sceneRev"],key=chosen,option=hist["answers"][r])
                    no=p[r].request("/api/action",{"type":"choice","rev":hist["sceneRev"],"key":chosen,
                                                  "option":"unavailable"},expected=409)
                    assert "error" in no
            assert json.dumps(g.s["world"],sort_keys=True)==sealed
            one=p[SEATS[0]].act("new_campaign");assert one["phase"]=="finished"
            assert json.dumps(g.s["world"],sort_keys=True)==sealed
            fresh=p[SEATS[1]].act("new_campaign")
            cleared=SaveStore(Path(tmp)).load()["world"]
            assert fresh["phase"]=="lobby" and all(cleared["actors"][r]==r for r in SEATS)
            assert all(not cleared[k] for k in ("history","events","visited"))
            assert cleared["flags"] == ({} if extended_cut else {"edition.standard50": True})
            assert all(not v for v in cleared["knowledge"].values())
            count["confirmedCleanNewCampaign"]=True
            if wire_media:
                count["authorizedAudioPrefixesAndForeignDenials"]=len(wire_checked)
                count["missingOrMalformedAudioPrefixes"]=len(wire_missing)
            count["missingProjectedLines"]=len(count["missingProjectedLines"])
            sampled=sorted(v for peer in p.values() for v in peer.rtts)
            return {**count,"checks":"transport+state vs independent oracle","acceptedScenes":0,
                    "dataFingerprint":digest,"virtualCinemaMs":runtime["cinemaMs"],
                    "virtualDecisionMs":runtime["choiceMs"],
                    "localPollMedianMs":round(statistics.median(sampled),2),
                    "localPollP95Ms":round(sampled[min(len(sampled)-1,round(len(sampled)*.95))],2)}
        finally:
            for peer in p.values():peer.http.close()
            server.shutdown();server.server_close();thread.join(2)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path,default=SRC)
    group=parser.add_mutually_exclusive_group()
    group.add_argument("--route",type=Path,help="JSON map choice ID to per-seat option IDs")
    group.add_argument("--transfer-case",choices=("field","reserve","dispatch"),help="Reproducible role transfer and checkpoint audit")
    group.add_argument("--ending-case",choices=tuple("ABCD"),help="Reconcile a complete outcome against both personalized credit projections")
    parser.add_argument("--extended-cut",action="store_true",help="Include the five retained extended-only cuts")
    parser.add_argument("--discussion-ms",type=int,default=15000)
    parser.add_argument("--wire-media",action="store_true",help="Fetch 16 true audio bytes per authorized cue and deny the other role's ticket")
    args=parser.parse_args()
    if not 0<=args.discussion_ms<=300000:parser.error("--discussion-ms out of bounds")
    route=json.loads(args.route.read_text(encoding="utf-8-sig")) if args.route else {}
    if args.transfer_case:
        route=json.loads(Path(__file__).with_name("transfer_cases.json").read_text(encoding="utf-8"))[args.transfer_case]
    if args.ending_case:
        route=json.loads(Path(__file__).with_name("ending_cases.json").read_text(encoding="utf-8"))[args.ending_case]
    result=run(args.root,route,args.discussion_ms,args.wire_media,extended_cut=args.extended_cut)
    if args.ending_case:
        assert result["endingCode"]==args.ending_case, "published route did not reach its target ending"
        assert result["stagedCreditCardsChecked"]==8 and result["earnedCitationsChecked"]==2
    if args.transfer_case:
        assert result["wireDropsAtReassignment"]==result["shippingCheckpointReopens"]==1, "transfer not actually exercised"
        wanted={"field":{"denis":"timur","vera":"vera"},"reserve":{"denis":"denis","vera":"asya"},
                "dispatch":{"denis":"denis","vera":"lida"}}[args.transfer_case]
        assert result["endingActors"]==wanted, "published route no longer reached its designated replacement"
    print(json.dumps(result,ensure_ascii=False,sort_keys=True))
