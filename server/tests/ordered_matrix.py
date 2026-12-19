"""Nine actual two-user host sessions, without exposing choices or author data to either user.

The HTTP clients use virtual film time and simulated audio receipt notifications. Real
media ranges and each other role's rejection are checked; no visual/auditory QA implied.
"""
from collections import Counter
import argparse
import itertools
import json
from pathlib import Path
from route_probe import SEATS, run


def cases():
    early = list(itertools.product((1,2,3),SEATS))
    early += [(1,"denis"),(2,"vera"),(3,"denis")]
    for index,(d,v) in enumerate(itertools.product((1,2,3),repeat=2)):
        signal,inside=early[index];outside=SEATS[1-SEATS.index(inside)]
        selected=("S"+str(signal),"READ") if index<6 else (("P","READ"),("W","LITERAL"),("P","ASK"))[index-6]
        route={"E01.C03":{"denis":"D"+str(signal),"vera":"OK"},
               "E05.C01":{"denis":f"D{d}","vera":f"V{v}"},
               "E09.C01":{"denis":"D1" if inside=="denis" else "D2","vera":"V1" if inside=="denis" else "V2"},
               "E09.C02":{inside:selected[0],outside:selected[1]}}
        yield f"{d}{v}",signal,inside,index<6,route


def check(root):
    pairs,tones,actual_receipts=set(),Counter(),0
    ordinary,spoken,signal_replies=set(),set(),set()
    for pair,signal,inside,expected_sent,route in cases():
        result=run(root,route,choice_ms=0,ordered_transport=True)
        assert not result["acceptedScenes"]
        v=result["matrixEvidence"]; assert v["cover.pair"]==pair and len(v["coverReply"])==1
        pairs.add((pair,v["coverReply"][0]));tones[v["cover.tone"]]+=1
        assert v["firstRole"]==inside and v["signal"]==signal and v["signalOptions"]==[f"S{signal}"]
        assert bool(v.get("signal.recognised"))==expected_sent
        actor_answer=route["E09.C02"][inside]
        if expected_sent:spoken.add((actor_answer,inside))
        else:ordinary.add((actor_answer,inside,route["E09.C02"][SEATS[1-SEATS.index(inside)]]))
        signal_replies.add((actor_answer,inside,v["sentLine"]))
        assert result["orderedRelayReceipts"]==result["relayCues"] and result["relayCues"]>=2
        actual_receipts+=result["orderedRelayReceipts"]
    assert len({reply for pair,reply in pairs})==len({pair for pair,reply in pairs})==9
    assert tones=={"clean":3,"improv":3,"suspect":3}
    assert len(spoken)==6 and len(ordinary)==3
    # The same sentence is spoken by different actors depending on the genuinely
    # selected side, so audio assets are keyed by both line choice and speaker.
    assert len({q for q,seat,line in signal_replies})==5
    assert len({line for q,seat,line in signal_replies})==len({(q,seat) for q,seat,line in signal_replies})
    assert len({line for q,seat,line in signal_replies if q.startswith("S")})==6
    return {"actualHttpPaths":9,"uniqueLegendResponses":9,"orderedSignalSeatPairs":6,
            "withoutCodeUnrecognised":3,"verifiedSimulatedRelayReceiptGates":actual_receipts,
            "acceptedScenes":0}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--root",type=Path,required=True)
    print(json.dumps(check(p.parse_args().root.resolve()),sort_keys=True))
