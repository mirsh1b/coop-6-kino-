"""E09.S05: Visa of the saved second arrangement, on the real two sides of the glass.
Approaches and hand-offs stay in world space. Bodies, lens and authorized physical desk
are independent choices. No dialogue, saves or branch condition is changed here.
"""
from copy import deepcopy
from math import sin,pi
from pathlib import Path
import json
from merge_unit import write as merge
ROOT=Path(__file__).resolve().parents[2]
def read(p):return json.loads(Path(p).read_bytes())
def write(p,v):Path(p).write_text(json.dumps(v,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n')
def reverse(score,seat):
 c=deepcopy(score); a=c['actors'];a['denis'],a['vera']=a['vera'],a['denis'];duration=c['duration']
 # The inside officer follows the raised palm first; the outside officer checks
 # the companion and then the barrier. Envelopes taper exactly to previous/next marks.
 for name,yaw,nod in [('denis',-4.8,1.9),('vera',5.8,-1.7)]:
  for key in a[name].get('neck',[]):
   x=sin(pi*key[0]/duration)**2;key[1]=round(key[1]+nod*x,6);key[2]=round(key[2]+yaw*x,6)
 for key in c['camera']:
  t=key[0];w=sin(pi*t/duration)**2
  if seat=='vera':
   key[1]+= .085*w;key[3]-=.045*w;key[4]+=.035*w;key[6]-=.035*w;key[7]-=1.5*w
  else:
   key[1]-=.078*w;key[3]+=.040*w;key[4]-=.035*w;key[6]-=.048*w;key[7]+=1.75*w
  key[:]=[round(v,6) for v in key]
 for p in c['props'].values():
  for f in [p.get('held',{}),p.get('worn',{}),*p.get('holdChain',[])]:
   if f.get('actor') in ('denis','vera'):f['actor']={'denis':'vera','vera':'denis'}[f['actor']]
 return c
def build(root=ROOT):
 root=Path(root);gr=read(root/'art/units/E09.json')['shots'];out={}
 for target,source,seat in [('03','02','denis'),('04','01','vera')]:
  base=deepcopy(gr['E09.S05.P'+source]);score=read(root/base['clip']);key='E09.S05.P'+target
  # Dressing follows the occupied station as in E09.S02V, never a union of both books.
  file='assets/visual/clips/e09_threshold_'+target+'.json';write(root/file,reverse(score,seat));base.pop('clip');base['variantOnly']=True;base['performances']={'IV':{'clip':file}};out[key]=base
 return merge(root,'E09',{'schema':1,'shots':out},out,replace=True)
if __name__=='__main__':build()
