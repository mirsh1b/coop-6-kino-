"""Private production helpers: each permitted player gets one numerical blocking score and lens.
All poses below are Blender metres, Z-up and transform offsets about actual set pivots.
"""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[2];DIR=ROOT/'assets/visual/clips';CAT=ROOT/'art/catalog.json'
MODELS={r:'actor%02d'%i for i,r in enumerate(('denis','vera','anton','worker','major','lida','timur','asya','nina','marina','gleb','older','archivist'),1)}
MODELS.update(dict(adulta='actor14',adultb='actor15',portera='actor16',porterb='actor17',porterc='actor18',porterd='actor19',portere='actor20'))
def actor(root,neck=None,spine=None,drop=None,elevation=None):
 d={'root':root}
 for k,v in [('neck',neck),('spine',spine),('drop',drop),('elevation',elevation)]:
  if v is not None:d[k]=v
 return d
def hand(a,side,keys,grip=None,space='world'):
 v={'space':space,'keys':keys}
 if grip is not None:v['grip']=grip
 a.setdefault('hands',{})[side]=v
def xform(rows):
 return {'transform':[[r[0],*(list(r[1:])+[0]*6)[:6],1] for r in rows]}
def curve(*coords):return [list(q) for q in coords]
def lock(x,y,angle):return [[0,x,y,angle]]
def pair(cat,chapter,scene,initial,slug,setNo,actors,props,sec,lenses,clock='shot',scope=None,extra=None):
 assert len(lenses)==2 and len(actors)>0 and all(r in MODELS for r in actors)
 cast=[dict(role=r,model='assets/visual/'+MODELS[r]+'.glb',lite='assets/visual/lod/'+MODELS[r]+'.glb') for r in actors]
 for i,cam in enumerate(lenses):
  number=initial+i;ID=f'{chapter}.{scene}.P{number:02}';name=slug+('d' if i==0 else 'v')+'.json'
  clip=dict(version=1,clock=clock,duration=sec,camera=cam,actors=actors,props=props)
  if extra:clip.update(extra[i])
  if setNo=='set05':
   from park_footprint import arrange
   arrange(clip)
  (DIR/name).write_text(json.dumps(clip,separators=(',',':'),allow_nan=False)+'\n')
  path='assets/visual/clips/'+name;record=dict(set='office' if setNo in ['set01','set10','set12'] else 'location',setup='measured',model='assets/visual/'+setNo+'.glb',lite='assets/visual/lod/'+setNo+'.glb',cast=cast)
  if scope:
   v=cat['shots'].setdefault(ID,{**record,'variantOnly':True,'performances':{}});v.setdefault('performances',{})[scope]={'clip':path}
  else:cat['shots'][ID]={**record,'clip':path}
 return
def save(cat):CAT.write_text(json.dumps(cat,ensure_ascii=False,indent=2)+'\n')
