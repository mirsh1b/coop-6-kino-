"""Audit whether an unreciprocated choice is distinguishable to the uninvolved peer.

Uses actual retail HTTP, two cookies, all later cuts and credit cards. Relative asset
identities are compared privately in QA so randomized ticket strings cannot hide a
different file. No account data, lines or votes are exported in the resulting report.
"""
import argparse
import hashlib
import json
from pathlib import Path
from route_probe import SEATS,run


def digest_view(packet,role,media):
    def canonical(x):
        if isinstance(x,str) and x.startswith('/media/'):
            # Tests the actual payload's per-seat media capability. A missing
            # or incorrectly issued capability is a failure, never an empty asset.
            assert role in media.by_seat and x[7:] in media.by_seat[role][2]
            return ['authorized-object',media.by_seat[role][2][x[7:]]]
        if isinstance(x,list):return [canonical(i) for i in x]
        if isinstance(x,dict):return {k:canonical(v) for k,v in x.items()
            if k not in ('serverTimeMs','sceneTag','modelKey','liteKey','photoKey','clipKey')}
        return x
    # Compare everything beyond non-content wall time, process-local opaque
    # cache tags and authentication-specific cache keys: includes owner, peer,
    # option labels, inserts, ordered lines, take state, and final statistics.
    return hashlib.sha256(json.dumps(canonical(packet),ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).digest()


def run_case(root,d,v):
    seen=False;traces={role:{} for role in SEATS}
    def observe(stage,sid,role,packet,media):
        nonlocal seen
        if sid=='E03.S04':seen=True
        if seen:traces[role][sid,stage]=digest_view(packet,role,media)
    result=run(root,{'E03.C04':{'denis':d,'vera':v}},choice_ms=0,observe=observe)
    assert result['endingCode'] and result['stagedCreditCardsChecked']==8 and not result['acceptedScenes']
    return traces


def compare(x,y):
    assert set(x)==set(y) and ('FIN','ended') in x
    mismatches=[k for k in x if x[k]!=y[k]]
    assert not mismatches,('unexpected unilateral projection difference',mismatches[:4])
    return len(x)


def check(root):
    neutral=run_case(root,'D2','V2')
    d_only=run_case(root,'D1','V2');v_only=run_case(root,'D2','V1');mutual=run_case(root,'D1','V1')
    checked=compare(neutral['vera'],d_only['vera'])+compare(neutral['denis'],v_only['denis'])
    for role in SEATS:
        assert mutual[role]['E03.S05','entrance']!=neutral[role]['E03.S05','entrance']
        # Includes an in-film card and the separate terminal statistical receipt.
        assert ('E10.S08','entrance') in neutral[role]
    return {"actualHttpPaths":4,"twoUnreciprocatedRepliesHiddenFromPartner":True,
            "comparedCompleteRolePacketsThroughCredits":checked,"mutualPresentationChanges":2,"acceptedScenes":0}

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--root',required=True,type=Path)
    print(json.dumps(check(a.parse_args().root.resolve()),sort_keys=True))
