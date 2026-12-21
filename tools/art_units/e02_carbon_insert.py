"""Origination of E02.S05.P05/P06. One continuous wet-sleeve/copy catch; two privately dressed canvases.
The only new runtime symbols are the two eight-second art grants. Story, save, outcomes and dialogue are not reauthored here."""
from pathlib import Path
from copy import deepcopy
from math import sin,cos,radians
import json
from e02_street_reels import rig,rows,hand,write
from e04_reels import at
from e04_balance import bake
from merge_unit import write as merge
ROOT=Path(__file__).resolve().parents[2];V='assets/visual/'
def cut(table,t):return at(table,t)
def load(p):return json.loads(Path(p).read_bytes())
def tail(d):return deepcopy(d[-1][1:])
def aff(p,xyz):
 x,y,z,rx,ry,rz,*_=p;u,v,h=xyz;a,b,c=map(radians,(rx,ry,rz));v,h=v*cos(a)-h*sin(a),v*sin(a)+h*cos(a);u,h=u*cos(b)+h*sin(b),-u*sin(b)+h*cos(b)
 return (x+cos(c)*u-sin(c)*v,y+sin(c)*u+cos(c)*v,z+h)
def track(*a):return {'transform':[[t,x,y,z,rx,ry,rz,1]for t,x,y,z,rx,ry,rz in a]}
def prev(root):
 q=load(root/'art/units/E02.json')['shots'];return load(root/q['E02.S05.P01']['performances']['R1']['clip'])
def wkeys(q):return [tuple(i[:7]) for i in q['transform']]
def materials(pr):
 p={k:{'transform':[[0,*tail(pr[k]['transform'])]]} for k in ('s05_sleeve','s05_folder','s05_fieldboard','s05_marker','room_docket')}
 p.update(s05_table={'visible':[[0,1]]},decision_note={'visible':[[0,0]]})
 f=(0,*p['s05_folder']['transform'][0][1:7]);sl=(0,*p['s05_sleeve']['transform'][0][1:7])
 folder=[f,(1.18,*f[1:]),(1.63,-1.728,.437,.982,1,0,-4),(2.02,-1.733,.457,.995,5,-1,-5),(2.32,-1.745,.476,1.008,8,-2,-6),(2.64,-1.755,.491,1.016,10,-2,-6),(2.91,-1.759,.487,1.016,8,-1,-5),(3.25,-1.752,.477,1.006,6,-1,-5),(3.74,-1.751,.458,.998,3,0,-5),(4.36,-1.749,.451,.984,1,0,-4),(4.73,-1.749,.451,.978,0,0,-4),(8,-1.749,.451,.978,0,0,-4)]
 sleeve=[sl,(.77,*sl[1:]),(1.13,-1.766,.677,.980,-5,0,-175),(1.54,-1.752,.679,1.032,-15,-1,-174),(1.92,-1.740,.688,1.090,-26,-2,-174),(2.26,-1.736,.693,1.122,-34,-2,-174),(2.62,-1.733,.699,1.139,-36,-2,-175),(3.07,-1.724,.711,1.130,-28,-1,-178),(3.56,-1.700,.732,1.09,-16,0,-180),(4.12,-1.684,.730,1.018,-6,0,-184),(4.55,-1.683,.714,.971,0,0,-186),(4.77,-1.683,.709,.966,0,0,-186),(8,-1.683,.709,.966,0,0,-186)]
 # Beginning at 2.64 seconds the folder moves WITH the front edge, then lets the paper slide along its own plane.
 # Only the left, uncurled corner lands first; the waving right corner carries the real printed triangles.
 rel=[(2.64,.008,.150,17.0,.0174),(2.84,.004,.119,14.4,.0152),(3.03,-.001,.090,10.6,.0105),(3.25,-.004,.065,8,.0105),(3.53,-.006,.027,5.3,.0105),(3.86,-.008,.022,3.8,.0105),(4.22,-.008,.018,3,.0105),(8,-.008,.018,3,.0105)]
 def supported(t):
  f=cut(folder,t);dx,dy,pitch,lead=cut(rel,t);h=lead+.067*sin(radians(pitch));return (*aff(f,(dx,dy,h)),f[3]+pitch,f[4],f[5])
 join=supported(2.64)
 paper=[(0,-1.771,.680,.973,0,0,4),(.77,-1.771,.68,.973,0,0,4),(1.13,-1.768,.681,.987,5,0,5),(1.54,-1.754,.677,1.04,15,1,6),(1.92,-1.746,.666,1.086,26,2,6),(2.13,-1.746,.66,1.095,30,1,1),(2.29,-1.746,.649,1.092,29,0,-4),(2.44,-1.746,.642,1.081,26,-1,-6),(2.64,*join)]
 tset=sorted({*[round(i/16,5) for i in range(129)],*[x[0] for x in folder+sleeve+paper+rel],2.65})
 carbon=[(t,*(cut(paper,t) if t<2.64 else supported(t)))for t in tset]
 p['s05_folder']=track(*folder);p['s05_sleeve']=track(*sleeve);p['s05_carbon']=track(*carbon);p['s05_carbon']['morph']={'curl':rows((0,.015),(.75,.015),(1.35,.10),(1.90,.32),(2.24,.47),(2.64,.71),(2.94,.88),(3.25,1),(3.50,.75),(3.83,.56),(4.25,.25),(4.7,.32),(5.20,.12),(5.64,.16),(6.13,.061),(6.62,.073),(7.22,.034),(8,0))}
 return p,folder,sleeve
def act(old,who,root,neck,spine,drop):
 o=old['actors'][who];a=rig([(0,*tail(o['root'])),*root],[(0,*tail(o['neck'])),*neck],[(0,*tail(o['spine'])),*spine],[(0,*tail(o['drop'])),*drop])
 bake(a,8,{k:tail(v) for k,v in o['feet'].items()})
 return a
def arm(o,a,side,path,off,begin,end,approach,release,grip=.52):
 oldh=o['hands'][side];ts=sorted({begin,end,*[x[0]for x in path if begin<x[0]<end],*[i/12 for i in range(1,97)if begin<i/12<end]})
 tr=[(0,*tail(oldh['keys'])),*approach,*[(round(t,6),*aff(cut(path,t),off),1) for t in ts],*release]
 hand(a,side,rows(*tr),rows((0,tail(oldh['grip'])[0]),(max(.10,begin-.25),.17),(begin,grip),(end,grip),(min(8,end+.49),.17),(8,.14)))
 a['hands'][side]['pad']='palm_locked'
def cast(old,folder,sleeve):
 d=act(old,'denis',[(.62,-1.805,1.012,17),(1.40,-1.807,.963,14),(2.32,-1.816,.951,12),(3.26,-1.834,.950,9),(4.35,-1.831,.962,6),(5.68,-1.838,1.018,-1),(7.24,-1.831,1.027,4),(8,-1.831,1.027,5)],
 [(.73,16,5,1),(1.46,22,10,1),(2.23,23,3,2),(2.64,28,5,0),(3.08,24,3,-1),(3.85,20,7,-1),(4.42,19,3,2),(5.28,24,-4,1),(6.17,21,6,0),(7.21,17,-3,1),(8,17,-2,0)],
 [(.75,8,2,1),(1.52,20,4,0),(2.52,24,3,1),(3.41,22,-2,1),(4.53,26,-2,1),(5.39,18,-2,-1),(6.63,11,2,1),(8,9,2,1)],[(.52,-.036),(1.18,-.171),(1.47,-.228),(2.43,-.219),(3.60,-.228),(4.58,-.249),(5.75,-.10),(6.8,-.031),(8,-.028)])
 v=act(old,'vera',[(.42,-1.079,.911,-93),(.84,-1.239,.994,-66),(1.33,-1.245,1.001,-66),(2.28,-1.240,1.008,-67),(3.13,-1.244,1.012,-71),(4.51,-1.224,1.002,-69),(5.85,-1.116,.995,-81),(7.10,-1.068,.959,-101),(8,-1.065,.954,-99)],
 [(.48,13,-8,0),(1.18,20,-7,1),(1.94,15,-9,0),(2.49,18,-3,1),(3.28,23,-7,1),(4.16,19,-3,-1),(5.25,20,7,0),(6.10,13,9,1),(7.20,13,2,-1),(8,16,-2,0)],
 [(.61,10,-3,1),(1.38,23,-6,1),(2.24,21,-4,0),(3.20,20,-5,1),(4.34,26,-3,-1),(5.07,16,-3,0),(6.28,11,1,1),(8,8,0,-1)],[(.31,-.033),(.78,-.221),(1.23,-.231),(2.55,-.135),(3.66,-.134),(4.46,-.221),(5.52,-.085),(6.5,-.029),(8,-.020)])
 arm(old['actors']['denis'],d,'r',folder,(-.139,.053,-.003),1.38,4.76,[(.42,-1.814,.827,1.061,.61),(.89,-1.862,.622,1.001,.91),(1.16,-1.868,.545,.984,.96)],[(5.07,-1.894,.545,1.014,.96),(5.54,-1.935,.646,1.046,.82),(6.23,-1.974,.783,1.08,.46),(6.97,-1.972,.926,1.011,0),(8,-1.955,.944,1.003,0)],.49)
 arm(old['actors']['denis'],d,'l',folder,(.13,.052,-.003),1.58,4.82,[(.48,-1.546,.664,1.026,.62),(.96,-1.578,.574,.996,.90),(1.3,-1.596,.534,.984,.96)],[(5.17,-1.602,.587,1.019,.94),(5.77,-1.583,.720,1.076,.65),(6.66,-1.589,.851,1.041,.32),(7.16,-1.65,.954,.987,0),(8,-1.649,.955,.987,0)],.41)
 arm(old['actors']['vera'],v,'r',sleeve,(-.110,-.054,.003),.84,4.8,[(.34,-1.42,.508,1.030,.60),(.58,-1.521,.653,1.01,.92),(.731,-1.602,.713,.987,.98)],[(5.16,-1.547,.761,.999,.92),(5.74,-1.48,.813,1.064,.72),(6.32,-1.364,.885,1.05,.48),(7.21,-1.25,1.03,.96,0),(8,-1.225,1.04,.95,0)],.47)
 # The old left hand has zero influence at the cut. Its dormant coordinates were at the car;
 # immediately use her actual local rest, rather than a weighted interpolation from a distant door.
 lh=old['actors']['vera']['hands']['l'];copy=deepcopy(old['actors']['vera']);copy['hands']['l']['keys'][-1]=[19,-1.133,.739,1.01,0]
 arm(copy,v,'l',sleeve,(-.049,-.067,.006),1.01,4.81,[(.35,-1.31,.738,1.042,.50),(.64,-1.56,.714,1.015,.87),(.84,-1.653,.721,.994,.97)],[(5.20,-1.597,.672,1.006,.91),(5.74,-1.462,.679,1.07,.75),(6.41,-1.296,.764,1.063,.52),(7.23,-1.175,.829,.964,0),(8,-1.159,.836,.96,0)],.36)
 return {'denis':d,'vera':v}
def make(root=ROOT):
 root=Path(root);before=prev(root);p,f,sl=materials(before['props']);a=cast(before,f,sl)
 cameras=load(root/'tests/client/authoring/e02_s05_cameras.json')['tracks'];patch={'schema':1,'shots':{}};re={}
 for n,seat in [(5,'denis'),(6,'vera')]:
  sid='E02.S05.P0'+str(n);path=V+'clips/e02_carbon_p0'+str(n)+'.json';cam=cameras[sid]['camera']
  patch['shots'][sid]={'set':'night_duty','setup':'measured','model':V+'e02_intake_bay.glb','dressing':{'model':V+'e02_s05_copy_'+seat[0]+'.glb'},'cast':[{'role':name,'model':V+model+'.glb'} for name,model in [('denis','actor01'),('vera','actor02')]],'clip':path}
  re[path]={'version':1,'clock':'shot','duration':8,'camera':cam,'actors':a,'props':p}
 return patch,re
def emit(root=ROOT):
 root=Path(root);p,clips=make(root)
 for src,c in clips.items():write(root/src,c)
 merge(root,'E02',p,p['shots'])
if __name__=='__main__':emit()
