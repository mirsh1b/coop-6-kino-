"""Authored return to the two desks after an archive insert (15–20s).

Builds five seconds, not a cropped live exchange: the former participant is
not a live actor or an off-screen speaker. The two desks, uniforms, shelves,
lights and prop contact frames remain those of the next existing take.
"""
from copy import deepcopy
from math import cos, pi, sin
from pathlib import Path
import json
from merge_unit import write as merge

ROOT=Path(__file__).resolve().parents[2]
D=5.0


def load(p): return json.loads(p.read_bytes())

def dump(p,data):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n',encoding='utf-8')


def hold_initial(node):
    if isinstance(node,dict): return {k:hold_initial(v) for k,v in node.items()}
    if isinstance(node,list) and node and isinstance(node[0],list):
        return [[0,*node[0][1:]],[D,*node[0][1:]]]
    return deepcopy(node)


def track(keys,step=.125):
    def sample(t):
        for a,b in zip(keys,keys[1:]):
            if t<=b[0]:
                f=(t-a[0])/(b[0]-a[0]);f=f*f*(3-2*f)
                return [round(x+(y-x)*f,7) for x,y in zip(a[1:],b[1:])]
        return list(keys[-1][1:])
    return [[t,*sample(t)] for t in sorted({k[0] for k in keys}|{round(i*step,6) for i in range(round(D/step)+1)})]


def make(root=ROOT,out=None):
    root=Path(root); dest=Path(out) if out is not None else root
    unit=load(root/'art/units/E09.json')['shots']; rows={}
    # The archive hard-cuts back near each assigned desk. Both viewers see the
    # same performers. The left one follows the resting receiver to the folder;
    # the right one follows the opposite printed counter and its attendant.
    for number,adj,seat in [(9,3,'denis'),(10,4,'vera')]:
        original=unit[f'E09.S01.P{adj:02}']; following=load(root/original['clip']);
        clip={k:deepcopy(v) for k,v in following.items() if k not in ('camera','props','actors')};clip['duration']=D
        actors=clip['actors']=hold_initial(following['actors']); clip['props']=hold_initial(following['props'])
        assert 'timur' not in actors and all(a['role']!='timur' for a in original['cast'])
        # Distinct but shared small responses, spaced in time rather than synchronous
        # looping. Foot, palm and supported paper transform finish exactly at the cut.
        for idx,(actor,drift) in enumerate([('lida',-9),('denis',7),('vera',-8),('older',4),('asya',-5),('adulta',4.5)]):
            a=actors[actor]; end=a['neck'][0][1:];mid=1.65+idx*.22
            a['neck']=track([(0,end[0]+2.3,end[1]+drift*.55,end[2]),(mid,end[0]+5.1,end[1]+drift,end[2]+drift*.12),(4.1,end[0]+.5,end[1]+1.0,end[2]),(D,*end)])
            spine=a['spine'][0][1:]; a['spine']=track([(0,spine[0]+.35,*spine[1:]),(mid+.2,spine[0]+1.2,spine[1]+drift*.13,spine[2]),(D,*spine)])
        end=following['camera'][0][1:]
        if seat=='denis': cams=[(0,-1.55,-.32,1.52,-1.145,.468,1.02,36),(.9,-1.56,-.30,1.515,-1.145,.468,1.04,36),(2.65,-1.53,-.25,1.535,-2.62,1.61,1.23,33),(D,*end)]
        else: cams=[(0,1.40,-.25,1.57,3.47,1.32,1.144,37),(.95,1.405,-.23,1.57,3.48,1.32,1.155,37),(2.65,1.39,-.15,1.595,3.75,1.64,1.46,34),(D,*end)]
        clip['camera']=track(cams); fp=f'assets/visual/clips/e09_after_record_{seat}.json';dump(dest/fp,clip)
        rows[f'E09.S01.P{number:02}']={**deepcopy(original),'clip':fp,'variantOnly':True,'performances':{'Z':{}}}
    if out is None:merge(root,'E09',{'schema':1,'shots':rows},rows,replace=False)
    else:dump(dest/'E09_delta.json',{'schema':1,'shots':rows})
    return rows

if __name__=='__main__': make()
