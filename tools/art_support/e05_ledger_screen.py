"""E05.S02 route 12 / P03–04. Unfold an actual articulated cloth screen and
let Denis shelter the dry folder. Nothing in this take selects the next ballot."""
from e05_ledger import ROOT,A,D,V,pair11,move,contact
from e05_perform import lookup
from math import sin,cos,radians,pi
import json
AN=(1.714,2.065,.923);W=.222;L=.067
RAIL=[[0,*AN],[11.27,*AN],[12.25,1.712,2.077,.953],[13.17,1.727,2.113,1.057],[14.20,1.745,2.169,1.152],[15.18,1.764,2.207,1.205],[16.02,1.785,2.248,1.244],[16.76,1.785,2.248,1.244],[17.52,1.798,2.302,1.318],[18.38,1.818,2.359,1.436],[19.25,1.839,2.410,1.536],[20.15,1.844,2.421,1.551],[21.60,1.846,2.427,1.560],[23,1.844,2.424,1.556]]
FOLD=[[0,1.0,166,2,166],[12.4,1.0,166,2,166],[13.5,6,137,5,148],[14.37,16,96,10,109],[15.27,12,56,4,70],[16.20,7,23,-2,31],[17.13,3,7,-4,5],[18.21,3,-2,-6,-12],[19.36,3,-4,-8,-14],[20.6,3,-4.5,-8.5,-13],[21.1,3,-4,-7.2,-11.8],[22.3,3,-4,-8,-13.1],[23,3,-4,-8.4,-12.7]]
TIMES=sorted(set([round(i/12,5) for i in range(135,277)]+[p[0] for p in RAIL+FOLD]))
def joints(t):
 x,y,z=lookup(RAIL,t);ang=[180-v for v in lookup(FOLD,t)];out=[(x,y,z)]
 for r in ang:
  a=radians(r);y+=L*cos(a);z+=L*sin(a);out.append((x,y,z))
 return out,ang
def water_height(t,x,y):
 js,angles=joints(t)
 for i,(bx,by,bz) in enumerate(js[:-1]):
  ar=radians(angles[i]);R=cos(ar)
  if abs(R)<1e-6:continue
  dy=(y-by)/R
  if 0<=dy<=L and abs(x-bx)<=W:
   # The two-sided top of the mesh is one millimetre above its centreline.
   wave=.0019*sin(2*pi*((x-bx)/(2*W)+.5)+.4*i)*sin(pi*dy/L)
   return bz+dy*sin(ar)+wave*R+.001*abs(R)
 return None
def panel_point(t,p,dx,dy,dz):
 j,angles=joints(t);x,y,z=j[p];a=radians(angles[p]);return [t,round(x+dx,6),round(y+dy*cos(a)-dz*sin(a),6),round(z+dy*sin(a)+dz*cos(a),6),1]
def add(hand,until,keys,grips):
 hand['keys']=[q for q in hand['keys'] if q[0]<=until]+keys
 hand['grip']=[q for q in hand['grip'] if q[0]<=until]+grips
def score():
 a,p=pair11()
 for k in ['ledger_basket','ledger_request','ledger_inventory']:del p[k]
 # Instead of handing over the equipment ticket, the attendant notices the
 # leak, brings a folded screen into reach, and opens it with the two visitors.
 for role,newNeck in [(D,[[4.34,-2,-9,1],[6.56,-4,-13,0],[8.99,2,10,1],[10.23,7,-14,0],[13.31,4,-3,1],[14.87,8,-9,2],[16.17,5,-11,0],[17.76,-4,4,1],[19.55,-12,8,2],[21.03,-9,12,-2],[23,-5,2,1]]),(V,[[4.45,0,10,0],[6.50,-3,7,1],[8.20,4,15,2],[9.95,6,-6,1],[11.26,1,-8,0],[13.64,-2,14,1],[15.63,3,-4,1],[17.5,3,12,0],[19.71,-7,11,1],[21.5,3,-10,2],[23,2,3,0]]),(A,[[3.64,-2,6,1],[6.54,2,-11,1],[8.71,-6,3,-1],[10.04,-9,9,0],[11.34,13,-4,1],[13.14,6,-5,1],[15.1,5,12,1],[16.63,-3,7,0],[18.75,-6,11,2],[21,-4,-8,0],[23,1,7,1]])]:
  a[role]['neck']=[q for q in a[role]['neck'] if q[0]<3.50]+newNeck
 oldD=a[D]['hands']['r'];add(oldD,3.52,[[4.6,2.08,2.421,1.069,.73],[6.8,2.014,2.395,1.091,.82],[8.9,1.97,2.37,1.17,.92],[10.64,1.96,2.37,1.129,.78],[12.5,1.95,2.34,1.113,.83],[14.57,1.945,2.31,1.20,.95],[15.68,1.95,2.268,1.241,.98],*contact(RAIL[6:],(.162,0,0))],[[4,.14],[9.0,.29],[12.5,.20],[15.68,.37],[16.02,.68],[23,.67]])
 # An unfurled panel has physical inertia. Her other palm guides panel 2 away
 # from the wet desk instead of clipping through a rigid card.
 ah=a[A]['hands']['l'];add(ah,2,[[3.68,1.521,1.88,.979,.74],[5.3,1.514,1.924,.995,.62],[7.6,1.522,1.951,1.074,.75],[9.71,1.547,1.971,1.027,.78],[10.62,1.553,2.029,.950,.97],*contact(RAIL[1:8],(-.164,0,0)),[17.11,1.593,2.168,1.257,.96],[17.92,1.556,2.06,1.188,.74],[19.9,1.53,1.951,1.093,.70],[23,1.548,1.911,.983,.60]],[[4,.13],[7.61,.19],[10.67,.24],[11.27,.64],[16.76,.66],[17.24,.12],[23,.10]])
 ah=a[A]['hands']['r'];guide=[panel_point(t,2,.157,.041,.002) for t in TIMES if 12.25<=t<=15.18]
 add(ah,2.26,[[4.34,1.763,1.89,1.01,.71],[6.8,1.799,1.905,1.016,.71],[9.44,1.858,1.960,1.08,.82],[10.89,1.872,2.056,.978,.96],[11.71,1.873,2.077,.966,.98],*guide,[15.91,1.891,2.20,1.309,.96],[16.83,1.862,2.085,1.228,.84],[18.54,1.817,1.953,1.147,.72],[20.14,1.81,1.915,1.022,.64],[23,1.843,1.911,.993,.65]],[[4.3,.14],[9.4,.15],[12.25,.25],[15.18,.34],[15.91,.12],[23,.12]])
 vh=a[V]['hands']['l'];add(vh,4.0,[[5.32,1.38,2.398,1.008,.74],[6.62,1.43,2.404,1.108,.82],[7.95,1.47,2.403,1.194,.88],[9.6,1.464,2.394,1.15,.88],[11.3,1.439,2.338,1.076,.91],[13.37,1.46,2.292,1.069,.87],[15.18,1.493,2.26,1.159,.97],[16.74,1.51,2.30,1.229,.94],[18.72,1.47,2.366,1.19,.87],[20.24,1.438,2.409,1.101,.77],[23,1.429,2.439,1.026,.66]],[[5.4,.13],[8.3,.36],[13,.18],[16.3,.34],[19.1,.15],[23,.10]])
 p['screen_batten']=move(AN,RAIL)
 for i in range(4):
  track=[]
  for t in TIMES:
   js,rr=joints(t);x,y,z=js[i];track.append([t,round(x-AN[0],6),round(y-AN[1],6),round(z-AN[2],6),round(rr[i],5),0,0,1])
  p['screen_fold_'+str(i)]={'transform':track}
 # Two cheap capillary droplets, alternate falls ending on the last piece of
 # cloth only once the screen has reached the stream. Wall time never drives it.
 for i,schedule in enumerate([[3.1,9.12,15.10,20.72],[6.20,12.11,18.16,22.07]]):
  vis=[[0,0]];tr=[[0,0,0,0,0,0,0,1]]
  for t in schedule:
   e=.51 if t>19 else .73;level=water_height(t+e,1.84+.004*i,2.338+.002*i) if t>19 else None;end=level+.004 if level is not None else .918
   for step in range(10):
    k=step/9;tr.append([round(t+e*k,6),0,0,round(-(2.66-end)*k*k,6),0,0,0,1])
   vis.extend([[round(t-.002,6),0],[t,1],[round(t+e,6),1],[round(t+e+.002,6),0]])
  p['screen_drop_'+str(i)]={'transform':tr,'visible':vis}
 return a,p
CAMS={
 3:[[0,2.86,2.02,1.61,2.06,2.53,1.43,37],[2.83,2.76,2.08,1.48,2.13,2.2,1.08,38],[5.97,2.78,2.16,1.56,2.055,2.54,1.45,41],[8.61,2.77,2.18,1.57,1.34,2.55,1.41,40],[11.04,2.68,2.12,1.52,1.69,2.064,1.021,42],[13.95,2.72,2.18,1.48,1.76,2.18,1.151,39],[16.05,2.70,2.16,1.52,1.79,2.265,1.253,40],[18.38,2.73,2.23,1.58,1.83,2.41,1.44,40],[20.61,2.79,2.16,1.67,1.85,2.48,1.53,39],[23,2.85,2.20,1.69,1.91,2.45,1.48,39]],
 4:[[0,.82,2.49,1.53,1.42,2.51,1.34,38],[3.16,.80,2.12,1.43,1.15,2.185,1.00,36],[6.51,.79,2.18,1.47,1.29,2.55,1.39,40],[8.80,.73,2.19,1.51,1.31,2.57,1.42,42],[10.85,.78,2.09,1.47,1.67,2.07,1.00,40],[13.67,.76,2.13,1.47,1.76,2.153,1.132,41],[15.91,.77,2.18,1.51,1.76,2.27,1.256,41],[18.38,.83,2.25,1.55,1.84,2.38,1.40,39],[21.03,.82,2.21,1.65,1.85,2.46,1.52,40],[23,.83,2.2,1.56,1.71,1.74,1.44,38]]}
def produce():
 from e05_intake import ROLES
 a,p=score();rr={};files={}
 for n,cam in CAMS.items():
  id=f'E05.S02.P{n:02}';f=f'assets/visual/clips/e05_ledger_p{n:02}.json'
  rr[id]={'set':'reading_hall','setup':'measured','model':'assets/visual/e05_reading.glb','dressing':{'model':'assets/visual/e05_ledger_12.glb'},'cast':[{'role':r,'model':f'assets/visual/actor{i:02}.glb'} for r,i in ROLES.items()],'clip':f}
  files[f]={'version':1,'clock':'shot','duration':23,'camera':cam,'actors':a,'props':p}
 return rr,files
def write():
 rr,files=produce();p=ROOT/'art/units/E05.json';u=json.loads(p.read_bytes());assert all(k not in u['shots'] or u['shots'][k]==v for k,v in rr.items())
 u['shots'].update(rr);p.write_text(json.dumps(u,ensure_ascii=False,separators=(',',':'))+'\n')
 for f,c in files.items():(ROOT/f).write_text(json.dumps(c,separators=(',',':'),allow_nan=False)+'\n')
if __name__=='__main__':write()
