"""E10.S04 ordinary home/Denis call, strictly host-gated.
A separate fictional family insert without faces, phone numbers, addresses or names.
"""
from pathlib import Path
from math import hypot,sin,cos,pi,radians,atan2,acos,degrees,sqrt
from e02_street_reels import MODELS,rig,tr,write as dump,load
from e04_reels import at,window
from io import BytesIO
import random
from PIL import Image,ImageDraw,ImageFilter
from e04_balance import bake
from e10_call_cable import continuous_azimuth
from e10_quiet_call import ROOT,V,recess,inject,hold,spin,weight,rnd,freeze
from merge_unit import write as merge
D=44.5
T=sorted({i/4 for i in range(179)}|{.10,6.30,7.63,9.3,10.5,12,12.45,13.26,16.3,19.36,20.6,22.3,25.4,28.15,30,31.7,33.1,36.3,37.7,40.5,42.1,43.2,44.5})
CAM={
 'd':[(0,4.86,5.36,1.03,28),(2.6,4.86,5.36,1.04,28),(6.3,5.29,5.03,1.42,28),(8.2,4.85,5.42,1.00,30),(10.5,4.76,5.30,1.05,31),(12,4.66,5.21,1.20,28),(30,4.68,5.34,1.45,28),(33.1,4.79,5.39,1.15,27),(36.3,4.67,5.41,1.42,28),(40.5,4.77,5.41,1.18,30),(43.2,4.86,5.39,1.02,27),(D,4.86,5.36,1.05,27)],
 'v':[(0,4.85,5.36,1.04,26),(2.6,4.40,4.80,1.47,28),(6.3,4.73,5.09,1.08,26),(8.2,4.86,5.43,1.03,28),(10.5,4.79,5.36,1.10,31),(12,4.70,5.30,1.30,28),(30,4.73,5.35,1.38,28),(33.1,4.70,5.32,1.21,28),(36.3,4.70,5.35,1.47,27),(40.5,4.80,5.48,1.30,29),(43.2,4.85,5.36,1.10,29),(D,4.88,5.52,1.10,27)]}
def nook():
 m=recess()
 for i in range(16):m.tube('call_cable_'+str(i),'black',(0,0,0),(0,0,1),.061,8)
 return m
def material_noise(m):
 r=random.Random(31050)
 for key,rgb,rgh,sty in [('woodraw',(117,94,65),.74,'grain'),('rug',(91,88,72),.97,'weave'),('plaster',(136,126,108),.92,'grain')]:
  n=384;im=Image.new('RGB',(n,n));pix=im.load()
  for y in range(n):
   for x in range(n):
    u=x/n*2*pi;v=y/n*2*pi
    b=(5*sin(3*u+v)+4*cos(2*v+u**2)+r.randint(-6,6))
    if sty=='grain':b+=5*sin(43*u+1.4*sin(v*1.1+u*1.2))+3*cos(71*u+v*.63)
    else:b+=5*(1 if ((x//3+y//2)&1)==0 else -1)+4*sin(8*u-v*3)
    pix[x,y]=tuple(max(0,min(255,round(a+b))) for a in rgb)
  d=ImageDraw.Draw(im)
  for j in range(120):
   x=r.randrange(n);y=r.randrange(n);b=r.choice((-9,5,11));col=tuple(max(0,min(255,a+b)) for a in rgb);d.line((x,y,x+r.randint(1,3),y+r.randint(2,11)),fill=col,width=1)
  im=im.filter(ImageFilter.GaussianBlur(.27));b=BytesIO();im.save(b,'JPEG',quality=86,optimize=True)
  m.maps[key+'_noise']=('image/jpeg',b.getvalue());m.mat(key,'ffffff',rgh,0,key+'_noise')

def home():
 m=recess()
 # Generate an independent private interior prop set without the administrative room.
 for k in list(m.mesh):del m.mesh[k]
 for n,h,r,k in [('linenwarm','928272',.91,0),('plaster','998f79',.86,0),('rug','6e6f62',.96,0),('green','656a4a',.94,0),('woodraw','a08661',.74,0),('bluewash','5a7883',.48,.10),('bookred','947064',.90,0),('river','6e95a0',.29,.17)]:m.mat(n,h,r,k)
 material_noise(m)
 B=m.box;Q=m.quad;T=m.tube
 n='home_clay_shell';B(n,'plaster',(0,1.69,1.30),(5.4,.15,2.60));B(n,'plaster',(2.69,-.32,1.32),(.151,4.1,2.64))
 B(n,'woodraw',(0,-.2,-.051),(5.4,4.2,.102))
 for i in range(14):B(n,'oak',(-2.51+i*.38,-.2,.001),(.367,4.2,.008))
 B(n,'rug',(-.74,-.70,.012),(2.32,1.47,.012))
 n='home_worktable';B(n,'woodraw',(0,.30,.83),(1.96,1.04,.081))
 for x in (-.81,.81):
  for y in (-.14,.72):B(n,'oak',(x,y,.39),(.072,.074,.782))
 B(n,'paper',(.02,.31,.873),(1.18,.59,.008));B(n,'bluewash',(.04,.31,.881),(.262,.582,.012))
 for i in range(17):
  yc=.03+.034*i;x1=-.087+.010*sin(i);x2=.169+.012*cos(i*2)
  Q(n,'river',(x1,yc,.889),(x2,yc,.891),(x2+.003,yc+.031,.891),(x1-.002,yc+.031,.887))
 for x in (-.31,.35):B(n,'green',(x,.31,.891),(.409,.542,.015))
 for j in range(13):
  x=-.38+j*.061;z=.91+.115*sin(pi*j/12)
  B('home_bridge','woodraw',(x,.308,z),(.054,.160,.019))
  for side in (-1,1):
   T('home_bridge','aged',(x,.309+.070*side,z),(x,.309+.071*side,z+.067),.006,9)
   if j: T('home_bridge','aged',(x-.061,.31+.070*side,.977+.115*sin(pi*(j-1)/12)),(x,.31+.071*side,z+.067),.004,8)
 for j in range(12):
  x=-.38+j*.061;z=.976+.115*sin(pi*j/12)
  for side in (-1,1):
   y=.31+.072*side
   for n in range(2):T('home_bridge','paper',(x+.003*n,y-.005,z-.005+n*.003),(x+.003*n+.004,y+.006,z-.005+n*.003),.0014,6)
 for x in (-.222,.226):
  for side in (-1,1):T('home_bridge','woodraw',(x,.31+.053*side,.889),(x,.31+.054*side,.96),.009,11)
 # Creased edge, a soft corner of paper and sanding dust catch the low window light.
 for j in range(17):
  x=-.62+(j*17%27)*.011;y=.477+(j*19%13)*.013
  Q('home_offcuts','paper',(x,y,.886),(x+.008,y-.004,.885),(x+.015,y+.009,.889),(x-.003,y+.011,.886))
 for j in range(8):
  x=-.76+.11*(j%3);y=.49+.038*(j%4);B('home_offcuts','woodraw',(x,y,.884+j*.003),(.091,.018,.012))
 for j in range(5):B('home_books','bookred' if j%2==0 else 'bluewash',(.731,.621,.886+.029*j),(.218-j*.001,.132,.026))
 n='home_windowsill';B(n,'paper',(-1.04,1.588,1.31),(1.13,.205,.068));B(n,'metal',(-1.05,1.596,1.85),(1.10,.044,1.05))
 B(n,'milky',(-1.05,1.561,1.855),(1.00,.021,.954));B(n,'woodraw',(-1.05,1.521,1.85),(.039,.035,.966))
 for j in range(22):
  y=.109+j*.016;T(n,'linenwarm',(-1.57,1.522+y/17,1.38),(-1.57,1.433+y/23,2.41),.007,8)
 return m

def rv(clip,tag):
 old=clip['actors'];a={}
 paths={'denis':[(6.3,4.49,4.79,147),(8.2,4.62,4.98,166),(10.5,4.58,4.97,169),(12,4.47,4.92,163),(18,4.45,4.96,161),(30,4.46,4.95,163),(36.3,4.51,4.93,159),(41.2,4.52,4.97,154),(43.2,4.53,4.99,152),(D,4.49,4.86,143)],
 'vera':[(6.3,5.25,4.95,-112),(8.2,5.29,4.94,-112),(10.5,5.26,4.94,-109),(12,5.22,4.89,-105),(18,5.25,4.94,-109),(30,5.26,4.91,-109),(36.3,5.30,4.89,-112),(43.2,5.37,4.85,-122),(D,5.43,4.84,-123)],
 'major':[(8.2,4.57,5.92,18),(12,4.51,5.92,20),(30,4.53,5.95,23),(41.2,4.62,5.94,19),(D,4.62,5.94,20)]}
 for r,v in old.items():
  if r not in paths:a[r]=freeze(v);continue
  ar=rig([[0,*v['root'][-1][1:]],*paths[r]],[(0,*v.get('neck',[[0,0,0,0]])[-1][1:]),(2.6,6,-3,1),(6.3,8,7,0),(8.2,15,-9,2),(12,6,0,1),(19.36,6,6,1),(28.15,7,3,0),(36.3,5,-4,1),(43.2,10,2,1),(D,3,0,0)],[(0,*v.get('spine',[[0,0,0,0]])[-1][1:]),(2.6,4,0,1),(6.3,6,1,1),(8.2,21,3,2),(10.5,14,2,1),(12,5,0,0),(30,5,1,1),(40.5,4,0,1),(43.2,14,3,1),(D,5,1,0)])
  ar['drop']=[[0,v.get('drop',[[0,0]])[-1][1]],[3.3,-.033],[6.8,-.028],[8.2,-.133],[10.5,-.102],[12,-.029],[30,-.031],[37,-.029],[42.1,-.073],[43.2,-.117],[D,-.027]] if r=='denis' else [[0,v.get('drop',[[0,0]])[-1][1]],[2.5,-.043],[D,-.034]]
  bake(ar,D,{k:tuple(v[-1][1:]) for k,v in v.get('feet',{}).items()});a[r]=ar
 for r in ('vera','denis'):
  for side,h in old[r].get('hands',{}).items():
   x=h['keys'][-1][1:];hold(a[r],side,[[0,*x],[.28,*x],[2.3,*x[:3],0],[D,*x[:3],0]],[[0,h.get('grip',[[0,.03]])[-1][1]],[2.3,.03],[D,.03]])
 p=freeze(clip['props'])
 # A starts to reach only after both voiced offers; the stationary receiver keeps its exact prior marks.
 receiver=[];hands=[];curves={f'call_cable_{i}':[] for i in range(16)}
 tray=p['call_phone_receiver']['transform'][0][1:];base=p['call_phone_base']['transform'][0][1:]
 for t in T:
  x,y,yaw=at(a['denis']['root'],t);px,py=spin(x,y,yaw,-.183,-.058)
  lift=weight([(0,0),(8.2,0),(9.3,.08),(10.5,.57),(12,.95),(12.45,1),(40.5,1),(42.1,.64),(43.2,.12),(43.7,0),(D,0)],t)
  ex,ey,ez=[u+(v-u)*lift for u,v in zip(tray[:3],(px,py,1.501))];rx=-3+14*lift;rz=6+61*lift
  receiver.append([t,ex,ey,ez,rx,0,rz]);hx,hy=spin(ex,ey,rz,-.019,.025);hd=weight([(0,0),(7.63,0),(8.2,.46),(9.3,1),(43.2,1),(43.7,.78),(44.25,0),(D,0)],t)
  hands.append([t,hx,hy,ez-.004,hd])
  cx,cy=spin(ex,ey,rz,.108,.004)
  ax,ay,az=base[0]+.12,base[1]+.045,base[2]+.025
  def bent(u):
   return [ax+(cx-ax)*u+.085*sin(pi*u),ay+(cy-ay)*u+.077*sin(2*pi*u),az+(ez-.019-az)*u-(.042+.145*lift)*sin(pi*u)]
  for i,(name,out) in enumerate(curves.items()):
   r=bent(i/16);s=bent((i+1)/16);dx,dy,dz=[yy-xx for xx,yy in zip(r,s)];magn=max(.001,sqrt(dx*dx+dy*dy+dz*dz))
   out.append([t,*r,degrees(acos(max(-1,min(1,dz/magn)))),0,degrees(atan2(dx,-dy)),magn+.0011])
 p['call_phone_receiver']=tr(*rnd(receiver))
 for name,out in curves.items():p[name]={'transform':rnd(continuous_azimuth(out)),'visible':[[0,0],[8.7,0],[9,1],[43.4,1],[43.8,0],[D,0]]}
 p['call_phone_coil']['visible']=[[0,1],[8.7,1],[9,0],[43.4,0],[43.8,1],[D,1]]
 hold(a['denis'],'r',hands,[[0,.03],[8.2,.28],[9.3,.59],[43.2,.58],[43.7,.36],[44.25,.04],[D,.04]])
 seat='denis' if tag=='d' else 'vera';c=[]
 for t in sorted({i/2 for i in range(90)}|{x[0] for x in CAM[tag]}|{12,30,36.3,44.5}):
  if t==0:c.append([0,*clip['camera'][-1][1:]]);continue
  x,y,_=at(a[seat]['root'],t);u,v,w,mm=at(CAM[tag],t)
  if tag=='v' and (10.4<=t<=12 or 35<=t<=39.1):u,v,z=at(p['call_phone_receiver']['transform'],t)[:3];w=z+.017
  q=max(.001,hypot(u-x,v-y));z=1.53 if tag=='d' else 1.49;c.append([t,x+.29*(u-x)/q,y+.29*(v-y)/q,z,u,v,w,mm])
 return a,p,rnd(c)

def hearth(tag):
 f=[
  (0,-1.23,-.81,1.38,-.31,.31,.965,40),(3,-1.18,-.78,1.31,-.27,.31,.989,41),(7,-1.07,-.73,1.246,-.15,.31,1.009,42),(12,-1.02,-.70,1.216,-.02,.31,1.038,43),(16,-1.01,-.66,1.225,.17,.31,1.009,43),(18,-1.0,-.65,1.229,.25,.31,.999,42)
 ] if tag=='d' else [
  (0,1.10,-.53,1.37,.35,.34,.932,40),(3,1.04,-.51,1.32,.26,.33,.978,41),(7,.91,-.56,1.26,.19,.32,1.009,40),(12,.87,-.57,1.25,.02,.31,1.026,42),(16,.85,-.59,1.23,-.11,.31,1.016,43),(18,.85,-.595,1.233,-.20,.31,1.00,42)
 ]
 return dict(version=1,clock='shot',baked=True,duration=18,camera=[list(q) for q in f],actors={'denis':dict(root=[[0,0,-12,0],[18,0,-12,0]],visible=[[0,0],[18,0]])},props={})
def make(root=ROOT):
 root=Path(root);gr={};cat=load(root/'art/units/E10.json')['shots'];det=V+'e10_call_home_room.glb';m=nook();m.emit(root/det);inject(root/det);family=V+'e10_home_bridge.glb';home().emit(root/family)
 for tag,(x,y,z,prev) in [('d',('01','03','05','05')),('v',('02','04','06','06'))]:
  ref=cat['E10.S03.P'+prev];a,p,c=rv(load(root/ref['clip']),tag)
  for no,b,e in [(x,0,12),(y,12,30),(z,30,44.5)]:
   clip=V+'clips/ce10s04p'+no+'.json'
   if no==y:
    dump(root/clip,hearth(tag));gr['E10.S04.P'+no]=dict(set='reading_hall',setup='measured',model=family,cast=[dict(role='denis',model=V+MODELS['denis']+'.glb')],clip=clip,familyCallCut='home_denis')
   else:
    dump(root/clip,dict(version=1,clock='shot',baked=True,duration=e-b,camera=window(c,b,e),actors=window(a,b,e),props=window(p,b,e)))
    gr['E10.S04.P'+no]=dict(set=ref['set'],setup='measured',model=ref['model'],dressing={'model':det},cast=ref['cast'],clip=clip,familyCallCut='home_denis')
 merge(root,'E10',dict(schema=1,shots=gr),gr,replace=True)
if __name__=='__main__':make()
