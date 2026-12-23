"""E06.S02 40–56s, two role-local views of one stationary relief platform.
Build from the *incoming graded transfer*, never from a positional guess at 18s.
Rig contact points are measured in the production renderer on each true cut."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json,subprocess,math
from e02_street_reels import load,write
from e06_relief_square import ROOT,V,drizzle
from merge_unit import write as merge
from e06_wait_sling import append,add,mix
DUR=16
KEYS={'d':('05','09','denis'),'v':('06','10','vera')}
PHASE=[(0,0),(.68,0),(1.85,.19),(3.2,1),(4.05,1),(5.4,1.58),(6.45,2),(7.65,2.13),(9.05,2.86),(9.8,3),(16,3)]
def rnd(q):return [round(float(v),5) for v in q]
def calc(seq,t):
 i=next((k for k in range(len(seq)-1) if t<seq[k+1][0]),len(seq)-1)
 if i==len(seq)-1:return seq[i][1:]
 a,b=seq[i],seq[i+1];p=(t-a[0])/(b[0]-a[0]);f=p*p*(3-2*p);return mix(a[1:],b[1:],f)
def frozen(a):
 if isinstance(a,dict):return {k:frozen(v) for k,v in a.items()}
 if isinstance(a,list) and a and isinstance(a[0],list) and isinstance(a[0][0],(int,float)):return [[0,*a[-1][1:]],[DUR,*a[-1][1:]]]
 return a
def held(a,side,track,grip):
 orig=a.setdefault('hands',{}).get(side,{})
 a['hands'][side]=dict(space='world',pad='palm_locked',keys=track,grip=grip)
def pose(root,file,grant):
 with TemporaryDirectory() as temp:
  gf=Path(temp)/'grant.json';write(gf,grant)
  ret=subprocess.check_output(['node',str(Path(__file__).with_name('e06_wait_pose.mjs')),str(root),str(file),str(gf),'anton','porterb'],text=True)
 return {k:v[0] for k,v in json.loads(ret).items()}
def aim(source,role,near,handle,edge,mark,ripple):
 # Begin on the preceding *real* lens even when the join is entered by a seek.
 first=source['camera'][-1][1:];eye=first[:3];face=add(near,[.03,-.01,.12]);sg=1 if role=='denis' else -1
 if role=='denis':
  comp=[(0,*first[3:]),(1.7,*mix(near,handle,.43),32),(3.8,*mix(face,near,.38),36),(7.1,*near,34),(9.7,*mix(handle,mark,.50),32),(11.3,*mark,40),(13.65,*mix(near,handle,.63),33),(16,*mix(near,handle,.57),31)]
 else:
  comp=[(0,*first[3:]),(2.4,*mix(near,edge,.60),34),(5.8,*edge,33),(8.2,*mix(handle,ripple,.53),28),(11.6,*ripple,40),(14.3,*ripple,43),(16,*mix(handle,ripple,.62),30)]
 frame=[]
 for t in sorted({i/4 for i in range(65)}|{v[0] for v in comp}):
  p=min(1,t/1.1);x,y,z=eye;shake=p*math.sin(math.pi*t/DUR)
  h=.009*shake*math.sin(1.62*t+.2*sg);look=calc(comp,t)
  frame.append(rnd([t,x+.043*shake*sg,y+.032*shake,z+h,*look]))
 return frame
def compile_one(root,source_root,tag,source,grant,landmarks,outdir):
 a,p=frozen(source['actors']),frozen(source['props']);harbor=p['shelter_folded_platform']['transform'][0];cx,cy=harbor[1:3]
 if not (abs(harbor[6])<.001 and abs(cx-.44)<.006 and abs(cy-4.0)<.025):raise ValueError('not the approved 40s transfer platform cut')
 ant=a['anton'];who=landmarks['anton'];hlp=landmarks['porterb']
 # Left shoulder, palm on the side toward the helper, far edge held continuously by porter B, no released prop affecting gameplay.
 rp=ant.get('hands',{}).get('r',{}).get('keys',[[0,0,0,0,0]])[0];rail=[cx+.43,cy-.37,.839]
 from e06_cart_grip import SIDE,FINGERS
 target=[rail[0],rail[1],rail[2]+.016];h=ant.get('hands',{}).get('r',{})
 if h.get('digitPose',{}).get('joints')==FINGERS:target=[a+b for a,b in zip(target,SIDE)]
 if rp[-1]<.90 or math.dist(rp[1:4],target)>.051:raise ValueError('Anton right palm must start on the published handle')
 left=who['shoulder_l'];right=who['shoulder_r'];dx=left[0]-right[0];dy=left[1]-right[1];r=math.hypot(dx,dy);lateral=[dx/r,dy/r,0]
 def off(anchor,side,front,z):return add(anchor,[lateral[0]*side+lateral[1]*front,lateral[1]*side-lateral[0]*front,z])
 shoulder=off(left,.033,.025,.045)
 states=[shoulder,off(shoulder,.072,.062,.015),off(shoulder,.155,.095,-.142),off(shoulder,.245,.11,-.310)]
 hside=min(['l','r'],key=lambda s:math.dist(hlp['palm_'+s],states[-1])+(10 if a['porterb'].get('hands',{}).get(s,{}).get('keys',[[0,0,0,0,0]])[0][-1]>.6 else 0))
 far=mix(hlp['palm_'+hside],hlp['shoulder_'+hside],.21)
 times=sorted({i/8 for i in range(129)}|{v[0] for v in PHASE});morph={k:[] for k in ('ease','clear','settle')};keys=[];helper=[];sgrip=[]
 for t in times:
  phase=calc(PHASE,t)[0];n=min(2,int(phase));lam=phase-n;anchor=mix(states[n],states[n+1],lam)
  for j,k in enumerate(morph,1):morph[k].append(rnd([t,max(0,1-abs(phase-j))]))
  # A left palm goes up to the open outside loop, slides with it, then withdraws.
  weight=calc([(0,0),(.34,0),(1.6,1),(7.3,1),(8.8,.85),(10.1,.18),(11.2,0),(16,0)],t)[0]
  start=who['palm_l'];pt=mix(start,add(anchor,[0,.008,.004]),min(1,t/1.42))
  keys.append(rnd([t,*pt,weight]));helper.append(rnd([t,*far,min(1,t/.42)]));sgrip.append(rnd([t,.65*weight]))
 p['relief_wet_sling']={'morph':morph};held(ant,'l',keys,sgrip);held(a['porterb'],hside,helper,[[0,.20],[.6,.51],[DUR,.51]])
 # A slight muscle-led shoulder recoil and asymmetric breath, not sliding root motion.
 for i,(name,actor) in enumerate(a.items()):
  for key,mult in [('neck',1),('spine',.42)]:
   base=actor.get(key,[[0,0,0,0]])[0][1:];out=[]
   for t in [0,.45,1.3,2.4,3.8,5.1,6.6,7.8,9.25,10.8,12.4,13.8,15.2,16]:
    env=math.sin(math.pi*t/DUR);m=1 if name in ('anton','porterb','denis','vera') else .34;w=mult*m*env
    out.append(rnd([t,base[0]+w*(math.sin(t*1.50+i)*1.5+(1.6 if name=='anton' and t<8 else 0)),base[1]+w*math.sin(t*.74+i*.91)*3.1,base[2]+w*math.cos(t*.98+i)*1.7]))
   actor[key]=out
 # A drop hits the folded, wet support after the two radio lines, not tied to footsteps.
 ripple=[cx+.63,cy+.05,.007];ring=[];vis=[]
 for t in [0,5.28,5.30,5.48,5.76,6.12,6.13,11.67,11.69,11.92,12.16,12.55,12.56,14.14,14.16,14.37,14.61,14.99,15,16]:
  age=min([t-x for x in (5.30,11.69,14.16) if x<=t],default=10)
  vis.append(rnd([t,float(age<.85)]));ring.append(rnd([t,*ripple,0,0,0,.07+.86*min(age/.85,1)]))
 p['relief_ripple']={'visible':vis,'transform':ring};p.update(drizzle(82,16))
 # A role cannot acquire the other role's private dressing or previous private card.
 view=KEYS[tag];outid='E06.S02.P'+view[1];detail='e06_wait_'+tag+'.glb';clipname='ce06s02p'+view[1]+'.json'
 append(source_root/grant['dressing']['model'],outdir/detail,states,far,1 if dx>0 else -1,(cx,cy))
 cam=aim(source,view[2],shoulder,rail,far,p['wash_mark']['transform'][0][1:4],ripple)
 clip=dict(version=1,clock='shot',baked=True,duration=DUR,camera=cam,actors=a,props=p)
 write(outdir/'clips'/clipname,clip)
 gr=dict(grant,dressing={'model':V+detail},clip=V+'clips/'+clipname)
 return outid,gr
def create(root=ROOT,source_root=None):
 root=Path(root);source_root=Path(source_root or root);grants=load(source_root/'art/units/E06.json')['shots'];outputs={};outdir=root/V
 for tag,(before,after,_) in KEYS.items():
  g=grants['E06.S02.P'+before];file=source_root/g['clip'];d=load(file)
  assert d['duration']==22
  k,v=compile_one(root,source_root,tag,d,g,pose(source_root,file,g),outdir);outputs[k]=v
 merge(root,'E06',dict(schema=1,shots=outputs),outputs)
if __name__=='__main__':
 import sys
 create(*sys.argv[1:])
