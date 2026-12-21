"""E07.S04 R2, first 24 seconds for two field cameras.

The earlier listening opportunity was missed. On the shared incoming call the
pen is settled next to the unsigned margin; the partner holds a moment rather
than showing any future answer. The two players see one physical performance.
No private text, new voice, decision or cut is introduced.
"""
import json
from copy import deepcopy
from math import hypot
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[2]
def load(path): return json.loads(path.read_bytes())
def write(path,data):
 path.parent.mkdir(parents=True,exist_ok=True)
 path.write_text(json.dumps(data,separators=(',',':'),ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
def sample(rows,t):
 if t<=rows[0][0]:return rows[0][1:]
 for lo,hi in zip(rows,rows[1:]):
  if t<=hi[0]:
   f=(t-lo[0])/(hi[0]-lo[0]);f=f*f*(3-2*f)
   return [a+(b-a)*f for a,b in zip(lo[1:],hi[1:])]
 return rows[-1][1:]
def span(original,start,end,inner):
 return [*([q for q in original if q[0]<start]),[start,*sample(original,start)],*inner,[end,*sample(original,end)],*([q for q in original if q[0]>end])]
def kind(role,side,a):
 # During the radio return there is no moving sheet, no ghost writing and no
 # keyed contact on the receiver. The free hand draws a short line ABOVE the
 # margin, turns palm-up, then returns. Original opening pen/sleeve grips stay.
 h=a['hands'][side];r=role=='denis'
 h['keys']=span(h['keys'],14.2,23.5,(
  [[14.90,-2.974,10.156,1.148,.23],[15.80,-2.94,10.21,1.151,.50],[17.12,-2.932,10.292,1.138,.965],[18.26,-2.886,10.295,1.132,.98],[19.25,-2.848,10.296,1.130,.94],[20.82,-2.86,10.258,1.158,.79],[21.60,-2.932,10.185,1.159,.41],[22.75,-2.986,10.125,1.142,.1]]
  if r else [[15.0,-2.395,10.18,1.138,.26],[16.30,-2.494,10.269,1.18,.79],[17.6,-2.528,10.288,1.193,.93],[19.08,-2.519,10.290,1.200,.88],[20.25,-2.491,10.246,1.17,.71],[21.85,-2.420,10.207,1.147,.23],[22.6,-2.41,10.185,1.14,.08]]))
 h['grip']=span(h['grip'],14.2,23.5,[[15.20,.12],[17.20,.22 if r else .06],[19.15,.16 if r else .04],[21.70,.12]])
 sign=1 if r else -1
 a['neck']=span(a['neck'],12.9,23.55,[[14.10,5,-12*sign,1],[15.72,7,-6*sign,0],[17.36,14,9*sign,-1],[19.54,16,6*sign,1],[21.40,6,-5*sign,0],[22.59,4,-3*sign,0]])
 a['spine']=span(a['spine'],13.10,23.5,[[14.64,4,0,0],[16.6,8,2*sign,0],[18.23,9,-2*sign,1],[20.55,6,-2*sign,1],[22.23,4,0,0]])
def lens(role,rows):
 # Physical body-mounted eye follows the already planted feet. Distinct,
 # measured lines of sight: note margin versus the listener and radio.
 focus=(
 [[9.55,-2.50,10.30,1.11,29],[12.35,-2.489,10.34,1.104,27],[14.78,-2.672,10.613,1.15,31],[16.37,-2.68,10.54,1.14,28],[17.34,-2.93,10.29,1.125,31],[18.77,-2.87,10.297,1.121,33],[20.03,-2.85,10.296,1.14,31],[21.3,-2.64,10.56,1.153,26],[22.75,-2.665,10.612,1.147,26]]
 if role=='denis' else [[9.58,-2.53,10.31,1.12,28],[12.16,-2.58,10.326,1.11,27],[13.93,-3.04,9.96,1.450,26],[15.66,-3.04,9.96,1.475,29],[17.18,-2.95,10.13,1.345,25],[18.72,-2.867,10.297,1.124,29],[20.22,-2.86,10.28,1.144,28],[21.44,-2.67,10.63,1.15,26],[22.91,-2.668,10.635,1.15,27]])
 a=8.95;b=23.68;aim=[[a,*sample(rows,a)[3:]],*focus,[b,*sample(rows,b)[3:]]]
 ts=sorted({p[0] for p in rows}|{p[0] for p in aim}|{i/4 for i in range(36,96)})
 out=[]
 for t in ts:
  if not a<t<b:out.append([t,*sample(rows,t)]);continue
  eye=sample(rows,t)[:3];x,y,z,mm=sample(aim,t)
  out.append([t,*eye,x,y,z,mm])
 out[0]=rows[0];out[-1]=rows[-1];return out
def create(root=ROOT,source=None):
 source=Path(source or root);root=Path(root);reg=root/'art/units/E07.json';book=load(reg);shots=book['shots']
 for i,role in enumerate(('denis','vera')):
  base=shots[f'E07.S04.P0{1+i}'];out=deepcopy(base)
  origin=load(source/base['performances']['R1']['clip']);assert origin['duration']==24
  for who,side in [('denis','r'),('vera','l')]:kind(who,side,origin['actors'][who])
  origin['camera']=lens(role,origin['camera'])
  dst=f'assets/visual/clips/e07_receipt_p0{3+i}.json'
  write(root/dst,origin);out['performances']={'R2':{'clip':dst}}
  key=f'E07.S04.P0{3+i}'
  if key in shots and shots[key]!=out:raise ValueError('conflicting existing take')
  shots[key]=out
 write(reg,book)
if __name__=='__main__':create(*sys.argv[1:])
