"""E08 handover: one carrying hand, one quiet free arm.
The designated right palm, the paper, the receiver and both viewpoints remain
untouched. This generator also updates existing alternate cuts in place without
re-exporting optics or the shared physical set.
"""
import json
from pathlib import Path
from math import cos,sin,radians
from e04_reels import at
from e08_plant_release import plant_release

ROOT=Path(__file__).resolve().parents[2]
START,END=51.75,66.0
MODES=('Nsafe_Tpre','Nwound_Tpre','Nloss_Tpre')


def linear(rows,t):
    if t<=rows[0][0]:return rows[0][1:]
    for lo,hi in zip(rows,rows[1:]):
        if t<=hi[0] and hi[0]>lo[0]:
            f=(t-lo[0])/(hi[0]-lo[0])
            return [x+(y-x)*f for x,y in zip(lo[1:],hi[1:])]
    return rows[-1][1:]


def steer(actor):
    """Match the exact authored entry and exit, keep old outside still frames."""
    track=actor['hands']['l']
    assert track['space']=='world' and track['keys'][0][0]<=START<END<=track['keys'][-1][0]
    k,g=track['keys'],track['grip']
    oldk=[(START,*linear(k,START)),(END,*linear(k,END))]
    oldg=[(START,*linear(g,START)),(END,*linear(g,END))]
    samples=[START]+[round(52+i/8,6)for i in range(112)]+[END]
    keys=[];grips=[]
    for t in samples:
        x,y,yaw=at(actor['root'],t)
        z=linear(actor['elevation'],t)[0] if actor.get('elevation') else 0
        angle=radians(yaw)
        # Retract the free arm before the other palm engages the transferred prop.
        # Lower it by the hip, then let it return to the next existing gesture.
        u,v,h,force=at([[START,.182,-.14,.92,.6],[53,.200,-.101,.874,.76],
                       [54.6,.234,-.048,.818,.87],[57,.231,-.059,.827,.88],
                       [59.3,.235,-.053,.827,.88],[61.5,.240,-.077,.854,.86],
                       [63.6,.228,-.096,.900,.76],[END,.197,-.140,.966,.55]],t)
        dx=x+u*cos(angle)-v*sin(angle)
        dy=y+u*sin(angle)+v*cos(angle)
        base=at(oldk,t);mix=at([[START,0],[53.5,1],[63.5,1],[END,0]],t)[0]
        new=[v+(n-v)*mix for v,n in zip(base,(dx,dy,z+h,force))]
        keys.append([round(q,6) for q in (t,*new)])
        fold=at(oldg,t)[0];grips.append([round(t,6),round(fold+(.055-fold)*mix,6)])
    track['keys']=[x for x in k if x[0]<START]+keys+[x for x in k if x[0]>END]
    track['grip']=[x for x in g if x[0]<START]+grips+[x for x in g if x[0]>END]
    assert len(track['keys'])<=192

def unwrap_page(rows):
    # The paper's measured yaw chooses the short transition from hand to hand.
    # Absolute keyed orientations stay exactly equivalent, but the +/-720
    # representation change must not create two interpolated revolutions.
    previous=None
    for row in rows:
        a=row[6]
        if previous is not None:
            row[6]=round(a+360*round((previous-a)/360),6)
        previous=row[6]


def produce(root=ROOT):
    root=Path(root)
    book=json.loads((root/'art/catalog.json').read_bytes())['shots']
    for camera in 'MRKV':
        for mode in MODES:
            path=root/book['E08.T01.'+camera]['performances'][mode]['clip']
            raw=json.loads(path.read_bytes())
            assert (raw['clock'],raw['duration'])==('take',135)
            steer(raw['actors']['adultb'])
            plant_release(raw,mode)
            if mode!='Nloss_Tpre':unwrap_page(raw['props']['night_nina_page']['transform'])
            path.write_text(json.dumps(raw,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n')


if __name__=='__main__':produce()
