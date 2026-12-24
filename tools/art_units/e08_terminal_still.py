"""Last west branch of E08's continuous take. No new story or gameplay.
Physical closure and movement of the others are independent; the body-mounted
lens stops with its actual wearer. The archive reads that very same performance.
"""
from pathlib import Path
from copy import deepcopy
import argparse,json,math,subprocess
from e05_s04_transfer_open import ROOT,V,write,hands
from e04_reels import at
from e08_court_reels import spin
from e08_take_middle_wound import prefix,lin,rnd
from e08_terminal_west import CODE,smooth,high
HOLD=104.05
DENIS=[(90,0,0),(95.5,0,0),(98.4,-.113,-.037),(100,-.277,-.074),(101.5,-.294,-.091),(104.5,-.174,-.077),(109,-.081,-.035),(114,0,0),(135,0,0)]
def fixed(keys):return keys+[[135,*keys[-1][1:]]] if keys[-1][0]<135 else keys
def warp(actor):
 # The observer takes half a step. Keep repeated sole coordinates at the same
 # place over a whole stance; only a lifted foot can acquire a different offset.
 a=deepcopy(actor);a['root']=[]
 for t in sorted({p[0] for p in actor['root']}|{p[0] for p in DENIS}):
  x,y,ang=at(actor['root'],t);dx,dy=at(DENIS,t);a['root'].append(rnd((t,x+dx,y+dy,ang)))
 for side,rows in actor['feet'].items():
  groups={}
  for t,x,y,z in rows:groups.setdefault((x,y),[]).append(t)
  out=[]
  for t,x,y,z in rows:
   tt=groups[(x,y)];dx,dy=at(DENIS,sum(tt)/len(tt));out.append(rnd((t,x+dx,y+dy,z)))
  a['feet'][side]=out
 return a
def stage(base):
 actors=deepcopy(base['actors']);props=deepcopy(base['props']);native=base['actors']['timur'];a=actors['timur']
 # West of the foreground post. He turns out into the open paving, never
 # through the departing civilian's outer route or through a hand rail.
 a['root']=fixed(smooth(a['root'],97.45,[[98.20,-2.482,4.087,-235],[99.13,-2.414,4.198,-250],[99.80,-2.361,4.276,-262],
 [100.37,-2.313,4.331,-266],[100.97,-2.297,4.368,-269],[101.54,-2.284,4.375,-264],[102.38,-2.277,4.365,-263],[103.2,-2.286,4.357,-265],[HOLD,-2.286,4.355,-265]]))
 a['drop']=fixed(high(a['drop'],99.61,[[100,-.05],[100.42,-.110],[101,-.247],[101.62,-.365],[102.30,-.383],[103.16,-.389],[HOLD,-.384]]))
 a['elevation']=high(a['elevation'],99.61,[[135,0]])
 a['spine']=fixed(smooth(a['spine'],99.61,[[100.31,17,-4,3],[101.13,27,-7,7],[102.22,18,-6,8],[103.15,15,-3,6],[HOLD,14,-3,6]]))
 a['neck']=fixed(smooth(a['neck'],99.61,[[100.25,14,9,1],[101.10,23,-7,3],[102.23,18,-11,3],[103.23,13,-8,2],[HOLD,13,-7,2]]))
 a['tableau']=[[90,0,0],[100.08,0,0],[100.53,7,.016],[100.99,23,.097],[101.54,48,.256],[102.05,70,.409],[102.48,86,.526],[102.90,88,.556],[103.5,85,.546],[HOLD,85,.545],[135,85,.545]]
 a['freezeAt']=HOLD
 for side,rows in a['feet'].items():
  pre=prefix(rows,98.61,True);x,y,z=pre[-1][1:]
  ax,ay=spin(-2.286,4.355,95,(-.075 if side=='l' else -.17),(.11 if side=='l' else .19))
  a['feet'][side]=fixed(pre+[[99.42,x+.061,y+.069,.11],[99.90,x+.091,y+.087,.074],[100.75,x+.13,y+.13,.116],
    [101.4,(x+.13+ax)*.5,(y+.13+ay)*.5,.095],[102.13,ax,ay,.074]])
 for side in 'lr':
  old=a['hands'].get(side);original=deepcopy(old) if old else None;rows=[]
  for t in (90,96.8,98.75,99.63,100.16,100.7,101.12,101.7,102.38,103.3,HOLD,135):
   x,y,yaw=at(a['root'],t);drop=lin(a['drop'],t)[0];q=at([(90,0),(99.63,0),(100.45,.46),(101.30,.64),(102,.42),(HOLD,.33),(135,.33)],t)[0]
   px,py=spin(x,y,yaw,.171 if side=='l' else -.160,-.20 if side=='l' else -.130)
   rows.append(rnd([t,px,py,(1.02 if side=='l' else 1.07)+drop,q,.3*q]))
  hands(a,side,rows)
  if original:
   h=a['hands'][side];h['keys']=prefix(original['keys'],99.63,True)+[i for i in h['keys'] if i[0]>99.63];h['grip']=prefix(original['grip'],99.63,True)+[i for i in h['grip'] if i[0]>99.63]
 # A bent lower elbow must rest above the paving, not beneath the body.
 # Match the retail pole before the turn, then tuck the receiving arm in.
 elbow=[]
 for t in sorted({round(90+i*.25,6) for i in range(181)}|{100.08,101.4,102.2,HOLD}):
  xx,yy,ya=at(a['root'],t);w=at([(90,0),(100.08,0),(101.4,.74),(102.2,1),(135,1)],t)[0]
  px,py=spin(xx,yy,ya,-.49+.54*w,.16-.51*w);elbow.append(rnd((t,px,py,1.83*.58-.41*w)))
 a['elbows']={'r':elbow}
 d=actors['denis']=warp(actors['denis'])
 baseDrop=d['drop'];extra=[(90,0),(98.4,0),(99.8,-.055),(100.65,-.063),(101.55,-.037),(103.45,0),(135,0)]
 d['drop']=[rnd((t,lin(baseDrop,t)[0]+at(extra,t)[0])) for t in sorted({p[0] for p in baseDrop+extra})]
 h=d['hands']['l'];k=prefix(h['keys'],98.7,True);g=prefix(h['grip'],98.7,True)
 # Reach for the sleeve, release the performer, then carry only the small torn
 # physical edge. No held constraint is left on the stopped character.
 for t in (99.25,99.75,100,100.2,100.4,100.54,100.62,100.85,101.22,101.73,102.38,103.4,105.6,109.7,113.4,118.4,124.4,129.2,135):
  sx,sy,yaw=at(a['root'],t);xx,yy=spin(sx,sy,yaw,.14,-.205)
  dx,dy,da=at(d['root'],t);ex,ey=spin(dx,dy,da,.183,-.208)
  f=at([(99.25,0),(100.93,0),(101.80,1),(135,1)],t)[0]
  zz=(1.03+lin(a['drop'],t)[0])*(1-f)+(1.09+.025*math.sin(t*.43))*f
  measured={99.75:(-2.265,4.506,.977),100:(-2.264,4.533,.955),100.2:(-2.22,4.534,.965),
    100.4:(-2.210,4.469,.973),100.54:(-2.191,4.443,.969),100.62:(-2.167,4.429,.977)}
  target=measured.get(t,(xx+(ex-xx)*f,yy+(ey-yy)*f,zz))
  k.append(rnd([t,*target,1. if t in measured else .98 if t<103.4 else .88]))
  g.append(rnd([t,at([(98.7,.35),(99.9,.63),(100.54,.87),(101.5,.82),(135,.65)],t)[0]]))
 h['keys']=k;h['grip']=g
 d['neck']=smooth(d['neck'],98.7,[[100.18,13,-10,1],[101.82,24,-14,2],[103.4,29,-5,1],[107,19,-1,1],[112.7,22,-9,2],[119,8,2,1],[126.6,7,9,0],[135,8,2,0]])
 props['take_cloth_edge']={'visible':[[90,0],[100.50,0],[100.54,1],[135,1]],'held':{'actor':'denis','hand':'l','socket':'palm','weight':[[90,1],[135,1]]}}
 return actors,props
def camera(base,c,actors):
 out=[]
 for row in base['camera']:
  t,x,y,z,tx,ty,tz,f=row
  if t<=97.45:out.append(row);continue
  if c=='K':
   dx,dy=at(DENIS,t);ox,oy,_=at(base['actors']['denis']['root'],t)
   shoulder=at([(97.45,0),(98.4,.22),(99.5,1.08),(100.35,1.31),(101.25,.84),(102.8,.26),(105,0),(135,0)],t)[0]
   ax,ay=x-ox,y-oy;x=ox+dx+ax*math.cos(shoulder)-ay*math.sin(shoulder);y=oy+dy+ax*math.sin(shoulder)+ay*math.cos(shoulder)
  if c=='M':
   # Intermediate deterministic seed. Native collar bake below measures the
   # actual rig (not root translation) and writes this lens' final positions.
   px,py,pz,xx,yy,zz=at([(97.45,x,y,z,tx,ty,tz),(99,-2.19,4.22,1.48,-1.62,4.58,1.43),(100.48,-2.10,4.30,1.23,-1.66,4.57,1.43),
    (101.5,-2.14,3.8,.85,-1.27,4.58,1.20),(102.8,-2.20,3.56,.31,-.85,4.42,.77),(HOLD,-2.18,3.53,.28,-.85,4.42,.71),(135,-2.18,3.53,.28,-.85,4.42,.71)],t)
   x,y,z,tx,ty,tz=px,py,pz,xx,yy,zz;f=at([(97.45,f),(99,25),(101,24),(103.5,23),(135,23)],t)[0]
  elif c in 'KR':
   focus=at([(97.45,-2.47,4.08,1.48),(99.8,-2.36,4.3,1.43),(101,-2.28,4.12,1.06),(102.5,-2.25,3.25,.36),(104.3,-2.21,2.95,.28),
    (108.5,-2.21,2.95,.27),(113,-1.84,3.83,.77),(117,-1.39,4.35,1.10),(124,-1.4,4.38,1.39),(135,-1.18,4.52,1.38)],t)
   w=at(([(97.45,0),(99,.69),(100.4,1),(109,1),(114,.84),(120,.40),(127,0),(135,0)] if c=='K' else [(97.45,0),(101,.38),(105,.91),(110,.90),(115,.55),(122,.15),(128,0),(135,0)]),t)[0]
   tx,ty,tz=[o+(q-o)*w for o,q in zip((tx,ty,tz),focus)]
  out.append(rnd((t,x,y,z,tx,ty,tz,f)))
 return out
def produce(root=ROOT,activate=False,nstat='safe'):
 root=Path(root).resolve();f=root/'art/catalog.json';cat=json.loads(f.read_text());rows=cat['shots'];key='N'+nstat+'_Tloss';basis='N'+nstat+'_Tsafe'
 def read(c,k):return json.loads((root/rows['E08.T01.'+c]['performances'][k]['clip']).read_text())
 aa,pp=stage(read('M',basis))
 for c in 'MKRV':
  b=read(c,basis);name=V+f'clips/e08_t01_{c.lower()}_3{CODE[nstat]}l.json';q={**b,'actors':aa,'props':pp,'camera':camera(b,c,aa)}
  if c=='M':q['cameraRoll']=[[90,0],[99.75,0],[100.55,5],[101.14,18],[101.76,43],[102.18,66],[102.64,84],[103.10,86],[HOLD,83.5],[135,83.5]]
  from e08_loss_response import apply as living_response
  from e08_loss_witness_hand import apply as hand_response
  write(root/name,hand_response(living_response(q,c,nstat)))
  if activate:rows['E08.T01.'+c]['performances'][key]={'clip':name}
 if activate:write(f,cat)
 path=root/(V+f'clips/e08_t01_m_3{CODE[nstat]}l.json')
 subprocess.run(['node',str(root/'tools/art_units/e08_collar_bake.mjs'),str(root),str(path),basis],check=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=ROOT);p.add_argument('--nstat',choices=CODE,required=True);p.add_argument('--activate',action='store_true');q=p.parse_args();produce(q.root,q.activate,q.nstat)
