"""E08.S02 own body cameras. Same first 45 real seconds, different lawful origins.
Never copies a later chapter segment, loss route, hidden worksheet or another camera.
"""
from pathlib import Path
import argparse,json,math
from e04_reels import at
from e05_s04_transfer_open import ROOT,V,write
SCOPE='Npre_Tpre'
LENSES={
 # The greeting starts on the face; keep its upper eye inside the image
 # before naturally settling toward the original hand-height composition.
 'K':[(0,-2.34,4.30,1.518,25),(3.1,-2.45,4.14,1.44,25),(6.6,-2.55,4.40,1.42,26),(10.2,-2.48,4.46,1.43,26),
 (15.8,-2.95,4.60,1.46,24),(20.3,-3.13,4.84,1.47,25),(25.8,-3.22,5.03,1.43,25),(31.1,-3.22,5.123,1.46,27),
 (35.4,-2.64,5.21,1.33,26),(39.1,-3.17,5.12,1.51,25),(45,-3.13,5.105,1.49,26)],
 'V':[(0,2.88,3.83,1.17,26),(4.1,2.76,4.225,1.46,25),(8.3,2.80,4.51,1.48,26),(12.8,2.90,4.74,1.49,26),
 (17.1,3.02,4.94,1.46,27),(22.9,3.12,5.09,1.37,26),(26.53,3.18,5.10,1.43,26),(32.4,3.39,4.74,1.49,25),
 (37.5,3.45,4.73,1.43,25),(41.1,3.27,4.82,1.42,25),(45,3.19,5.105,1.47,26)]}
def lens(shared,c):
 role='denis' if c=='K' else 'vera';a=shared['actors'][role]
 gaze=LENSES[c]
 ts=sorted({round(j*.30,6) for j in range(151)}|{q[0] for q in gaze})
 for t in ts:
  x,y,_=at(a['root'],t);px,py,z,f=at(gaze,t)
  d=math.hypot(px-x,py-y);shift=.252+(.0075*max(0,1-abs(t-3.5)/2.2) if c=='V' else 0)
  h=(1.550 if c=='K' else at([(0,1.505),(27,1.505),(32,1.455),(37.4,1.455),(43,1.505)],t)[0])+at(a['elevation'],t)[0]+at(a['drop'],t)[0]*.15
  # In the opening the eastern shelter upright crosses the centre of Nina's
  # face from the centreline mount. Wear the same camera toward Vera's left
  # shoulder, then ease it back as she clears the post. Radius and real
  # height stay on her body. No geometry, other viewpoint or cut is removed.
  ux,uy=(px-x)/d,(py-y)/d
  if c=='V' and t<11:
   u=max(0,min(1,(t-5.4)/(11-5.4)))
   yaw=1.04*(1-u*u*(3-2*u));cs,sn=math.cos(yaw),math.sin(yaw)
   ux,uy=ux*cs-uy*sn,ux*sn+uy*cs
  yield [round(i,6) for i in (t,x+shift*ux,y+shift*uy,h,px,py,z,f)]
def produce(root=ROOT,activate=False):
 root=Path(root);f=root/'art/catalog.json';cat=json.loads(f.read_text());rows=cat['shots']
 template=rows['E08.T01.M'];m=json.loads((root/template['performances'][SCOPE]['clip']).read_text())
 r=json.loads((root/rows['E08.T01.R']['performances'][SCOPE]['clip']).read_text())
 assert m['camera'][0][0]==r['camera'][0][0]==0 and m['camera'][-1][0]==r['camera'][-1][0]==45
 assert m['actors']==r['actors'] and m['props']==r['props']
 source={}
 for c in 'KV':
  shot='E08.T01.'+c;fp=V+f'clips/e08_t01_{c.lower()}_1.json'
  prev=rows.get(shot,{}).get('performances',{})
  row={**template,'performances':{**prev,SCOPE:{'clip':fp}}}
  write(root/fp,{**m,'camera':list(lens(m,c))})
  source[shot]=row
 if activate:write(f,{**cat,'shots':{**rows,**source}})
 return source
if __name__=='__main__':
 arg=argparse.ArgumentParser();arg.add_argument('--root',type=Path,default=ROOT);arg.add_argument('--activate',action='store_true');q=arg.parse_args();produce(q.root,q.activate)
