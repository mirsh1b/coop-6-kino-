"""E09.S03: stage the bystander on the open audience side of the tally
bench rather than inside it. The location, wayfinding, audio,
dialogue, and private station records remain unchanged."""
from pathlib import Path
import json, math
from e03_court_model import ROOT
from e04_balance import bake
from e09_tally_blocking import write,value

def build(root=ROOT):
 cat=json.loads((root/'art/units/E09.json').read_bytes())['shots'];prev=None
 tracks=[
 [(0,5.12,1.36,19),(.30,5.12,1.36,19),(1.2,4.91,1.41,-52),(2.35,4.50,1.55,-68),(3.3,4.19,1.71,-64),(4.5,3.98,1.84,-75),(7.2,3.66,1.84,-73),(9.8,3.57,1.83,-20),(13.8,3.54,1.81,31),(18,3.53,1.82,58)],
 [(0,3.53,1.82,58),(3.2,3.55,1.83,65),(8,3.55,1.85,72),(13.4,3.52,1.85,80),(17,3.52,1.83,67),(20,3.51,1.82,58)],
 [(0,3.51,1.82,58),(4.6,3.52,1.83,73),(8.2,3.51,1.86,64),(12,3.5,1.84,52)]]
 for base,track in zip((1,5,9),tracks):
  ids=[f'E09.S03.P{j:02}' for j in range(base,base+4)]
  p=root/cat[ids[0]]['clip'];d=json.loads(p.read_bytes());a=d['actors']['adulta']
  feet=a.pop('feet');previous=prev or {k:v[0][1:] for k,v in feet.items()}
  a['root']=[list(v) for v in track];bake(a,d['duration'],previous);prev={k:v[-1][1:]for k,v in a['feet'].items()}
  for id in ids:
   q=root/cat[id]['clip'];c=json.loads(q.read_bytes());c['actors']['adulta'].update(root=a['root'],feet=a['feet']);write(q,c)
 # The reversed outside shot previously looked through a second listener after
 # moving the speaker behind the bench. Slide the existing lens 28 cm along
 # the same shoulder; keep both exact seam keys and follow the real listener.
 # Sample untouched standard-camera positions, never accumulate the offset.
 def ease(x):
  x=max(0,min(1,x));return x*x*(3-2*x)
 for n,reference,offset in ((3,2,0),(7,6,18)):
  q=root/cat[f'E09.S03.P{n:02}']['clip'];c=json.loads(q.read_bytes())
  base=json.loads((root/cat[f'E09.S03.P{reference:02}']['clip']).read_bytes())['camera']
  for k in c['camera']:
   t=k[0];g=t+offset
   if not 10.35<g<27.8:continue
   ca=value(base,t);d=ease((g-10.35)/2.0)*ease((27.8-g)/1.9)
   k[1]=round(ca[0]-.28*d,6);k[2]=round(ca[1],6)
   # Emphasise the face while leaving a little room for the shoulders and
   # practical equipment. Return naturally to the existing following insert.
   a=value(c['actors']['adulta']['root'],t)
   f=ease((g-10.35)/1.0)*ease((26.8-g)/1.1)
   basefocus=[ca[3]+.012*math.sin(math.pi*t/c['duration'])**2,*ca[4:6]]
   for idx,goal in enumerate((a[0],a[1],1.47)):
    k[4+idx]=round(basefocus[idx]+f*(goal-basefocus[idx]),6)
  write(q,c)
 # This same shot continues directly through the next seam; do not jump the
 # bystander or her planted feet onto their old inside-table starting point.
 # Walk around the small lamp stand to the west before regaining old marks.
 for n in range(1,5):
  row=cat[f'E09.S04.P{n:02}'];q=root/next(iter(row['performances'].values()))['clip'];c=json.loads(q.read_bytes());a=c['actors']['adulta'];oldfeet=a.pop('feet');keys=a['root']
  a['root']=[[0,*tracks[-1][-1][1:]],[1.3,3.48,1.85,23],[2.5,3.43,1.9,-41],[4.3,3.29,1.99,-73],[6.4,2.96,2.07,-93],[7.9,2.65,2.07,-77],[9.2,2.55,1.68,-19],[10.2,2.59,1.24,5]]+[k for k in keys if k[0]>=11]
  bake(a,c['duration'],prev)
  for side,track in a['feet'].items():
   delta=[x-y for x,y in zip(value(oldfeet[side],14.5),value(track,14.5))]
   times=sorted({0.0,12.25,14.5,*[v[0] for v in track if v[0]<14.5],*[v[0] for v in oldfeet[side] if v[0]>14.5]})
   fresh=[]
   for t in times:
    if t>=14.5: xyz=value(oldfeet[side],t)
    else:
     u=max(0,min(1,(t-12.25)/2.25));f=u*u*(3-2*u);xyz=[round(x+f*y,5) for x,y in zip(value(track,t),delta)]
    fresh.append([t,*xyz])
   a['feet'][side]=fresh
  write(q,c)
  if n==1:
   # The open-lens generator derives this camera-only cut from its canonical
   # source. Both lens options must share the same corrected walking seam.
   src=root/'assets/visual/clips/e09_glass_p01.json';canonical=json.loads(src.read_bytes())
   canonical['actors']['adulta']['root']=a['root']
   canonical['actors']['adulta']['feet']=a['feet']
   write(src,canonical)
if __name__=='__main__':build()
