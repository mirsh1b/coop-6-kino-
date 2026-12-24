"""Public fictional accident response, only terminal (90–135 s) Tloss plates.

Preserve the actual held lens, the frozen wearer, the earlier footage, branch
clock and props; open the near-field action and the living observer's reaction.
"""
import json
from pathlib import Path
from copy import deepcopy
from e04_reels import at
from e08_take_middle_wound import rnd

# Broad near-field reaction in the same one-take. No new cut or detached camera.
NEAR=[(97.45,0),(98.2,.72),(99.5,1),(102.8,.85),(105,.40),(108,0),(135,0)]
EAST=[(99.45,0),(101.5,.75),(104.4,1),(109.4,1),(112.3,.80),(116.2,.3),(119,0),(135,0)]
WEST=[(102.0,0),(105.4,.70),(109.5,1),(113.8,1),(116.4,.55),(119.5,0),(135,0)]
# Brief startled look and a measured recovery. Only a living witness is animated.
REACTION=[(99.45,0,0,0),(100.38,-6,9,2),(101.12,-4,18,3),(102.34,9,23,2),
          (103.65,11,26,1),(106.1,10,19,1),(109.5,7,14,1),(112.3,9,17,0),
          (115.0,5,9,0),(118,0,0,0)]

def apply(raw,mount,nstat):
    q=deepcopy(raw)
    neck=q['actors']['vera']['neck'];times=sorted({x[0] for x in neck+REACTION})
    q['actors']['vera']['neck']=[rnd((t,*[x+y for x,y in zip(at(neck,t),at(REACTION,t))]))
        if 99.45<t<118 else next((r for r in neck if r[0]==t),rnd((t,*at(neck,t)))) for t in times]
    rows=[]
    for row in q['camera']:
        t,x,y,z,tx,ty,tz,f=row
        if mount=='K' and 97.45<t<108:
            w=at(NEAR,t)[0]
            # Widen rather than crop a moving adult at arm's length.
            tz-=.075*w;f*=1-.28*w
        elif mount=='R' and nstat=='safe' and 99.45<t<119:
            w=at(EAST,t)[0]
            # A nearby living witness is readable when the west sightline is
            # blocked by a foreground participant. Follow the open way afterwards.
            vx,vy,_=at(q['actors']['vera']['root'],t)
            focus=at([(99.45,vx,vy,1.31),(102.9,1.40,3.54,1.28),
                      (107.5,1.36,3.67,1.25),(111,-1.80,3.12,.62),
                      (114,-1.80,3.20,.52),(119,-1.25,4.35,1.25)],t)
            tx,ty,tz=[o+(g-o)*w for o,g in zip((tx,ty,tz),focus)]
            f*=1-.24*w
        elif mount=='V' and nstat=='safe' and 102<t<119.5:
            w=at(WEST,t)[0]
            # From the east, read the shared aftermath without moving the lens
            # off its own wearer or replacing the east-side conditional event.
            tx,ty,tz=[o+(g-o)*w for o,g in zip((tx,ty,tz),(-2.01,3.77,.68))]
            f*=1-.25*w
        else:
            rows.append(row);continue
        rows.append(rnd((t,x,y,z,tx,ty,tz,f)))
    q['camera']=rows
    return q

def emit(root):
    root=Path(root)
    for n,code in [('safe','s'),('wound','w'),('loss','l')]:
        for m in 'MKR V'.replace(' ',''):
            p=root/f'assets/visual/clips/e08_t01_{m.lower()}_3{code}l.json'
            q=apply(json.loads(p.read_bytes()),m,n)
            p.write_text(json.dumps(q,separators=(',',':'),ensure_ascii=False)+'\n')

if __name__=='__main__':
    import sys
    emit(Path(sys.argv[1]).resolve())
