"""E10.S03 P: approved folded reply and separate opaque photographic sleeve.
The active host did not verify the official record. No checked stamp, likeness,
family detail or real contact is embedded. The saved source/camera boundaries stay exact.
"""
import json
from pathlib import Path
from math import sin,cos,radians,pi,hypot
from e02_street_reels import load,write,tr
from e04_reels import at
from e10_quiet_call import ROOT,V,recess,inject,hold,spin,weight,rnd
from merge_unit import write as merge
D=13.
TIME=sorted({i/6 for i in range(79)}|{.3,1.25,2.1,2.75,3.8,4.35,5.1,5.8,6.50,7.2,7.8,8.35,9.3,10.25,10.9,11.3,11.7,12.4,13})
def package():
 m=recess()
 # Both old affirmative glyph textures are actually absent, not merely hidden.
 for n in ('call_archive_still_safe','call_verified_marker'):
  for part in m.mesh.values():part.pop(n,None)
  m.maps.pop(n,None);m.mats.pop(n,None)
 for k,col,rough,metal in [('fold_pale','d1c6a9',.89,0),('fold_shade','af9f80',.91,0),('sleeve_worn','686c59',.87,0),('sleeve_seam','8a8872',.93,0),('cardback','b9b08e',.86,0),('clock_slate','738589',.32,.19),('clock_dim','8d8a6f',.55,.14)]:m.mat(k,col,rough,metal)
 B=m.box;Q=m.quad;T=m.tube
 # A report with two independent paper panels meeting along a visible hinge.
 for name,y in [('call_reply_fixed',-.074),('call_reply_fold',.074)]:
  for i in range(12):
   x=-.122+i*.0203;w=.0203
   for j in range(8):
    yy=y-.073+j*.0183;dy=.0183
    def p(x,y):return (x,y,.0028*sin(18*x+20*y)*(abs(y)/.147)**2+.0018)
    Q(name,'fold_pale' if i not in (0,11) else 'fold_shade',p(x,yy),p(x+w,yy),p(x+w,yy+dy),p(x,yy+dy))
    Q(name,'fold_shade',tuple(z-(.001 if k==2 else 0) for k,z in enumerate(p(x+w,yy))),tuple(z-(.001 if k==2 else 0) for k,z in enumerate(p(x,yy))),tuple(z-(.001 if k==2 else 0) for k,z in enumerate(p(x,yy+dy))),tuple(z-(.001 if k==2 else 0) for k,z in enumerate(p(x+w,yy+dy))))
  if y<0:T(name,'fold_shade',(-.117,-.002,.002),(.115,-.002,.002),.0014,7)
 # Real photographic stock presented only from the back; never a source image.
 n='call_photo_back';B(n,'cardback',(0,0,0),(.163,.105,.0047));B(n,'fold_shade',(0,0,-.0024),(.161,.103,.001))
 for x in (-.074,.074):T(n,'fold_shade',(x,-.045,.0027),(x,.044,.0027),.0015,8)
 n='call_photo_sleeve'
 B(n,'sleeve_worn',(0,0,-.005),(.197,.135,.009))
 for x in (-.096,.096):T(n,'sleeve_seam',(x,-.061,-.0028),(x,.065,-.0028),.0025,10)
 for i in range(13):
  x=-.090+i*.014;Q(n,'sleeve_worn',(x,.019,.000),(x+.014,.019,.000),(x+.014,.062,.007),(x,.062,.007))
  Q(n,'sleeve_worn',(x,-.030,.001),(x+.014,-.030,.001),(x+.014,-.064,.003),(x,-.064,.003))
 # Same visitor phone, different non-verifying face. A neutral timing indicator,
 # not paperwork, no numbers/written cue, verification badge or personal detail.
 n='call_visitor_device';B(n,'clock_slate',(0,0,.012),(.065,.112,.0021))
 for j in range(24):
  a=2*pi*j/24;b=2*pi*(j+1)/24;r=.013
  T(n,'clock_dim',(r*cos(a),.019+r*sin(a),.0133),(r*cos(b),.019+r*sin(b),.0133),.0011,7)
 T(n,'clock_dim',(0,.018,.0134),(.006,.026,.0134),.001,8)
 return m
REPORT=[(0,4.78,5.55,.904),(1.25,4.78,5.55,.904),(2.1,4.766,5.56,.915),(2.75,4.738,5.575,.983),(3.8,4.739,5.564,1.073),(4.35,4.74,5.56,1.083),(5.10,4.738,5.554,1.072),(5.8,4.762,5.558,1.012),(6.50,4.787,5.560,.934),(7.20,4.795,5.566,.906),(8.35,4.761,5.569,.897),(9.3,4.758,5.572,.885),(D,4.758,5.572,.881)]
FOLD=[(0,0),(2.75,0),(3.38,29),(3.8,55),(4.35,105),(5.1,151),(5.8,174),(6.5,179),(D,179)]
CARD=[(0,4.98,5.43,.919),(6.5,4.98,5.43,.919),(7.2,4.967,5.466,.946),(7.8,4.957,5.50,1.021),(8.35,4.971,5.526,1.080),(9.3,4.995,5.551,1.091),(10.25,5.001,5.551,1.035),(10.9,5.001,5.553,.973),(11.3,5.001,5.563,.920),(11.7,5.001,5.579,.902),(D,5.001,5.587,.898)]
SLEEVE=(5.001,5.596,.910)
def track(rows,ax=None):
 return tr(*rnd([[t,*at(rows,t),weight(ax,t) if ax else 0,0,0] for t in TIME]))
def blend(old,s,hand):
 # Keep first and last solved palm and finger values. No split second hand jump.
 for i in [0,-1]:
  _,*q=old['keys'][i];vals=hand['keys'][i];hand['keys'][i]=[vals[0],*q];hand['grip'][i]=[vals[0],old['grip'][i][1]]
def act(raw):
 a=raw['actors'];p=raw['props']
 original=json.loads(json.dumps(a))
 # Reverse archival attention: the two planes remain with the same actors but
 # the major reads a folded reply and moves it away before lifting the picture.
 a['major']['neck']=[[0,*original['major']['neck'][0][1:]],[2.1,13,-1,1],[2.75,22,-4,1],[3.8,24,2,1],[5.1,19,4,0],[6.5,11,0,1],[7.8,13,-17,1],[9.3,6,-14,2],[10.9,20,-12,1],[12.1,4,-7,0],[D,*original['major']['neck'][-1][1:]]]
 a['major']['spine']=[[0,*original['major']['spine'][0][1:]],[2.1,11,0,1],[3.8,16,2,1],[5.1,16,0,0],[6.5,12,2,-1],[7.8,16,-3,0],[9.3,14,-4,1],[10.9,20,-5,2],[12.1,4,-1,1],[D,*original['major']['spine'][-1][1:]]]
 a['major']['drop']=[[0,*original['major']['drop'][0][1:]],[2.1,-.068],[3.8,-.091],[5.1,-.078],[6.5,-.047],[7.8,-.064],[9.3,-.069],[10.9,-.115],[12.1,-.035],[D,*original['major']['drop'][-1][1:]]]
 a['archivist']['neck']=[[0,*original['archivist']['neck'][0][1:]],[2.1,3,7,-1],[4.35,6,9,1],[6.5,11,6,0],[7.8,15,-9,1],[9.3,16,-12,1],[10.9,10,-10,-1],[12.4,5,4,0],[D,*original['archivist']['neck'][-1][1:]]]
 p['call_reply_fixed']=track(REPORT);p['call_reply_fold']=track(REPORT,FOLD)
 for k in ('call_reply_fixed','call_reply_fold'):p[k]['visible']=[[0,1],[9.1,1],[9.4,0],[D,0]]
 p['call_photo_back']=track(CARD,[(0,1),(6.5,1),(7.8,-9),(9.3,-17),(10.9,-5),(11.7,2),(D,0)])
 p['call_photo_sleeve']=tr((0,*SLEEVE),(D,*SLEEVE))
 p['call_photo_back']['visible']=[[0,1],[11.3,1],[11.7,0],[D,0]]
 # Common copy has already been moved onto the desk when photographed material is tucked in.
 p['call_archive_folder']=track([(0,4.77,5.57,.891),(2.1,4.77,5.57,.891),(6.50,4.81,5.59,.898),(9.3,4.865,5.53,.899),(11.3,4.89,5.51,.902),(D,4.89,5.51,.902)])
 p['call_clip']=track([(0,4.69,5.59,.898),(1.25,4.69,5.59,.898),(3.8,4.62,5.67,.906),(7.8,4.565,5.637,.903),(9.3,4.53,5.6,.886),(D,4.53,5.6,.886)])
 p['call_display_glow']={'visible':[[0,1],[5.8,1],[5.88,0],[D,0]]}
 ls=[];rs=[];ts=[]
 for t in TIME:
  x,y,z=at(REPORT,t);phi=radians(weight(FOLD,t));dy=.105*cos(phi);dz=.105*sin(phi)
  want=weight([(0,0),(1.25,0),(2.1,.85),(2.75,1),(5.8,1),(6.5,.71),(7.2,.23),(7.8,0),(D,0)],t)
  ls.append([t,x+.079,y-.085,z+.017,want])
  xx,yy,zz=at(CARD,t);cw=weight([(0,0),(6.5,0),(7.2,.4),(7.8,1),(10.9,1),(11.3,.96),(11.7,.67),(12.4,0),(D,0)],t)
  own=weight([(0,0),(1.25,0),(2.1,.72),(2.75,1),(5.8,1),(6.5,.56),(7.2,0),(D,0)],t)
  switch=weight([(0,0),(6.5,0),(7.8,1),(D,1)],t)
  gp=(x-.061,y+dy,z+dz+.012);gk=(xx-.052,yy+.018,zz+.010)
  rs.append([t,*[u+(v-u)*switch for u,v in zip(gp,gk)],(1-switch)*own+switch*cw])
  # Archivist's other hand supports the sleeve mouth while the picture disappears face down inside.
  sx,sy,sz=SLEEVE;sw=weight([(0,0),(6.5,0),(7.8,.12),(8.35,.61),(9.3,.93),(11.7,.91),(12.4,0),(D,0)],t)
  ts.append([t,sx+.085,sy+.015,sz+.025,sw])
 for r,s,pts,g in [('major','l',ls,[[0,.03],[2.75,.39],[5.8,.42],[7.8,.09],[D,.03]]),('major','r',rs,[[0,.03],[2.75,.36],[5.8,.42],[7.2,.07],[7.8,.34],[10.9,.45],[11.7,.24],[D,.03]]),('archivist','r',ts,[[0,.03],[8.35,.30],[9.3,.41],[11.7,.33],[D,.06]])]:
  hold(a[r],s,pts,g)
  if s in original[r].get('hands',{}):blend(original[r]['hands'][s],s,a[r]['hands'][s])
  else:a[r]['hands'][s]['keys'][0][-1]=0;a[r]['hands'][s]['keys'][-1][-1]=0
 return raw
P_FOCUS={'d':[(0,4.65,5.55,1.17,29),(1.25,4.75,5.576,.930,28),(2.75,4.74,5.565,1.013,31),(3.8,4.74,5.58,1.13,32),(4.35,4.74,5.56,1.15,32),(5.10,4.74,5.54,1.12,31),(5.8,4.77,5.56,1.035,29),(6.5,4.71,5.63,1.215,28),(7.8,4.91,5.53,1.141,29),(9.3,5.02,5.52,1.110,29),(10.9,4.84,5.58,1.37,30),(12.4,4.78,4.72,.88,27),(D,4.77,4.68,.67,26)],
         'v':[(0,4.76,5.50,1.15,27),(1.25,4.88,5.53,1.31,26),(2.75,4.77,5.55,1.08,27),(4.35,4.75,5.56,1.12,29),(5.8,5.16,5.53,1.08,26),(6.5,5.10,5.49,1.13,27),(7.8,4.97,5.50,1.04,28),(8.35,4.97,5.529,1.09,31),(9.3,4.995,5.558,1.09,30),(10.25,5.005,5.566,1.03,29),(11.3,5.000,5.585,.935,29),(12.4,5.13,5.30,1.04,27),(D,5.13,5.28,1.10,27)]}
def lens(raw,tag):
 old=raw['camera'];nom=P_FOCUS[tag];res=[]
 for t in sorted({i/4 for i in range(53)}|{v[0] for v in nom}):
  a=at(old,t)
  if t==0 or t==D:res.append([t,*a]);continue
  x,y,z,*_=a;u,v,k,f=at(nom,t)
  if tag=='d':
   g=weight([(0,0),(1.25,.25),(3.8,1),(7.2,.90),(10.9,.25),(D,0)],t)
   x+=.21*g;y+=.22*g;z+=.18*g
  else:
   g=weight([(0,0),(4.35,.4),(7.8,1),(10.9,.87),(12.4,.15),(D,0)],t)
   x+=.13*g;y+=.15*g;z+=.15*g
  res.append([t,x,y,z,u,v,k,f])
 return rnd(res)
def build(root=ROOT,base=None):
 root=Path(root);base=Path(base or root);cat=load(base/'art/units/E10.json')['shots'];inc={}
 dr=V+'e10_quiet_call_unchecked.glb';package().emit(root/dr);inject(root/dr)
 for i,tag in enumerate('dv'):
  start=f'E10.S03.P0{i+1}';no=str(i+3);spec=cat[start];r=load(base/spec['clip']);c=lens(r,tag);out=act(r);out.update(baked=True,camera=c);cp=V+'clips/ce10s03p0'+no+'.json'
  write(root/cp,out);inc['E10.S03.P0'+no]={**spec,'dressing':{'model':dr},'clip':cp}
 merge(root,'E10',dict(schema=1,shots=inc),inc,replace=True)
if __name__=='__main__':
 import sys
 build(*sys.argv[1:])
