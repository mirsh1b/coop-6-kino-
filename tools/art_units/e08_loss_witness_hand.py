"""One brief empty-hand response from the living adult witness.
No new prop, action state, dialogue, weapon or branch. Weight is zero across
both take boundaries; the other hand remains on its original cloth fragment.
"""
import json
from pathlib import Path
from copy import deepcopy
from e04_reels import at
from e08_court_reels import spin
from e05_s04_transfer_open import hands
from e08_take_middle_wound import rnd

# Hand rises beside the body, folds inward slightly and returns to idle.
BEATS=[(90,-.23,-.025,.81,0),(108.8,-.23,-.025,.81,0),
       (109.5,-.29,-.13,1.00,.40),(110.4,-.36,-.22,1.19,.92),
       (111.4,-.36,-.30,1.32,1),(112.3,-.34,-.28,1.25,1),
       (112.9,-.35,-.24,1.20,.95),(113.8,-.32,-.17,1.05,.65),
       (115.0,-.24,-.04,.82,0),(135,-.24,-.04,.82,0)]

def apply(raw):
    q=deepcopy(raw)
    a=q['actors']['denis'];assert 'r' not in a['hands']
    rows=[]
    for t,u,v,z,w in BEATS:
        x,y,yaw=at(a['root'],t)
        xx,yy=spin(x,y,yaw,u,v)
        rows.append(rnd((t,xx,yy,z,w,0)))
    hands(a,'r',rows)
    return q

def emit(root):
    root=Path(root)
    for p in sorted((root/'assets/visual/clips').glob('e08_t01_[mkrv]_3[swl]l.json')):
        q=apply(json.loads(p.read_bytes()))
        p.write_text(json.dumps(q,separators=(',',':'),ensure_ascii=False)+'\n')

if __name__=='__main__':
    import sys
    emit(sys.argv[1])
