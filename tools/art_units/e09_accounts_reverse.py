"""E09.S02V: the two people exchange work stations, not faces or seats.

The opening starts each person in their actual preceding planted pose. Two
separate walking lanes converge on the established interior and exterior
marks. The next 32 seconds retain the department's existing prop performance.
Private evidence is still on the exterior screen only.
"""
import argparse
from copy import deepcopy
import json
from math import hypot, sin, pi
from pathlib import Path
from e04_balance import bake
from e04_reels import at
from merge_unit import write as merge

ROOT = Path(__file__).resolve().parents[2]
PARTS = {"open": (1, 2), "middle": (3, 4), "exit": (5, 6)}
LEADS = ("denis", "vera")
# Clear paths between the existing two reception stations, all in metres.
ROUTES = {
    "denis": [(0,-1.41,.24,137),(1.2,-1.27,.45,106),(2.8,-.52,.62,94),
              (4.8,.60,.59,87),(6.9,1.93,.48,85),(9.0,3.10,.40,75),
              (10.4,3.67,.38,45),(11.8,3.97,.30,-10),(15,4.02,.29,5)],
    "vera": [(0,1.41,.31,-139),(1.3,1.23,.04,-105),(2.8,1.20,-.41,6),
             (4.6,1.68,-.70,71),(6.6,2.25,-.91,52),(8.2,2.43,-1.14,20),
             (10.2,2.62,-1.47,12),(12.2,2.74,-2.17,29),(15,3.05,-2.39,65)],
}
def read(p): return json.loads(p.read_bytes())
def dump(p,v): p.write_text(json.dumps(v,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n',encoding='utf-8')
def ease(q): q=max(0.,min(1.,q));return q*q*(3-2*q)
def blend(a,b,f):return [round(x+(y-x)*f,6)for x,y in zip(a,b)]
def handoff(a,old,role):
    # Re-bake footprints in the actor's own lane, beginning at the two real
    # last plants. Recover the exact outgoing marks one settling foot at a
    # time during the final 1.65 s; never translate two planted feet together.
    wanted=deepcopy(a.pop('feet'));a['root']=[list(q) for q in ROUTES[role]]
    bake(a,15,{side:rows[-1][1:] for side,rows in old['feet'].items()})
    for side,lo,hi in [('l',13.35,14.05),('r',14.15,14.85)]:
        path=a['feet'][side];p0=at(path,lo);end=wanted[side][-1][1:]
        path[:]=[p for p in path if p[0]<lo]+[[lo,*p0]]
        for k in range(1,9):
            f=k/8.;q=blend(p0,end,ease(f));q[2]+=round(min(.055,hypot(end[0]-p0[0],end[1]-p0[1])*.35)*sin(f*pi),6)
            path.append([round(lo+(hi-lo)*f,6),*q])
        path.append([15,*end])
    for key in ('neck','drop','spine'):
        if key in a and key in old:
            a[key][0]=[0,*old[key][-1][1:]]
    # Let the previous unused hand lower naturally after leaving the desk.
    for side,h in old.get('hands',{}).items():
        if side not in a.get('hands',{}):
            key=h['keys'][-1][1:];gr=h.get('grip',[[0,0]])[-1][1]
            a.setdefault('hands',{})[side]={**h,'keys':[[0,*key],[.5,*key[:3],0],[15,*key[:3],0]],'grip':[[0,gr],[.5,0],[15,0]]}

def make(root=ROOT,part='all'):
    root=Path(root);rows={};cat=read(root/'art/units/E09.json')['shots']
    nums=range(1,7) if part=='all' else PARTS[part]
    for n in nums:
        src=n+1 if n%2 else n-1; viewer=LEADS[(n+1)%2]
        model=deepcopy(cat[f'E09.S02D.P{src:02}']);clip=read(root/model['clip'])
        actors=clip['actors'];actors['denis'],actors['vera']=actors['vera'],actors['denis']
        prior=read(root/cat[f'E09.S01.P{5 if viewer=="denis" else 6:02}']['clip'])
        for person in LEADS:
            actor=actors[person]
            if n<=2:handoff(actor,prior['actors'][person],person)
            # Each actor listens, reads or replies on their own beat.
            for row in actor['neck']:
                t=row[0];f=sin(pi*t/clip['duration'])**2
                row[1]=round(row[1]+(2.2 if person=='vera' else -1.6)*f,6)
                row[2]=round(row[2]+(-3.9 if person=='vera' else 2.8)*f,6)
        for cam in clip['camera']:
            t=cam[0];end=clip['duration'];f=sin(pi*t/end)**2
            if n<=2:
                if not t:cam[1:]=prior['camera'][-1][1:];continue
                x,y,_=at(actors[viewer]['root'],t)
                # Retain this person's outgoing eyeline for their first breath,
                # then follow their own shoulder to the opposite work station.
                target=blend(prior['camera'][-1][4:7],cam[4:7],ease(t/4))
                dx,dy=target[0]-x,target[1]-y;mag=max(.001,hypot(dx,dy))
                source=prior['camera'][-1][1:4];pose=[x+.21*dx/mag,y+.21*dy/mag,cam[3]]
                cam[1:4]=blend(source,pose,ease(t/1.05));cam[4:7]=target
            cam[3]=round(cam[3]+(.013 if viewer=='vera' else -.014)*f,6)
        for member in model['cast']:
            # A desk voice remains available to both clients without spawning
            # the field actor in the room. Props still have an on-site owner.
            if member['role'] in ('asya','denis'):
                member['when']={'eq':['state.'+member['role'],'healthy']}
        for p in model.get('portraits',[]):
            if viewer!='denis' or p['visibility']!='vera':raise ValueError('unexpected private record')
            p['visibility']=viewer
        if n==1:
            from e09_station_orbit import sweep
            sweep(clip['camera'],actors[viewer]['root'])
        path=f'assets/visual/clips/e09_accounts_iv_{n:02}.json'
        dump(root/path,clip);model.update(clip=path,variantOnly=True,performances={'IV':{}})
        rows[f'E09.S02V.P{n:02}']=model
    merge(root,'E09',{'schema':1,'shots':rows},rows)
    return rows

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('part',choices=(*PARTS,'all'),nargs='?',default='all');p.add_argument('--root',type=Path,default=ROOT)
    a=p.parse_args();make(a.root,a.part)
