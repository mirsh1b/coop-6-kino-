"""E08.S04 + earned E08.S05 archive, 90–135 s; indigenous chest mounts."""
from pathlib import Path
import math,json,argparse
from e04_reels import at
from e05_s04_transfer_open import ROOT,V,write
from e08_take_middle_wound import rnd
FOCUS={
 'K':[(90,-2.54,3.88,1.48,26),(94,-2.53,3.86,1.44,25),(98.7,-2.53,4.07,1.40,26),
 (102.8,-2.62,5.21,1.322,28),(106.1,-3.11,5.32,1.46,27),(109,-3.05,5.13,1.49,26),
 (114,-2.99,4.70,1.45,25),(119,-2.57,4.52,1.43,25),(124,-2.24,3.96,1.42,26),(127,-1.84,3.65,1.40,25),
 (130.3,-1.27,3.55,1.38,24),(133.1,-.44,3.46,1.41,24),(135,-.05,3.45,1.42,24)],
 'V':[(90,2.19,4.33,1.45,25),(95,2.17,4.40,1.43,25),(99.5,2.15,4.50,1.45,26),
 (104,2.20,4.57,1.45,26),(108,2.22,4.63,1.44,25),(112,2.21,4.71,1.40,24),
 (116.6,2.22,4.83,1.44,25),(120.2,2.19,4.76,1.43,25),(124,2.05,4.33,1.49,23),
 (127,2.01,3.92,1.50,23),(129.0,1.96,3.53,1.49,23),(131.2,1.58,3.48,1.50,23),
 (133,1.28,3.51,1.50,23),(135,1.11,3.55,1.50,23)]}
def lens(raw,c,prev):
 role='denis' if c=='K' else 'vera';a=raw['actors'][role];focus=FOCUS[c]
 ts={round(90+j*.25,6) for j in range(181)}|{q[0] for q in focus}
 rests=[(l,r) for l,r in zip(a['root'],a['root'][1:]) if math.hypot(r[1]-l[1],r[2]-l[2])<=.025]
 for l,r in rests:ts.update((r[0]-.30,r[0]-.15,r[0]))
 for t in sorted(ts):
  if t==90:yield prev;continue
  x,y,_=at(a['root'],t)
  for l,r in rests:
   if l[0]<=t<r[0]:
    f=max(0,min(1,(t-r[0]+.30)/.30));f=f*f*(3-2*f);x=l[1]+(r[1]-l[1])*f;y=l[2]+(r[2]-l[2])*f
  tx,ty,tz,mm=at(focus,t);ax,ay=tx-x,ty-y;dist=math.hypot(ax,ay);assert dist>.358,(c,t,dist)
  z=(1.550 if c=='K' else 1.505)+at(a['elevation'],t)[0]+at(a['drop'],t)[0]*.15
  # The east observer leans toward the retiring group, rather than snapping
  # between close faces as the travellers turn across the near field.
  shift=at(([(90,0),(95,0),(97,-.66),(99,-.67),(102,0),(105,0),(108,.62),(111,.62),(114,0),(128,0),(132,.62),(134.5,.65),(135,.62)] if c=='V' else [(90,0),(120,0),(123.2,-.68),(124.8,-.68),(127,0),(135,0)]),t)[0]
  heading=math.atan2(ay,ax)+shift
  yield rnd((t,x+.252*math.cos(heading),y+.252*math.sin(heading),z,tx,ty,tz,mm))
def produce(root=ROOT,activate=False):
 root=Path(root);f=root/'art/catalog.json';cat=json.loads(f.read_text());rows=cat['shots'];key='Nsafe_Tsafe'
 read=lambda p: json.loads((root/p).read_text());m=read(rows['E08.T01.M']['performances'][key]['clip'])
 r=read(rows['E08.T01.R']['performances'][key]['clip']);assert m['actors']==r['actors'] and m['props']==r['props']
 for c in 'KV':
  row=rows['E08.T01.'+c];prev=read(row['performances']['Nsafe_Tpre']['clip']);path=V+'clips/e08_t01_'+c.lower()+'_3.json'
  write(root/path,{**m,'camera':list(lens(m,c,prev['camera'][-1]))})
  if activate:row['performances'][key]={'clip':path}
 if activate:write(f,cat)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=ROOT);p.add_argument('--activate',action='store_true');q=p.parse_args();produce(q.root,q.activate)
