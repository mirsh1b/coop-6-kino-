"""E07.S03, two shared middle views and two shared exit views.
The source recording is conditionally granted only to Denis; the other seat's
surface is its own receipt. Do not fetch any wording for a hidden tape flag.
"""
from pathlib import Path
from math import hypot,sin
from PIL import Image,ImageDraw,ImageFont
from e02_street_reels import MODELS,rig,load,write,hand,tr
from e04_balance import bake,vector
from e04_reels import at
from e06_relief_transfer import along,end,prop_start
from e07_link_foley_open import height,yaw_delta,setdown_lens
from e07_civic_link import ROOT,V
from e07_civic_auto import detail,finish
from e07_link_foley_props import add
from merge_unit import write as merge
def board(m,node,mat,x,y,z,w,h):
 m.quad(node,mat,(x-w/2,y-h/2,z),(x+w/2,y-h/2,z),(x+w/2,y+h/2,z),(x-w/2,y+h/2,z),[(0,1),(1,1),(1,0),(0,0)])
def stage_props():
 m=add(detail());b,t=m.box,m.tube
 # Beside each walkway, two separate counters for the same public time mark.
 for n,x,y in [('d',-2.66,14.95),('v',2.92,12.76)]:
  q='f7_counter_'+n;b(q,'f7_body',(x,y,.996),(.72,.46,.042))
  for sg in (-1,1):
   for j in (-1,1):
    b(q,'f7_alloy',(x+.31*sg,y+.18*j,.526),(.036,.036,.90))
    b(q,'f7_rubber',(x+.31*sg,y+.18*j,.073),(.055,.055,.021))
  b(q,'f7_heel',(x,y,.102),(.66,.38,.032));b(q,'f7_pulp',(x,y-.025,1.025),(.43,.285,.015))
  n2='f7_doc_'+n;board(m,n2,'f7_insert',x,y-.025,1.034,.414,.275)
 # Working cart just inside the garage; obstruction is a bent, soft stock label,
 # not security equipment. Hinge/door/paper all use their real local pivots.
 n='f7_workstand';x,y=-.58,3.54
 for xx in (-.43,.43):
  for yy in (-.25,.25):
   b(n,'f7_heel',(x+xx,y+yy,.56),(.035,.035,.94))
   t(n,'f7_rubber',(x+xx-.017,y+yy,.072),(x+xx+.017,y+yy,.072),.065,14)
 b(n,'f7_body',(x,y,.993),(.96,.62,.053));b(n,'f7_body',(x,y,.345),(.91,.57,.036))
 for yy in (-.202,.202):b(n,'f7_blue',(x,y+yy,1.173),(.69,.021,.31))
 for xx in (-.335,.335):b(n,'f7_blue',(x+xx,y,1.176),(.018,.40,.32))
 n='f7_hinged_lid';b(n,'f7_green',(0,-.21,.004),(.70,.42,.025));b(n,'f7_rubber',(0,-.398,.021),(.167,.024,.022))
 for xx in (-.21,.21):t(n,'f7_alloy',(xx-.056,0,0),(xx+.056,0,0),.014,14)
 m.quad('f7_bent_label','f7_ochre',(-.089,0,0),(.089,0,0),(.083,.039,.017),(-.071,.041,.018))
 m.quad('f7_bent_label','f7_pulp',(-.071,.041,.018),(.083,.039,.017),(.067,.10,.043),(-.059,.10,.044))
 return m
def pictures(root):
 font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';bold=font.replace('.ttf','-Bold.ttf')
 for key,name,sub in [('full','Служебная копия','Полная запись сохранена'),('part','Служебная копия','Запечатанный фрагмент'),('receipt','Лист сверки','Получение отмечено')]:
  im=Image.new('RGB',(640,390),(215,210,187));d=ImageDraw.Draw(im);d.line((30,72,610,72),fill=(124,135,118),width=5)
  d.text((32,17),name,font=ImageFont.truetype(bold,38),fill=(55,67,61));d.text((33,91),sub,font=ImageFont.truetype(font,28),fill=(64,75,67))
  for j in range(4):d.line((36,194+39*j,505,194+39*j),fill=(152,153,132),width=2)
  d.text((35,143),'20:16',font=ImageFont.truetype(bold,41),fill=(65,89,87))
  if key=='receipt':d.line([(235,269),(254,238),(247,273),(262,251),(267,267),(292,257),(338,259)],fill=(62,83,98),width=3)
  else:d.rectangle((405,147,587,183),outline=(99,115,98),width=3)
  im.save(root/(V+'portraits/e07_form_'+key+'.webp'),'WEBP',lossless=True)
def stat(o,d):
 if isinstance(o,dict):return {k:stat(v,d)for k,v in o.items()}
 if isinstance(o,list)and o and isinstance(o[0],list):return [end(o),[d,*o[-1][1:]]]
 return o
def moved(a,o,keys,d,k=0):
 s=end(o['root'])if o else [0,*keys[0][1:]];route=[s,*[list(v) for v in keys if v[0]>0]]
 if route[-1][0]!=d:route.append([d,*route[-1][1:]])
 knock=lambda field,default:end(o[field])if o and field in o else [0,*default]
 n=[knock('neck',(4,1,0)),(2+k%3*.15,9,-7+k%3,1),(d*.34,5,8+k%3,-1),(d*.57,6+k%3,10,2),(d*.82,3,-8,0),(d,5,0,0)]
 s1=[knock('spine',(3,0,0)),(d*.32,7,2,1),(d*.57,3,0,1),(d,3,0,0)]
 floor0=height(s[1],s[2]);dr=[knock('drop',(floor0,)),(1.02,height(*vector(route,1.02)[:2]))]+[[p[0],height(p[1],p[2])] for p in route if p[0]>1.02]
 q=rig(route,n,s1,dr);orig={i:v[-1][1:] for i,v in o['feet'].items()}if o else {}
 bake(q,d,{i:(f[0],f[1],f[2]-height(f[0],f[1]))for i,f in orig.items()} if orig else None)
 for i,rs in q['feet'].items():
  for v in rs:v[3]=round(v[3]+height(v[1],v[2]),6)
  if i in orig:rs[0]=[0,*orig[i]]
 if o:
  for side,h in o.get('hands',{}).items():
   hq=stat(h,d);x=hq['keys'][0][1:];hq['keys']=[hq['keys'][0],[.45,*x],[1.48,*x[:3],0],[d,*x[:3],0]];q.setdefault('hands',{})[side]=hq
 return q
MID={
'denis':[(.65,-2.085,14.31,-141),(1.45,-2.17,14.53,-151),(2.62,-2.46,14.57,-162),(4.55,-2.51,14.57,-160),(6.37,-2.45,14.51,-132),(7.7,-2.15,14.35,89),(8.85,-2.08,13.54,8),(10.6,-2.38,11.67,-15),(12.48,-2.61,9.43,-2),(14.36,-2.30,7.15,-7),(16,-1.92,5.45,22)],
'vera':[(1.55,2.52,13.64,127),(3.10,2.88,13.59,39),(4.7,2.97,13.28,4),(6.9,2.97,13.25,-2),(8.2,2.65,13.24,-64),(10,2.30,12.49,0),(12,2.19,10.44,3),(14.1,2.34,7.98,7),(16,2.16,5.59,-8)],
'asya':[(1.2,3.19,10.28,160),(3.3,3.71,11.48,147),(5.5,3.44,12.35,157),(7.75,3.43,13.43,177),(11,3.43,14.45,179),(13.66,3.48,14.87,171),(16,3.44,14.93,163)],
'porterc':[(0,4.35,11.49,-84),(2,4.18,11.57,-91),(3.3,4.05,11.77,-139),(5,4.03,12.34,178),(7.75,4.04,13.05,-177),(11.3,4.00,13.49,-172),(16,4.06,14.43,167)],
'porterd':[(0,4.44,12.55,-95),(2.9,4.23,12.70,-155),(6.4,3.96,13.66,172),(9,4.00,14.17,-176),(12.55,4.04,14.85,176),(16,4.02,15.39,179)]}
def pose(prev,d,where):
 o=prev['actors'];a={r:stat(q,d)for r,q in o.items()};p={n:prop_start(q) for n,q in prev['props'].items()}
 route=MID if where=='mid' else EXIT
 for k,(r,ks) in enumerate(route.items()):a[r]=moved(a.get(r),o.get(r),ks,d,k)
 for n in ('f7_counter_d','f7_counter_v','f7_doc_d','f7_doc_v','f7_workstand'):p[n]=tr((0,0,0,0),(d,0,0,0))
 if where=='mid':
  # The pair turn away from the previous monitor and its private/open state is never re-authored.
  for n in ('f7_portable_monitor','f7_power_led'):p[n]={'visible':[[0,0],[d,0]]}
  a['worker']['hands']={};p['f7_hinged_lid']=tr((0,-.58,3.745,1.335,0,0,0));p['f7_bent_label']=tr((0,-.34,3.337,1.355,0,0,0))
  for r,side,spot,on,off in [('denis','r',(-2.61,14.83,1.049),2.85,5.39),('vera','l',(2.95,12.87,1.048),4.6,7.23)]:
   hand(a[r],side,[[0,*spot,0],[on-.5,*spot,0],[on,*spot,1],[off,*spot,1],[off+.5,*spot,0],[d,*spot,0]],[[0,.03],[on,.17],[off,.17],[d,.04]]);a[r]['hands'][side]['pad']='palm_locked'
 return a,p
EXIT={
'denis':[(1.35,-1.89,4.90,-17),(2.9,-1.68,4.35,16),(4.5,-1.55,3.99,51),(6.4,-1.49,3.78,75),(11.3,-1.49,3.72,74),(14,-1.42,3.84,89)],
'vera':[(1.7,1.71,4.99,-37),(3.3,1.15,4.47,-58),(5.15,.62,4.18,-71),(7.7,.32,4.03,-67),(10.7,.25,3.96,-74),(14,.30,4.09,-90)],
'porterb':[(0,-.55,2.88,-178),(1.6,-.53,2.99,-177),(3.6,-.55,3.04,-180),(6.7,-.53,3.04,-179),(8.85,-.54,3.06,176),(10.8,-.52,3.03,179),(14,-.50,2.99,165)]}
def finish_rig(prev):
 from math import radians,cos,sin
 a,p=pose(prev,14,'end');n='f7_hinged_lid';x,y,z=-.58,3.745,1.335
 openangle=[[0,0],[1.7,0],[2.5,2.1],[3.25,2.2],[4.2,2.0],[5.3,5.2],[6.9,37],[7.95,44],[9.2,44],[10.78,27],[11.95,3],[12.35,0],[14,0]]
 slide=[[0,0],[2.65,0],[3.28,-.015],[4.02,-.087],[4.96,-.171],[5.8,-.213],[14,-.213]]
 ts=sorted({i/8 for i in range(113)}|{k[0]for k in openangle+slide});pa=[];pb=[];gl=[];gr=[]
 for t in ts:
  deg=at(openangle,t)[0];r=radians(deg);ds=at(slide,t)[0];pa.append([t,x,y,z,-deg,0,0]);pb.append([t,-.34+ds*.16,3.337+ds,1.355+(.009*sin(-ds*14)),0,0,ds*43])
  # Actual edge grip (front rubber block at y=-.398,z=.021), geometric transform
  # equivalent to the rendered glTF hinge in Three coordinates.
  yy=y-.398*cos(r)+.021*sin(r);zz=z+.398*sin(r)+.021*cos(r)
  h=at([[0,0],[.5,0],[1.65,1],[11.95,1],[12.30,.9],[13.2,0],[14,0]],t)[0]
  gl.append([t,x-.047,yy,zz+.006,h]);aa=at([[0,0],[1.4,0],[2.58,1],[5.4,1],[6.19,0],[14,0]],t)[0];gr.append([t,-.34+ds*.16,3.337+ds+.024,1.378+.009*sin(-ds*14),aa])
 p[n]=tr(*pa);p['f7_bent_label']=tr(*pb)
 for side,rows in [('l',gl),('r',gr)]:
  hand(a['porterb'],side,rows,[[0,.03],[1.75,.41 if side=='l'else .09],[3,.45 if side=='l'else .27],[6.3,.57 if side=='l'else .04],[12.35,.49 if side=='l'else .04],[14,.03]]);a['porterb']['hands'][side]['pad']='palm_locked'
 a['porterb']['spine']=[[0,3,-2,0],[1.6,12,1,1],[4.2,16,-3,1],[6.7,7,-4,-1],[9,9,-3,0],[11.8,16,-2,2],[14,4,0,0]]
 return a,p
def optics(which,seat,prev,a,p,d):
 opening=prev['camera'][-1][1:];v=[
  [(0,-3.02,13.82,.38,26),(1.6,-2.62,14.61,.91,25),(3.1,-2.66,14.925,1.045,28),(5.2,-2.66,14.925,1.045,28),(6.6,-2.57,14.79,1.12,26),(8.5,3.77,13.81,1.40,26),(10.25,-2.18,10.48,1.37,26),(12.48,-1.85,8.0,1.55,26),(14.6,-1.05,4.98,1.43,26),(16,-.71,3.59,1.26,26)],
  [(0,-3.17,13.8,.34,31),(1.6,3.91,12.25,1.34,26),(3.2,3.77,12.61,1.41,26),(4.65,2.92,12.735,1.036,27),(6.9,2.92,12.735,1.038,27),(8.3,3.70,13.78,1.37,26),(10.3,3.77,14.30,1.33,26),(12.2,2.58,8.91,1.21,26),(14.8,1.22,5.25,1.45,25),(16,-.52,3.54,1.26,26)],
  [(0,-.71,3.59,1.26,26),(2,-.63,3.34,1.38,26),(4.3,-.56,3.35,1.42,28),(6.9,-.60,3.43,1.59,26),(9.05,-.60,3.48,1.62,27),(11.85,-.61,3.35,1.39,26),(14,-.55,3.34,1.36,27)],
  [(0,-.52,3.54,1.26,26),(2.2,-.34,3.337,1.37,27),(4,-.352,3.26,1.38,29),(5.7,-.371,3.13,1.38,28),(8.1,-.60,3.48,1.62,26),(10.9,-.59,3.40,1.54,27),(14,-.55,3.34,1.36,27)],
 ][(0 if which=='mid'else 2)+(seat=='vera')]
 out=[[0,*opening]]
 for t in sorted({i/4 for i in range(d*4+1)}|{r[0]for r in v})[1:]:
  x,y,j=vector(a[seat]['root'],t);u,b,h,f=at(v,t);dd=max(.001,hypot(u-x,b-y));z=(1.552 if seat=='denis'else 1.515)+height(x,y)+.006*sin((t+(77 if which=='mid' else 93))*1.72)
  eye=.235 if seat=="vera" else .19
  key=[t,x+eye*(u-x)/dd,y+eye*(b-y)/dd,z,u,b,h,f]
  out.append(setdown_lens(key,1-t/1.5) if which=='mid' and seat=='denis' else key)
 return out
def create(root=ROOT,attach=False):
 root=Path(root);idx=load(root/'art/units/E07.json')['shots'];units={};dress=V+'e07_link_ledger.glb';m=stage_props();m.emit(root/dress);finish(root/dress);pictures(root)
 for ix,r in enumerate(('denis','vera')):
  original=idx['E07.S03.P0'+str(ix+1)];prev=load(root/original['clip'])
  for which,d,num in [('mid',16,5+ix),('end',14,7+ix)]:
   a,p=pose(prev,d,'mid')if which=='mid'else finish_rig(prev)
   camera=optics(which,r,prev,a,p,d);clip=V+f'clips/ce07s03p{num:02}.json'
   current=dict(version=1,clock='shot',baked=True,duration=d,camera=camera,actors=a,props=p);write(root/clip,current)
   portraits=[]
   if which=='mid':
    for k in (('full','part') if r=='denis' else ('receipt',)):
     row=dict(visibility=r,node='f7_doc_'+r[0],photo=V+'portraits/e07_form_'+k+'.webp')
     if r=='denis':row['when']={'eq':['flag.tape.full',k=='full']}
     portraits.append(row)
   units[f'E07.S03.P{num:02}']=dict(set='viaduct'if which=='mid'else'garage',setup='measured',model=V+'e07_civic_link.glb',dressing={'model':dress},cast=[dict(role=q,model=V+MODELS[q]+'.glb') for q in a],clip=clip,**({'portraits':portraits} if portraits else {}))
   prev=current
 if attach:merge(root,'E07',{'schema':1,'shots':units},units)
 return units
if __name__=='__main__':
 import sys
 create(attach='--attach'in sys.argv)
