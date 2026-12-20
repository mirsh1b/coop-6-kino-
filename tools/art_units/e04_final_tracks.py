"""Shared helpers for E04 final shot scores. Blender right-handed Z-up metres; shot-local seconds."""
from pathlib import Path
from copy import deepcopy
from math import cos,sin,radians
import json
from e04_reels import MODELS,roots
from e04_balance import bake
from e04_score import rows,hand,tr

def rootkeys(*points):return {'root':rows(*points)}
def keypoints(d,key,*v):d[key]=rows(*v)
def pose_from(old,**items):
    """Continue actual last rendered clip keys instead of hard-coding a neutral rest pose."""
    a={}
    for key in ('root','neck','spine','drop','elevation'):
        if key in old:a[key]=[[0,*old[key][-1][1:]]]
    for k,keys in items.items():a.setdefault(k,[]).extend(rows(*keys))
    return a
def seedhands(a,old):
    for side,v in old.get('hands',{}).items():
        if side not in a.get('hands',{}):
            hand(a,side,[(0,*v['keys'][-1][1:]),(.6,*v['keys'][-1][1:4],0)],[(0,v.get('grip',[[0,0]])[-1][1]),(.6,.12)])
def resume_feet(a,old,end):
    begin={k:tuple(v[-1][1:]) for k,v in old.get('feet',{}).items()}
    bake(a,end,begin or None)
def propstill(previous):
    def tail(x):
        if isinstance(x,dict):return {k:tail(v) for k,v in x.items()}
        if isinstance(x,list) and x and isinstance(x[0],list):return [[0,*x[-1][1:]]]
        return x
    return tail(previous)
def vtrack(*r):return {'visible':rows(*r)}
def place(orig,world):
    return [world[i]-orig[i] for i in range(3)]
def xform(origin,*world):
    """World pivot, local object rotation (degrees), optional scale. Renderer takes position offsets."""
    ts=[]
    for t,*w in world:
        rest=w[3:];rest=[*rest,0,0,0,1] if not rest else [*rest,1] if len(rest)==3 else rest
        ts.append([t,*place(origin,w[:3]),*rest])
    assert all(len(k)==8 for k in ts)
    return {'transform':ts}
def emit(ch,reels,sid,var,env,seconds,rigs,props,cam):
    fp='assets/visual/clips/e04_'+sid.lower().replace('.','_')+('_'+var.lower() if var else '')+'.json'
    if any(n not in MODELS for n in rigs):raise ValueError(('unknown actor',sid,list(rigs)))
    cast=[dict(role=r,**roots('actor%02d'%MODELS[r])) for r in rigs]
    entry=dict(set={'e04_road':'rain_street','e04_cabin':'rain_cabin','e04_duty':'night_duty'}[env],setup='measured',**roots(env),cast=cast)
    if var:entry.update(variantOnly=True,performances={var:{'clip':fp}})
    else:entry['clip']=fp
    assert sid not in ch['shots'] and fp not in reels
    ch['shots'][sid]=entry
    reels[fp]={'version':1,'clock':'shot','duration':seconds,'camera':cam,'actors':rigs,'props':props}
def write(root,produce):
    chapter,reels=produce(root)
    for fp,clip in reels.items():(root/fp).write_text(json.dumps(clip,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n')
    print(len(chapter['shots']),len(reels))
def mkcam(*v):return rows(*v)
def reg(base,events):
    for t,*r in events:base.append([t,*r])
    return base
def propweight(actor,side,weight,socket='palm'):
    return {'actor':actor,'hand':side,'socket':socket,'weight':rows(*weight)}
def xyz(x,y,z):return (x,y,z)
def point_on(x,y,z,rotation,lx,ly,lz):
    a=radians(rotation);return [round(x+cos(a)*lx-sin(a)*ly,6),round(y+sin(a)*lx+cos(a)*ly,6),round(z+lz,6)]

