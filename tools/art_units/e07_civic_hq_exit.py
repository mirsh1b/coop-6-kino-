"""E07.S02 17–54s: two already permitted subordinate sources across the gate.
Keep exact ensemble/vehicle motion and the real role-local paths. HQ's readback
from Timur uses that same observer's optical centre; a remote spectator does
not cause a second physical camera to appear in his place.
"""
from pathlib import Path
from copy import deepcopy
import math,sys
from e02_street_reels import ROOT,load,write
from e07_civic_observer import join,bodylens,aims
from e07_civic_take import curve,rn
from merge_unit import write as merge
V='assets/visual/'
def asya_gaze():
 return [(0,.32,3.78,1.12,25),(1.6,.27,2.52,1.14,25),(3.25,.78,3.35,1.18,26),(5.63,.88,4.78,1.14,28),(7.81,.87,6.70,1.19,26),(11.3,.91,7.85,1.23,29),(14.6,2.55,10.4,1.10,31),(18,2.55,10.4,1.10,30),(19.9,4.351,10.718,1.372,28),(22.25,4.351,10.718,1.372,30),(23.55,2.55,10.4,1.10,26),(26.42,2.55,10.4,1.10,30),(29.05,.03,8.07,1.24,29),(33.75,-2.36,9.52,1.52,27),(36.1,-2.36,9.52,1.51,30),(37,-2.36,9.52,1.51,30)]
def crop(rows,st,en):
 times=sorted({st,en,*[r[0] for r in rows if st<r[0]<en]})
 return [rn([t-st,*curve(rows,t)]) for t in times]
def create(root=ROOT,source=None):
 root=Path(root);src=Path(source or root);book=load(src/'art/units/E07.json')['shots'];rows={}
 c5=load(src/book['E07.S02.P05']['clip']);c7=load(src/book['E07.S02.P07']['clip'])
 paths={r:join(c5['actors'][r],c7['actors'][r],18) for r in ['timur','asya']}
 cams={r:bodylens(r,paths[r],aims() if r=='timur' else asya_gaze()) for r in paths}
 for n in range(5,9):
  key=f'E07.S02.P{n:02}';before=book[key];a=load(src/before['clip']);remote='denis' if n%2 else 'vera';r='timur' if n%2 else 'asya';st,en=(0,18) if n<7 else (18,37)
  a['actors'].pop(remote);a['camera']=crop(cams[r],st,en)
  if st==0:
   for pose in a['camera']:
    u=max(0,min(1,1-pose[0]/.75));pose[3]=round(pose[3]+.005*math.sin(17*2.7)*u*u*(3-2*u),5)
  f=V+f'clips/e07_civic_hq{n:02}.json';write(root/f,a);item=deepcopy(before);item['clip']=f;item['cast']=[c for c in item['cast'] if c['role']!=remote];rows[key+'.HQ']=item
 merge(root,'E07',{'schema':1,'shots':rows},rows)
if __name__=='__main__':create(*sys.argv[1:])
