"""E08.S03, middle 45 s of the established 135 s take on the two own cameras.

The players keep their mounts after the first vote. The photographed action is
the existing safe outcome, not a reconstruction of another camera or outcome.
"""
import argparse,json,math
from pathlib import Path
from e04_reels import at
from e05_s04_transfer_open import ROOT,V,write

SCOPE='Nsafe_Tpre'
# Absolute scene seconds; position and lens at 45.0 are the recorded incoming view.
# The west lens follows the waiting performer and the sign. From the east, the
# opposite lens descends to the paper exchange, then travels with its author.
TARGETS={
 'K':[(45,-3.130,5.105,1.49,26),(49.5,-3.16,5.106,1.49,26),(53.6,-3.15,5.15,1.44,25),
      (59.3,-3.08,5.10,1.46,27),(64.8,-2.95,4.92,1.46,26),(67.8,-2.63,5.19,1.32,28),
      (72.4,-2.622,5.212,1.322,29),(75.6,-2.85,4.42,1.45,26),(81.3,-2.70,4.18,1.44,25),
      (85.6,-2.56,3.91,1.39,25),(90,-2.54,3.88,1.48,26)],
 'V':[(45,3.19,5.105,1.47,26),(49.2,3.115,4.93,1.43,26),(53.4,3.04,4.65,1.25,25),
      (56.2,3.18,4.36,1.14,25),(58.7,3.38,4.34,1.14,26),(61.4,3.19,4.15,1.27,26),
      (64.7,2.77,4.22,1.47,25),(70.1,2.55,4.20,1.44,24),(75.4,2.40,4.08,1.42,25),
      (80.8,2.32,4.13,1.47,26),(85.5,2.22,4.26,1.48,26),(90,2.19,4.33,1.45,25)]}

def lens(shared,c):
 role='denis' if c=='K' else 'vera';a=shared['actors'][role];focus=TARGETS[c]
 ts={round(45+j*.30,6) for j in range(151)}|{q[0] for q in focus}
 # Tiny stationary root segments in the native player hold their old position
 # until the next knot. Approach that 1–2 cm mount change over the last 0.30 s:
 # no five-second drift away from the jacket and no hard position jump.
 rests=[(left,right) for left,right in zip(a['root'],a['root'][1:])
        if math.hypot(right[1]-left[1],right[2]-left[2])<=.025]
 for _,right in rests:ts.update((right[0]-.30,right[0]-.15,right[0]))

 for t in sorted(ts):
  x,y,_=at(a['root'],t)
  for left,right in rests:
   if left[0]<=t<right[0]:
    f=max(0,min(1,(t-right[0]+.30)/.30));f=f*f*(3-2*f)
    x=left[1]+(right[1]-left[1])*f;y=left[2]+(right[2]-left[2])*f
  px,py,z,f=at(focus,t);d=math.hypot(px-x,py-y)
  assert d>.45
  h=(1.550 if c=='K' else 1.505)+at(a['elevation'],t)[0]+at(a['drop'],t)[0]*.15
  yaw=math.atan2(py-y,px-x)
  if c=='V':
   # The holder turns her shoulder and dips to follow the paper exchange.
   side,dip=at([(45,0,0),(47.6,-.21,0),(50.5,-.34,-.03),(53.2,-.54,-.13),
                (55.2,-.65,-.12),(58.4,-.64,-.11),(61.6,-.41,-.09),
                (64.7,-.14,-.035),(68,0,0),(90,0,0)],t)
   yaw+=side;h+=dip
  yield [round(i,6) for i in (t,x+.252*math.cos(yaw),y+.252*math.sin(yaw),h,px,py,z,f)]

def produce(root=ROOT,activate=False):
 root=Path(root);f=root/'art/catalog.json';cat=json.loads(f.read_text());rows=cat['shots']
 read=lambda p: json.loads((root/p).read_text())
 m,r=[read(rows['E08.T01.'+c]['performances'][SCOPE]['clip']) for c in 'MR']
 assert m['actors']==r['actors'] and m['props']==r['props']
 assert (m['camera'][0][0],m['camera'][-1][0],m['duration'])==(45,90,135)
 for c in 'KV':
  row=rows['E08.T01.'+c];prev=read(row['performances']['Npre_Tpre']['clip'])
  camera=list(lens(m,c))
  assert camera[0]==prev['camera'][-1], 'mount jumps at vote'
  path=V+'clips/e08_t01_'+c.lower()+'_2.json';write(root/path,{**m,'camera':camera})
  if activate:row['performances'][SCOPE]={'clip':path}
 if activate:write(f,cat)
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--root',type=Path,default=ROOT);a.add_argument('--activate',action='store_true');o=a.parse_args();produce(o.root,o.activate)
