"""E08.S03, four physical cameras, only after the achieved loss beat.
Same incoming 45 s. The moving subject settles, a real pencil comes to
rest beside the fallen page, and the other civilians continue their own work.
"""
import json,math,argparse
from pathlib import Path
from copy import deepcopy
from e04_reels import at
from e05_s04_transfer_open import ROOT,V,write,hands
from e08_take_middle_wound import rnd,lin,prefix
from e08_take_safe import local_world,O
from e08_court_reels import spin
SCOPE='Nloss_Tpre';STOP=55.25
def fill(k,end=90):return [*k,[end,*k[-1][1:]]] if k[-1][0]<end else k
def shape(raw):
 actors=deepcopy(raw['actors']);n=actors['nina'];refn=raw['actors']['nina'];p=deepcopy(raw['props'])
 n['root']=fill(prefix(n['root'],50.9)+[[51.72,3.073,4.797,-352],[52.20,3.056,4.759,-354],[52.84,3.038,4.739,-355],[53.53,3.024,4.713,-353],[54.42,3.022,4.700,-352],[STOP,3.020,4.699,-352]])
 n['drop']=fill(prefix(n['drop'],51.34,True)+[[51.81,-.071],[52.25,-.17],[52.72,-.29],[53.34,-.365],[54.10,-.395],[STOP,-.385]])
 n['elevation']=fill(prefix(n['elevation'],51.3,True)+[[52.3,.005],[53,0]])
 n['spine']=fill(prefix(n['spine'],51.34)+[[51.91,13,-4,4],[52.5,29,-5,9],[53.16,22,-3,6],[54.0,12,2,7],[STOP,12,2,6]])
 n['neck']=fill(prefix(n['neck'],51.34)+[[51.93,19,-7,4],[52.61,26,-11,5],[53.57,18,-8,3],[54.34,16,-7,4],[STOP,16,-7,4]])
 n['tableau']=[[45,0,0],[51.65,0,0],[52.03,5,.008],[52.45,22,.083],[52.88,45,.209],[53.37,72,.405],[53.76,84,.527],[54.11,87,.553],[54.7,85,.545],[STOP,85,.545],[90,85,.545]]
 n['freezeAt']=STOP
 for side,ff in n['feet'].items():
  z=prefix(ff,51.25,True);x,y,h=z[-1][1:]
  n['feet'][side]=fill(z+[[52.0,x+.02,y-.065,max(.074,h-.03)],[52.64,x+.031,y-.125,.074],[53.54,2.966 if side=='l' else 2.869,4.68 if side=='l' else 4.56,.074]])
 # Damp paper flutters down and stops. A second lighter cylinder slips from
 # the same sheet and rolls clear on contact; the rig's preloaded pencil
 # lives beneath the sheet node so other takes continue to carry it exactly.
 sheet=p['night_nina_page'];tr=prefix(sheet['transform'],51.87,True);x,y,z,rx,ry,rz,k=tr[-1][1:]
 final=(3.390,4.473,.006,0.,0.,rz+22.,1.)
 tr+= [[52.08,x+.022,y-.025,z-.07,rx+12,-11,rz+6,1],[52.37,x+.083,y-.110,z-.332,-41,18,rz+21,1],
       [52.66,3.353,4.502,.308,-20,-12,rz+31,1],[52.90,3.375,4.482,.071,7,9,rz+26,1],
       [53.04,3.384,4.471,.011,1,-2,rz+23,1],[53.22,*final]]
 sheet['transform']=fill(tr)
 p['take_graphite']={'transform':[[45,0,0,0,0,0,0,1],[51.91,0,0,0,0,0,0,1],[52.3,.018,.019,.013,12,3,7,1],
     [52.65,.050,.080,-.020,25,-6,9,1],[52.89,.084,.117,-.006,-10,8,15,1],[53.14,.11,.14,-.003,2,1,18,1],
     [53.66,.15,.163,-.004,0,0,23,1],[54.2,.166,.169,-.004,0,0,24,1],[90,.166,.169,-.004,0,0,24,1]]}
 p['take_sill_board']={'transform':[[45,0,0,0,0,0,0,1],[51.65,0,0,0,0,0,0,1],[52.14,0,.002,-.008,0,0,0,1],[52.51,0,.002,-.006,0,0,0,1],[90,0,.002,-.006,0,0,0,1]]}
 # The folded page never goes to the waiting recipient on this route. Her
 # answering hand opens toward the neighbour, then returns to her cardigan.
 for who,side,when in [('nina','l',51.85),('adultb','r',51.5)]:
  a=actors[who];h=a['hands'][side];keys=prefix(h['keys'],when,True);gr=prefix(h['grip'],when,True)
  if who=='nina':
   x,y,_,w=keys[-1][1:];keys+= [[52.12,x+.009,y-.028,.997,.84],[52.72,3.17,4.476,.72,.69],[53.2,3.17,4.495,.689,.47],[STOP,3.16,4.51,.64,.40]]
   gr += [[52.06,.20],[52.42,.09],[STOP,.11]]
  else:
   times=[52.1,53.42,54.52,56.2,58.4,61.1,64.4,68.3,72.4,76.8,81.1,86.6,90]
   for t in times:
    x,y,a0=at(a['root'],t);f=at([[when,0],[54.52,1],[57.1,1],[62,.19],[90,.10]],t)[0]
    px,py=spin(x,y,a0,-.17,-.16-.24*f)
    keys.append(rnd((t,px,py,1.08+.073*f,.46+.39*f)));gr.append([t,round(.23-.10*f,6)])
  h['keys']=fill(keys);h['grip']=fill(gr)
 return actors,p
def camera(raw,c):
 if c=='K':return raw['camera']
 # Never translate a borrowed mount away from its actual wearer. The west
 # observer glimpses the group before his attention returns to the fixed sign.
 out=[]
 for row in raw['camera']:
  t,x,y,z,tx,ty,tz,f=row
  span=[(45,0),(51.4,0),(53.6,.82),(55,1),(57,.90),(63.4,0),(90,0)] if c=='M' else [(45,0),(51.4,0),(53.6,.82),(55,1),(67.8,1),(71.5,.87),(77.5,.53),(87,.22),(90,.15)]
  w=at(span,t)[0];mx,my,mz=at([(45,3.09,4.77,1.48),(51.5,3.09,4.77,1.46),(52.5,2.95,4.69,.99),(53.56,2.23,4.81,.38),
        (55.5,2.03,4.85,.30),(59,2.03,4.85,.30),(65,2.15,4.80,.36),(72,2.52,4.68,.67),(80,2.92,4.42,1.04),(90,2.85,4.40,1.13)],t)
  if c=='V':
   # The final face lies further inboard than the figure's root after the
   # local side pose. The wearer bends over it, keeping the jacket clear.
   mx,my,mz=at([(45,3.09,4.77,1.48),(51.5,3.09,4.77,1.46),(52.5,2.77,4.72,1.05),(53.42,1.65,4.34,.42),(53.72,1.53,4.31,.28),(55.25,1.53,4.31,.27),
    (58.5,1.53,4.31,.27),(60.5,3.39,4.47,.11),(62,3.45,4.44,.15),(64.8,1.54,4.30,.26),(69,1.56,4.34,.27),(72.3,1.63,4.37,.32),(74.2,2.1,4.46,.65),(80,2.60,4.45,1.01),(90,2.85,4.40,1.13)],t)
   w=at([(45,0),(51.4,0),(52.5,.57),(53.38,1),(68.5,1),(72.5,.96),(77.5,.53),(87,.22),(90,.15)],t)[0]
   lean=at([(45,0),(51.4,0),(53.9,.26),(55.5,.34),(65,.32),(71,.19),(80,0),(90,0)],t)[0];z-=lean
  if c=='R':
   px=at([(45,0),(57,0),(59,.17),(61,.20),(64,0),(90,0)],t)[0];mx+=(3.39-mx)*px;my+=(4.47-my)*px
  out.append(rnd((t,x,y,z,tx+(mx-tx)*w,ty+(my-ty)*w,tz+(mz-tz)*w,f)))
 return out
def produce(root=ROOT,activate=False):
 root=Path(root);f=root/'art/catalog.json';cat=json.loads(f.read_text());rows=cat['shots'];key='Nsafe_Tpre'
 def raw(c):return json.loads((root/rows['E08.T01.'+c]['performances'][key]['clip']).read_text())
 actors,props=shape(raw('M'))
 for c in 'MKRV':
  b=raw(c);path=V+'clips/e08_t01_'+c.lower()+'_2l.json';write(root/path,{**b,'actors':actors,'props':props,'camera':camera(b,c)})
  if activate:rows['E08.T01.'+c]['performances'][SCOPE]={'clip':path}
 if activate:write(f,cat)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=ROOT);p.add_argument('--activate',action='store_true');q=p.parse_args();produce(q.root,q.activate)
