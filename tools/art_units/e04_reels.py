"""Private offline assembly. Do not mount an E04 set until its GLBs exist.
Views use individually directed lenses and one shared physical performance.
Only selected local keys, props and cast are delivered in the role's ticket.
"""
import json,re,math,sys,argparse
from pathlib import Path
from copy import deepcopy
from e04_score import s01,DE,VE,OL
from e04_balance import bake
ROOT=Path(__file__).resolve().parents[2]
MODELS={'denis':1,'vera':2,'older':12,'timur':7,'asya':8,'anton':3,'adulta':14,'adultb':15,'marina':10,'gleb':11,'lida':6,'worker':4,'major':5}
def at(rows,t):
 if t<=rows[0][0]:return list(rows[0][1:])
 if t>=rows[-1][0]:return list(rows[-1][1:])
 j=next(i for i,row in enumerate(rows) if row[0]>t);a,b=rows[j-1],rows[j];u=(t-a[0])/(b[0]-a[0]);f=u*u*(3-2*u);return [round(x+(y-x)*f,6) for x,y in zip(a[1:],b[1:])]
def window(data,start,end):
 if isinstance(data,dict):return {k:window(v,start,end) for k,v in data.items()}
 if not isinstance(data,list) or not data:return data
 if not isinstance(data[0],list):return [window(v,start,end) for v in data]
 # Preserve original author keys. If a clip boundary cuts a smooth interval,
 # sample the skin/prop subinterval too, so no reset to its future destination.
 inner=[x[0] for x in data if start<x[0]<end];times=set([start,end,*inner])
 for a,b in zip(data,data[1:]):
  lo=max(start,a[0]);hi=min(end,b[0])
  if hi>lo and (a[0]<start or b[0]>end) and a[1:]!=b[1:]:
   n=max(1,math.ceil((hi-lo)/.25));times.update(lo+(hi-lo)*i/n for i in range(1,n))
 return [[round(t-start,6),*at(data,t)] for t in sorted(times)]
def roots(name):return dict(model='assets/visual/'+name+'.glb')
def add(reels,chapter,shot,variant,actors,props,camera,start,end):
 assert camera and end>start and all(r in MODELS for r in actors);clip={'version':1,'clock':'shot','duration':(end-start),'camera':camera,'actors':window(actors,start,end),'props':window(props,start,end)}
 fp='assets/visual/clips/e04_'+shot.lower().replace('.','_')+(('_'+variant.lower()) if variant else '')+'.json'
 cast=[dict(role=r,**roots('actor%02d'%MODELS[r])) for r in actors];entry=dict(set='rain_street',setup='measured',**roots('e04_road'),cast=cast)
 if variant:
  row=chapter['shots'].setdefault(shot,dict(**entry,variantOnly=True,performances={}))
  assert row['cast']==cast,'variant cast must be consistently authorized';row['performances'][variant]={'clip':fp}
 else:
  assert shot not in chapter['shots'];chapter['shots'][shot]=dict(**entry,clip=fp)
 reels[fp]=clip
def produce(root):
 root=Path(root);data=json.loads((root/'story/episodes/E04.json').read_text());reels={};chapter={'schema':1,'shots':{}}
 lenses=json.loads((root/'tools/art_units/e04_lenses.json').read_text())['tracks']
 actors,props=s01()
 for actor in actors.values():bake(actor,46)
 for shot in data['scenes']['E04.S01']['shots']:
  sid=shot['id'];start=shot['atMs']/1000;end=start+shot['durationMs']/1000;owner=shot['visibility'];keys=([DE] if owner==DE else [VE] if start<31 else [VE,OL])
  held=['e04_car','e04_receiver'] if owner==DE else ['e04_folding_sign'] if start==0 else ['e04_bell_clapper','e04_folding_sign'] if start==15 else ['e04_older_phone','e04_sheetmusic','e04_musicbag','e04_folding_sign']
  a={r:actors[r] for r in keys};p={n:props[n] for n in held};p['e04_van']={'visible':[[0,0]]}
  if owner==VE and start==15:
   # One falling bead, not a repeating danger or audio cue. Reset offscreen.
   p['e04_drip']={'transform':[[0,0,0,0,0,0,0,1],[28.68,0,0,0,0,0,0,.7],[28.86,0,0,-.08,0,0,0,1],[29.02,0,0,-.37,0,0,0,1],[29.20,0,0,-.96,0,0,0,1],[29.43,0,0,-2.16,0,0,0,1]],'visible':[[0,0],[28.66,0],[28.67,1],[29.43,1],[29.44,0],[46,0]]}
  add(reels,chapter,sid,'',a,p,lenses[sid]['camera'],start,end)
  if owner==DE:chapter['shots'][sid]['set']='rain_cabin'  # same physical street car, interior practicals and cab reflections
 from e04_second import s02,s02_common,extend_encounter
 variants=s02();shared=s02_common()
 for va,(cast,gear) in variants.items():
  for role,actor in cast.items():
   old=actors.get(role,{}).get('feet');previous={k:tuple(v[-1][1:]) for k,v in old.items()} if old else None;bake(actor,20,previous)
 for actor in shared[0].values():bake(actor,53)
 for sh in data['scenes']['E04.S02']['shots']:
  sid=sh['id'];start=sh['atMs']/1000;end=start+sh['durationMs']/1000;var=sh.get('variant') or ''
  if start==0:a,p=variants[var]
  elif start==20:
   a,p=extend_encounter(var,shared,variants)
   for role,actor in a.items():
    if role not in variants[var][0]:continue
    old=variants[var][0][role].get('feet');actor.pop('feet',None);bake(actor,36,{k:tuple(v[-1][1:]) for k,v in old.items()} if old else None)
  else:a,p=shared
  lens=lenses[sid];lens=lens.get('variantTracks',{}).get(var,lens);add(reels,chapter,sid,var,a,p,lens['camera'],start,end)
  if sid in ('E04.S02.P06','E04.S02.P10'):
   from e04_way_tile import TILE
   chapter['shots'][sid]['dressing']={'model':TILE}
 from e04_third import plate,indoors
 branches={'R1':plate(True),'R2':plate(False)};common_a,common_p=indoors()
 for acts,pr in (*branches.values(),(common_a,common_p)):
  for actor in acts.values():bake(actor,16 if acts is not common_a else 52)
 for sh in data['scenes']['E04.S03']['shots']:
  sid=sh['id'];start=sh['atMs']/1000;end=start+sh['durationMs']/1000;var=sh.get('variant') or '';a,p=branches[var] if var else (common_a,common_p)
  if not var and sh['visibility']==DE:a={k:v for k,v in a.items() if k!=VE};p={k:v for k,v in p.items() if k not in ('e04_vest_radio','e04_volume')}
  add(reels,chapter,sid,var,a,p,lenses[sid]['camera'],start,end)
 return chapter,reels
if __name__=='__main__':
 cli=argparse.ArgumentParser();cli.add_argument('--root',type=Path,default=ROOT);cli.add_argument('--activate',action='store_true');o=cli.parse_args();chapter,reels=produce(o.root)
 for path,data in reels.items():(o.root/path).write_text(json.dumps(data,separators=(',',':'),allow_nan=False)+'\n')
 if o.activate:
  for row in chapter['shots'].values():
   for target in [row,*row['cast']]:
    if not (o.root/target['model']).is_file():raise ValueError('do not publish an unavailable stage: '+target['model'])
  (o.root/'art/units').mkdir(parents=True,exist_ok=True)
  (o.root/'art/units/E04.json').write_text(json.dumps(chapter,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
 print('directed clips',len(reels),'mounted',o.activate)
