"""E09.S05 ordinary D-inside / both-safe handoff and independent lenses.
The lightweight empty notice frame lands only on abandoned paper, not the living cast or role records.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import math
from e02_street_reels import load,rig,hand,tr,write as dump
from e04_balance import bake
from e09_print_set import ROOT,V
from e09_exit_props import bits,bridge
from merge_unit import write as merge
PREV={'d':('15','01','09'),'v':('16','02','10')}
LAMP0=(3.285,-.628,1.012);FRAME=(2.136,-1.682,.038);LEAF=(2.143,-2.729,.017)
def rnd(vec):return [round(float(x),6) for x in vec]
def f(seq,t):
 for a,b in zip(seq,seq[1:]):
  if t<=b[0]:
   u=max(0,(t-a[0])/(b[0]-a[0]));q=u*u*(3-2*u);return [x+(y-x)*q for x,y in zip(a[1:],b[1:])]
 return seq[-1][1:]
def copy_end(q,t):
 if isinstance(q,dict):return {k:copy_end(v,t) for k,v in q.items()}
 if isinstance(q,list) and q and isinstance(q[0],list) and isinstance(q[0][0],(int,float)):return [[0,*q[-1][1:]],[t,*q[-1][1:]]]
 return q
def handlock(a,side,track,grip):
 hand(a,side,[rnd(k) for k in track],grip);a['hands'][side]['pad']='palm_locked'
def body(previous,picks,dur,neck):
 a={}
 for i,(name,old) in enumerate(previous.items()):
  if name not in picks:
   a[name]=copy_end(old,dur);continue
  path=[(0,*old['root'][-1][1:]),*picks[name]];base=old.get('neck',[[0,0,0,0]])[-1][1:];sp=old.get('spine',[[0,0,0,0]])[-1][1:];d=old.get('drop',[[0,0]])[-1][1]
  poses=[(0,*base),*neck.get(name,[(dur*.4,5,14-i,.5),(dur*.7,6,-6+i,1),(dur,2,-1+i,0)])]
  b=rig(path,poses,[(0,*sp),(dur*.35,7,0,1.2),(dur*.61,8,-2,1.1),(dur,4,0,0)],[(0,d),(dur*.4,-.038),(dur*.65,-.072),(dur,-.060)])
  bake(b,dur,{k:tuple(v[-1][1:]) for k,v in old.get('feet',{}).items()} or None);a[name]=b
 return a
def opening(src):
 A=src['actors'];P=src['props'];a=body(A,{
  'denis':[(1.5,3.15,-2.47,150),(2.65,3.05,-2.26,151),(4.1,2.85,-1.79,174),(6.1,2.85,-1.77,173),(8,2.85,-1.77,173)],
  'vera':[(1.18,3.47,-.74,-41),(2.1,3.39,-.75,-19),(3.8,3.00,-.84,-7),(4.65,2.895,-.887,-8),(8,2.895,-.887,-8)],
  'older':[(2.4,3.85,-2.19,-27),(4.75,3.65,-2.17,-40),(6.4,3.51,-2.135,-98),(8,3.47,-2.115,-99)]},8,{
  'denis':[(1.6,5,-12,0),(3.72,10,7,1),(5.65,13,-10,0),(7.13,7,0,1),(8,3,-4,-1)],
  'vera':[(1.31,7,11,0),(2.44,15,-9,0),(4.25,14,2,-2),(6.28,13,9,0),(8,8,7,0)]})
 p=copy_end(P,8);times=sorted({i/8 for i in range(65)}|{.56,1.4,1.77,2.1,3.20,4.27,5.1,6.53,7.36})
 lamp=[(0,*LAMP0,0,0,180),(1.60,*LAMP0,0,0,180),(2.04,3.294,-.669,1.105,9,0,159),(2.92,3.194,-.751,1.139,12,0,157),(4.25,3.029,-.916,1.195,8,3,155),(5.6,3.00,-.952,1.213,4,2,168),(6.81,3.032,-.955,1.196,6,-1,167),(7.31,3.026,-.966,1.180,4,0,169),(8,3.027,-.969,1.177,4,0,170)]
 L=[];V1=[];V2=[];D=[]
 for t in times:
  x,y,z,rx,ry,rz=f(lamp,t);L.append((t,x,y,z,rx,ry,rz))
  v=f([(0,.42),(.55,0),(1.02,0),(1.63,1),(8,1)],t)[0]
  start=A['vera']['hands']['l']['keys'][-1][1:4];blend=f([(0,0),(.62,0),(1.55,1),(8,1)],t)[0]
  V1.append((t,*[q+(r-q)*blend for q,r in zip(start,[x,y+.002,z+.105])],v))
  weight=f([(0,0),(3.72,0),(4.9,1),(8,1)],t)[0]
  D.append((t,2.800,-1.411,1.269,weight));V2.append((t,2.827,-1.364,1.294,weight))
 handlock(a['vera'],'l',V1,[[0,A['vera']['hands']['l']['grip'][-1][1]],[1.68,.64],[6.79,.61],[8,.58]]);handlock(a['vera'],'r',V2,[[0,0],[4.8,.26],[8,.29]]);handlock(a['denis'],'l',D,[[0,0],[4.91,.26],[8,.33]])
 d=A['denis']['hands']['r'];r0=d['keys'][-1][1:];handlock(a['denis'],'r',[(0,*r0),(.39,*r0[:3],0),(8,*r0[:3],0)],[[0,d['grip'][-1][1]],[.44,0],[8,0]])
 p['p09_exit_lamp']=tr(*L);p['p09_exit_frame']=tr((0,*FRAME),(8,*FRAME));p['p09_exit_leaf']=tr((0,*LEAF),(8,*LEAF));return a,p
def after(prior,oldProps):
 a=body(prior,{
  'denis':[(.57,2.94,-1.82,161),(1.30,2.94,-1.94,118),(2.87,2.95,-1.98,115),(4.4,2.91,-2.00,128),(6.8,2.98,-1.90,146),(8.64,3.01,-1.88,152),(10,3.02,-1.87,151)],
  'vera':[(1.0,2.90,-.834,-9),(2.12,2.96,-.798,-17),(4.1,3.13,-.73,-34),(5.65,3.28,-.73,-52),(7.9,3.45,-.720,-54),(10,3.48,-.706,-54)],
  'older':[(1.2,3.39,-2.102,-91),(2.45,3.10,-2.083,-85),(3.20,2.84,-1.935,-124),(5.20,2.70,-1.643,-174),(6.5,2.733,-1.327,173),(7.9,2.738,-1.022,162),(9.5,2.785,-.692,162),(10,2.807,-.66,157)]},10,{})
 p=copy_end(oldProps,10)
 # The leaf *in the existing doorway* remains open. A different post at the side falls only on the abandoned paper.
 arc=[(0,0),(1.12,0),(1.25,9),(1.42,31),(1.53,64),(1.64,91),(1.76,85),(2.04,92),(2.44,91),(10,91)]
 p['p09_exit_frame']=tr(*[(t,*FRAME,ang,0,0) for t,ang in arc]);p['p09_exit_leaf']=tr((0,*LEAF),(1.643,*LEAF),(1.8,LEAF[0]+.02,LEAF[1]-.02,LEAF[2]+.021,3,0,-8),(2.3,LEAF[0]+.02,LEAF[1]-.035,LEAF[2],0,0,-11),(10,LEAF[0]+.02,LEAF[1]-.035,LEAF[2],0,0,-11))
 o=oldProps['p09_exit_lamp']['transform'][-1][1:7]
 lamp=[(0,*o),(.76,3.022,-.944,1.17,8,0,163),(1.64,3.048,-.896,1.168,7,0,147),(3.46,3.16,-.845,1.203,14,1,152),(5.43,3.48,-.816,1.212,9,0,143),(7.33,3.63,-.807,1.194,6,0,129),(10,3.68,-.792,1.185,2,0,131)]
 L=[];V=[];D=[];Q=[];O=[]
 for t in sorted({i/8 for i in range(81)}|{q[0] for q in lamp+arc}):
  x,y,z,rx,ry,rz=f(lamp,t);L.append((t,x,y,z,rx,ry,rz));V.append((t,x,y+.002,z+.105,1))
  w=f([(0,1),(.48,1),(1.36,0),(10,0)],t)[0];v=f([(0,1),(.42,1),(1.06,0),(5.63,0),(6.59,.66),(7.44,1),(8.93,1),(9.72,0),(10,0)],t)[0]
  D.append((t,2.800,-1.411,1.269,w))
  pos=f([(0,2.827,-1.364,1.294),(1.2,2.83,-1.33,1.288),(6.4,2.9,-1.19,1.194),(7.8,2.92,-1.04,1.21),(9.4,3.04,-.83,1.22),(10,3.0,-.725,1.214)],t)
  Q.append((t,*pos,v));O.append((t,pos[0]-.050,pos[1]-.061,pos[2]-.028,max(0,(v-.08)/.92) if t>=5.6 else 0))
 handlock(a['denis'],'l',D,[[0,.33],[1.4,0],[10,0]])
 handlock(a['vera'],'r',Q,[[0,.29],[1.2,0],[6.3,.16],[8.6,.24],[10,0]])
 handlock(a['vera'],'l',V,[[0,.58],[7.81,.50],[10,.54]])
 handlock(a['older'],'l',O,[[0,0],[6.02,0],[7.48,.21],[8.91,.24],[10,0]])
 p['p09_exit_lamp']=tr(*L);return a,p
def camera(role,prior,duration):
 s=prior['camera'][-1][1:];op=duration==8
 table={
 ('d',True):([(0,*s[:3]),(2.28,3.28,-2.29,1.552),(4.12,2.82,-1.80,1.49),(6.3,2.79,-1.73,1.543),(8,2.798,-1.72,1.550)],[(0,*s[3:]),(1.37,3.40,-1.69,1.36,31),(3.4,2.88,-1.21,1.31,34),(5.3,2.85,-1.31,1.33,36),(7.1,2.89,-1.03,1.47,31),(8,2.91,-.931,1.446,31)]),
 ('v',True):([(0,*s[:3]),(1.80,3.40,-.928,1.54),(3.54,2.99,-.92,1.55),(5.2,2.87,-.989,1.568),(8,2.864,-1.005,1.57)],[(0,*s[3:]),(1.9,3.22,-.684,1.20,28),(3.7,2.93,-1.31,1.32,28),(5.8,2.83,-1.45,1.28,29),(6.85,2.84,-1.5,1.342,29),(8,2.83,-1.5,1.352,29)]),
 ('d',False):([(0,*s[:3]),(1.47,2.906,-1.85,1.52),(3.5,2.93,-1.88,1.53),(6.21,2.975,-1.832,1.56),(10,2.97,-1.78,1.57)],[(0,*s[3:]),(1.64,2.139,-2.431,.538,28),(2.71,2.145,-2.628,.14,29),(4.07,2.79,-1.68,1.35,27),(6.45,2.79,-1.29,1.29,28),(8.29,2.76,-.88,1.36,27),(10,2.87,-.61,1.40,26)]),
 ('v',False):([(0,*s[:3]),(2.0,2.89,-.947,1.575),(4.0,3.09,-.832,1.59),(6.42,3.24,-.856,1.56),(8.78,3.32,-.835,1.584),(10,3.38,-.836,1.588)],[(0,*s[3:]),(1.51,2.65,-1.67,1.21,29),(3.37,2.86,-1.61,1.30,28),(6.38,2.745,-1.32,1.30,29),(7.67,2.86,-1.12,1.24,34),(8.99,2.87,-.85,1.355,29),(10,2.82,-.67,1.434,28)])}
 e,l=table[(role,op)]
 return [rnd([t,*f(e,t),*f(l,t)]) for t in sorted({i/4 for i in range(duration*4+1)}|{k[0] for k in e+l})]
def pair(root,src,records,dur,a,p):
 out={};clips={}
 for role,(raw,view,num) in records.items():
  g={k:v for k,v in raw.items() if k not in ('performances','variantOnly','clip','portraits')}
  g['dressing']={'model':V+'e09_exit_'+role+'.glb'}
  name='E09.S05.P'+num;file=V+'clips/e09_exit_p'+num+'.json';physical={**{k:copy_end(v,dur) for k,v in view['props'].items()},**{k:v for k,v in p.items() if k.startswith('p09_exit_')}}
  score=dict(version=1,clock='shot',baked=True,duration=dur,camera=camera(role,view,dur),actors=a,props=physical)
  dump(root/file,score);g['clip']=file;out[name]=g;clips[role]=score
 return out,clips
def create(root=ROOT,src=None):
 root=Path(root);src=Path(src or root);u=load(src/'art/units/E09.json')['shots'];R={}
 with TemporaryDirectory() as temp:
  addition=Path(temp)/'exit.glb';bits().emit(addition)
  for role,(prev,op,_) in PREV.items():
   g=u['E09.S04.P'+prev];p=src/g['performances']['ID']['clip'];raw=load(p)
   assert raw['duration']==16 and raw['props']['press_relief_flap']['transform'][-1][6]==78
   bridge(src/g['dressing']['model'],addition,root/(V+'e09_exit_'+role+'.glb'));R[role]=(g,raw,op)
 a,p=opening(R['d'][1]);out,clips=pair(root,src,R,8,a,p);a,p=after(a,p)
 q,C=pair(root,src,{role:(g,clips[role],PREV[role][2]) for role,(g,_,__) in R.items()},10,a,p);out.update(q)
 old=load(root/'art/units/E09.json')['shots'];assert all(k not in old or old[k].get('clip')==v['clip'] for k,v in out.items())
 merge(root,'E09',{'schema':1,'shots':out},out,replace=True)
if __name__=='__main__':
 import sys
 create(*sys.argv[1:])
