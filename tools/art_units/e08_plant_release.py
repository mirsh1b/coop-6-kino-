"""Author the nearby second E08 release from measured feet, not root-key resets.

All poses use the existing world/local hand tracks and palm-locked grip. The
protected object path, the still tableau and every camera/root remain exact.
"""
import json
from pathlib import Path
from math import hypot,sin,cos,radians,tanh
from e04_reels import at

ROOT=Path(__file__).resolve().parents[2]
MODES=('Nsafe_Tpre','Nwound_Tpre','Nloss_Tpre')


def linear(rows,t):
    if t<=rows[0][0]:return rows[0][1:]
    for lo,hi in zip(rows,rows[1:]):
        if t<=hi[0] and hi[0]>lo[0]:
            f=(t-lo[0])/(hi[0]-lo[0])
            return [x+(y-x)*f for x,y in zip(lo[1:],hi[1:])]
    return rows[-1][1:]


def stepping(actor,t):
    def speed(k):
        lo,hi=[linear(actor['feet'][k],t+sign*.075)for sign in (-1,1)]
        return hypot(hi[0]-lo[0],hi[1]-lo[1],(hi[2]-lo[2])*.35)
    return tanh((speed('r')-speed('l'))*12)


def arm_mark(actor,side,height,t):
    s=1 if side=='l'else-1
    return (s*.232,-(.075+s*.081*stepping(actor,t)),height*.465+.009*sin(t*.73+4.7+(side=='r')))


def world_palm_mark(actor,t,height):
    x,y,a=at(actor['root'],t);phi=radians(a);u,v,h=arm_mark(actor,'l',height,t)
    g=linear(actor['elevation'],t)[0] if actor.get('elevation') else 0
    return x+u*cos(phi)-v*sin(phi),y+u*sin(phi)+v*cos(phi),h+g


def secs(lo,hi):
    return sorted({lo,hi,*[i/20 for i in range(round(lo*20),round(hi*20)+1)]})


def free_arm(actor,side,height,window):
    start,begin,end,finish=window
    keys=[]; wt=[[start,0],[begin,1],[end,1],[finish,0]]
    for t in secs(start,finish):
        keys.append([round(x,6)for x in (t,*arm_mark(actor,side,height,t),at(wt,t)[0])])
    patch={'space':'local','keys':keys}
    assert actor.get('hands',{}).get(side,patch)==patch, 'do not override a measured contact track'
    actor.setdefault('hands',{})[side]=patch


def release_left(actor,wounded):
    h=actor['hands']['l'];k=h['keys'];g=h['grip'];start=57.6;finish=58.60 if wounded else 60.85
    assert h['space']=='world' and h['pad']=='palm_locked'
    open0,close0=linear(k,start),linear(k,finish)
    assert open0[-1]==1 and close0[-1]<.09
    travel=[[57.6,0],[57.83,.24],[58.05,.60],[58.26,.91],[58.42,1],[finish,1]]
    blend=[[57.6,1],[58.37 if wounded else 60.13,1],[finish,0]]
    span=[];loose=[]
    samples=sorted({start,finish,*[i/12 for i in range(round(start*12),round(finish*12)+1)if start<i/12<finish]})
    for t in samples:
        alpha=at(travel,t)[0]
        dest=world_palm_mark(actor,t,1.74)
        goal=[a+(b-a)*alpha for a,b in zip(open0[:3],dest)]
        take=at(blend,t)[0]
        # At the precise join resume the former field values, including the
        # differently directed wounded follow-up reach. No later touch is reauthored.
        if take<1:
            clearance=linear(k,t)
            goal=[a+(b-a)*(1-take)for a,b in zip(goal,clearance)]
            take=clearance[-1]+(1-clearance[-1])*take
        span.append([round(x,6)for x in (t,*goal,take)])
        fold=linear(g,start)[0]
        closure=at([[start,fold],[57.94,.27],[58.23,.10],[58.38,.05],[finish,linear(g,finish)[0]]],t)[0]
        loose.append([round(t,6),round(closure,6)])
    h['keys']=[x for x in k if x[0]<start]+span+[x for x in k if x[0]>finish]
    h['grip']=[x for x in g if x[0]<start]+loose+[x for x in g if x[0]>finish]
    assert len(h['keys'])<=192 and len(h['grip'])<=192


def plant_release(raw,mode):
    row=raw['actors']
    if mode!='Nloss_Tpre':
        release_left(row['nina'],mode=='Nwound_Tpre')
        if mode=='Nsafe_Tpre':
            free_arm(row['nina'],'r',1.74,(56.20,57.65,59.15,59.83))
    free_arm(row['asya'],'l',1.68,(58.52,59.56,60.89,61.64))


if __name__=='__main__':
    import sys
    root=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT
    book=json.loads((root/'art/catalog.json').read_bytes())['shots']
    for camera in 'MRKV':
        for mode in MODES:
            p=root/book['E08.T01.'+camera]['performances'][mode]['clip']
            raw=json.loads(p.read_bytes())
            assert (raw['clock'],raw['duration'])==('take',135)
            plant_release(raw,mode)
            p.write_text(json.dumps(raw,ensure_ascii=False,allow_nan=False,separators=(',',':'))+'\n')
