"""Use the published full-choice recipes, not hidden runtime controls, to audit K1–K5."""
from pathlib import Path
import argparse
import csv
import json
from route_probe import run


def check(root,recipes):
    observed,actual={},{}
    with (root/"story/production/long-chains.tsv").open(encoding="utf-8",newline="") as f:
        payoffs={row["id"].lower():row["payoff"].split(",") for row in csv.DictReader(f,delimiter="\t")}
    assert set(payoffs)=={f"k{i}" for i in range(1,6)}
    for file in sorted(recipes.glob("*.json")):
        route=json.loads(file.read_text(encoding="utf-8-sig"))
        actual[file.stem]=route
        observed[file.stem]=run(root,route,payoff_anchors=payoffs.get(file.stem[:-1],()))
    assert len(observed)==17
    for name in "ABCD":assert observed[name.lower()]["endingCode"]==name
    for name,actor in (("h1","timur"),("h2","asya"),("h3","lida")):
        result=observed[name]
        assert result["endingActors"]["denis"]==actor and result["successorChoices"]>=2
        assert result["shippingCheckpointReopens"]==result["wireDropsAtReassignment"]==1
    for i in range(1,6):
        keys=[f"k{i}{s}" for s in "ab"];x,y=[actual[k] for k in keys]
        assert set(x)==set(y)
        assert sum(x[k][r]!=y[k][r] for k in x for r in ("denis","vera"))==1
        a,b=[observed[k]["matrixEvidence"] for k in keys]
        if i==1:assert (a["ramp.result"],b["ramp.result"])==("safe","loss")
        if i==2:assert (a["two"],b["two"])==(True,False) and a["working"]!=b["working"]
        if i==3:assert (a["dark.nina"],b["dark.nina"])==("safe","loss")
        if i==4:assert (a["dark.timur"],b["dark.timur"])==("wound","loss")
        if i==5:assert (a["reserve"],b["reserve"])==(True,False) and (a["deployment"],b["deployment"])==(["R"],["P"])
    return {"actualHttpPaths":len(observed),"fullEndingCodes":4,"differentSuccessors":3,
            "earlySingleAnswerPairsWithVerifiedLateEffects":5,"sourceFingerprints":sorted({v["dataFingerprint"] for v in observed.values()}),
            "verifiedLatePayoffReopens":sum(v.get("verifiedPayoffReopens",0) for v in observed.values()),
            "comparedPresentationPackets":sum(v["perspectives"] for v in observed.values()),
            "acceptedScenes":0}
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--root",type=Path,required=True)
    p.add_argument("--recipes",type=Path,required=True);a=p.parse_args()
    print(json.dumps(check(a.root.resolve(),a.recipes.resolve()),sort_keys=True))
