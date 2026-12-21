"""E09.S06 canonical safe opening and both-commanders continuation. Two separately
authorised seats, one last adult guided out, real wet sole marks and an addressed
record that goes dark after acknowledgement. No new state, command or speech."""
from pathlib import Path
from math import sin,cos,pi,radians,hypot
import json
from PIL import Image,ImageDraw,ImageFont
from e09_print_set import ROOT,V,model
from e02_street_reels import MODELS,rig,hand,tr,write
from e04_reels import at,window
from e04_balance import bake
from e06_relief_walk import bounded_linear
from e07_key_return import combine_static
from merge_unit import write as merge
D=32;TS=sorted({i/8 for i in range(257)}|{1.7,3.8,5.1,7.2,8.35,9.3,10,12.4,14.4,16.3,18.3,20,21.5,23.5,25.8,27.5,29.3,30.5,32})
def fixture(s,marks):
 w=model()
 for n,col,r,k in [('leather','677773',.91,.05),('stitched','a4a492',.89,.02),('rubber_case','445251',.74,.19),('polish','a8b7b0',.32,.56),('sole_wet','607c7c',.20,.27),('diode','afbe98',.40,.1),('fabric','859b9a',.95,.01)]:w.mat(n,col,r,k)
 n='portable_lamp_dock';w.box(n,'rubber_case',(3.72,-.78,1.014),(.213,.20,.030))
 for x in [3.65,3.79]:
  for y in [-.84,-.72]:w.tube(n,'polish',(x,y,.015),(x,y,.999),.014,8)
 # The two original devices remain on the drying shelf after release. No prop is faded out in mid-air at the cut.
 n='recovery_shelf';w.box(n,'rubber_case',(2.92,-.30,.981),(.417,.220,.030))
 for x in [2.74,3.10]:
  for y in [-.381,-.219]:w.tube(n,'polish',(x,y,.015),(x,y,.967),.011,8)
 n='record_pouch';w.box(n,'leather',(0,0,0),(.153,.032,.136));w.box(n,'leather',(0,-.018,.032),(.151,.009,.057));w.box(n,'polish',(0,-.023,.024),(.024,.005,.012))
 for i in range(12):
  x=-.066+i*.012;w.tube(n,'stitched',(x,-.021,-.054),(x+.005,-.021,-.054),.0014,6)
 for x in [-.062,.062]:w.tube(n,'leather',(x,0,.068),(x,0,.086),.005,8)
 n='field_recorder';w.box(n,'rubber_case',(0,0,0),(.064,.037,.113));w.box(n,'polish',(0,-.017,.031),(.038,.004,.031))
 for j in range(6):w.box(n,'rubber',(0,-.021,.020+.004*j),(.031,.003,.0015))
 w.box(n,'diode',(.017,-.022,-.031),(.008,.003,.004))
 # Every mark is underneath an actual planted sole, not a row of unrelated decals. Each worn sole has an arch rather than a solid shoe silhouette.
 for k,(_t,x,y,side) in enumerate(marks):
  n=f'dry_step_{k:02}'
  for a in range(4):
   for j in [-1,1]:
    u=j*.030;v=-.096+a*.030;w.quad(n,'sole_wet',(u-.013,v,.005),(u+.013,v+.006,.005),(u+.012,v+.020,.005),(u-.014,v+.012,.005))
  for j in [-1,1]:w.box(n,'sole_wet',(j*.021,.055,.005),(.029,.031,.003))
 if s=='v':
  n='last_post_receiver';w.box(n,'rubber_case',(.84,.72,.971),(.48,.088,.21));w.box(n,'polish',(.84,.72,.878),(.53,.19,.014));w.box(n,'diode',(1.045,.673,1.062),(.011,.005,.004))
  for x,y,z,m in [(1.04,.739,.882,'paper'),(1.047,.745,.886,'ink'),(1.061,.751,.891,'paper')]:w.box('delivered_second_leaf',m,(x,y,z),(.235,.131,.003))
  w.quad('last_post_image','ink',(.624,.674,.891),(1.056,.674,.891),(1.056,.674,1.048),(.624,.674,1.048),[(0,1),(1,1),(1,0),(0,0)])
 return w
def art_record(root):
 im=Image.new('RGB',(640,400),'#293c3c');dr=ImageDraw.Draw(im);f='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';bold=f.replace('.ttf','-Bold.ttf')
 dr.text((40,42),'НАРУЖНЫЙ ПОСТ',font=ImageFont.truetype(f,29),fill='#aebdb0');dr.line((42,101,601,101),fill='#657a74',width=2);dr.text((40,146),'Второй лист',font=ImageFont.truetype(bold,46),fill='#dbd7bf');dr.text((42,249),'Копия под нарядом',font=ImageFont.truetype(f,34),fill='#b1c2b5');im.save(root/(V+'portraits/e09_final_confirmation.webp'),'WEBP',lossless=True)
def master(prev,assets):
 prev_a=prev['actors'];initial=lambda r:tuple(prev_a[r]['root'][-1][1:])
 paths={
 'denis':[(0,*initial('denis')),(2,2.77,-1.96,110),(4.5,2.44,-1.96,105),(6.7,1.93,-1.64,122),(9,1.52,-1.27,136),(10,1.48,-1.17,142),(14.4,.84,-1.08,-99),(18,-.21,-.79,-105),(21,-.90,-.16,-151),(24,-1.15,.02,177),(29.3,-1.16,.02,177),(32,-1.20,.01,-138)],
 'vera':[(0,*initial('vera')),(1.7,3.48,-.706,-54),(2.3,3.49,-.55,-68),(4.5,3.49,.18,-95),(6.7,3.06,.65,-112),(9,2.53,.61,116),(10,2.65,.23,95),(13.2,2.73,.16,99),(16.3,2.38,-.16,-80),(19.3,1.75,-.26,-106),(22,1.16,-.06,-145),(25,1.08,.085,176),(29.3,1.075,.085,175),(32,.96,.018,172)],
 'older':[(0,*initial('older')),(2,2.66,-.41,128),(6,2.79,.02,97),(9.3,3.19,.47,113),(13,3.37,.64,131),(17,3.56,.80,129),(25,3.64,.88,131),(32,3.66,.91,135)],
 'adultb':[(0,*initial('adultb')),(1.6,4.62,-3,-79),(3,4.21,-2.83,-83),(4.6,3.57,-2.42,-120),(6.4,2.90,-1.79,-145),(7.7,2.73,-1.24,173),(8.8,2.88,-.73,154),(10,3.29,-.27,142),(13,3.72,.14,143),(17,4.21,.68,109),(23,4.48,1.02,101),(32,4.61,1.15,88)],
 'asya':[(0,*initial('asya')),(1.7,1.83,.92,-36),(3.1,1.93,.02,-12),(4.8,2.15,-.67,36),(6.4,2.27,-1.24,28),(7.7,2.26,-1.23,143),(9,2.40,-.84,149),(10,2.77,-.53,125),(11,3.05,-.62,97),(13,3.34,-.52,85),(18,3.42,-.50,65),(24,3.51,-.63,63),(32,3.44,-.69,73)],
 'archivist':[(0,*initial('archivist')),(3,5.57,-.27,71),(7,5.36,-.17,-74),(10,5.05,.14,-110),(15,5.04,.46,-113),(22,5.03,.60,-100),(32,5.06,.61,-87)],
 'porterd':[(0,4.76,.39,-91),(3,4.72,.37,-81),(7.2,4.59,-.1,-75),(10,4.40,-.24,-84),(17,4.37,-.27,-88),(25,4.30,-.24,-85),(32,4.24,-.24,-79)]}
 for i,r in enumerate(prev_a):
  if r not in paths:
   x,y,o=initial(r);paths[r]=[(0,x,y,o),(5,x+.025,y-.018,o+4),(12,x+.062,y-.03,o+8),(23,x+.022,y-.013,o+3),(32,x,y,o-2)]
 a={};p={};hs={};w=lambda r,h,t,v,f:hs.setdefault((r,h),[]).append([t,*v,f]);orig_pm=prev['props'];fix=lambda z:{k:[[0,*tab[-1][1:]],[32,*tab[-1][1:]]] for k,tab in z.items()}
 for n,z in orig_pm.items():p[n]=fix(z)
 # Previous lamp leaves Vera's hand and settles onto the physical shelf; no disembodied recording follows a lost hero.
 fx,fy,fz,*_=orig_pm['p09_exit_lamp']['transform'][-1][1:];rows=[];rec=[];pouch=[]
 for t in TS:
  ax,ay,yaw=at(paths['asya'],t);aa=radians(yaw);dx,dy=cos(aa),sin(aa);ux,uy=sin(aa),-cos(aa)
  for n,j,table,sp in [('record_pouch',1,pouch,.21),('field_recorder',-1,rec,.19)]:
   amount=at([(0,.17),(2,.20),(4,.21),(6.35,.20),(8.35,.30),(9.3,.29),(10,.17),(32,.17)],t)[0];x=ax+j*sp*dx+amount*ux;y=ay+j*sp*dy+amount*uy;z=at([(0,1.10),(1.7,1.13),(3.8,1.12),(6.4,1.13),(8.35,1.25 if j<0 else 1.10),(9.3,1.23 if j<0 else 1.09),(10,1.04),(32,1.04)],t)[0]
   f=at([(0,0),(8.85,0),(9.85,1),(32,1)],t)[0];ax2,ay2=(2.782,-.319) if j>0 else (3.055,-.33);x+=(ax2-x)*f;y+=(ay2-y)*f;z+=((1.064 if j>0 else 1.0525)-z)*f;aff=yaw+(0-yaw)*f;cs,sn=cos(radians(aff)),sin(radians(aff))
   table.append((t,x,y,z,0,0,aff));w('asya','l' if j>0 else 'r',t,[x+j*.036*cs,y+j*.036*sn,z-.012],at([(0,1),(9.85,1),(10.2,0),(32,0)],t)[0])
  # Shift the old lamp to a stable work surface at the frame edge before her hands return to the desk.
  phase=at([(0,0),(.65,.20),(1.65,1),(32,1)],t)[0];x=fx+(3.72-fx)*phase;y=fy+(-.78-fy)*phase;z=fz+(1.086-fz)*phase;rows.append((t,x,y,z,2*(1-phase),0,131*(1-phase)))
  if t<2.45:w('vera','l',t,[x,y+.002*(1-phase),z+.105],at([(0,1),(1.65,1),(2.15,0),(2.45,0)],t)[0])
 p['p09_exit_lamp']=tr(*rows);p['record_pouch']=tr(*pouch);p['field_recorder']=tr(*rec)

 for r in ['denis','vera']:
  tab=[];sg=-1 if r=='denis' else 1;mic=('p09_mic_a' if sg<0 else 'p09_mic_b');src=assets[mic]['transform'][-1][1:];p[mic]={'transform':[[0,*src],[32,*src]]};xx,yy,zz=src[:3];h='r' if r=='denis' else 'l'
  for t in TS:w(r,h,t,[xx+.034*sg,yy-.026,zz+.037],at([(0,0),(21,0),(23.5,.75),(25,1),(28,1),(29.3,.30),(30.5,0),(32,0)],t)[0])
 for i,(r,path) in enumerate(paths.items()):
  o=prev_a.get(r,{});prior=lambda k,d:o.get(k,[[0,*d]])[-1][1:];act=a[r]=rig(path,[(0,*prior('neck',(3,3,0))),(1.7,10,6-i,1),(4.2,8,2-i,0),(6.75,4,-3+i,1),(8.3,9,-2+i,0),(10,4,4-i,0),(13.2,4,6-i,0),(16.6,11,-7+i,0),(19.3,7,5-i,0),(21.5,3,8-i,0),(25.8,18,3-i,0),(28,16,5-i,0),(30,7,-4+i,0),(32,7,2+i%4,0)])
  if r=='adultb':act['drop']=[[0,*prior('drop',(-.46,))],[.33,-.46],[.80,-.32],[1.28,-.11],[1.60,0],[32,0]];act['spine']=[[0,*prior('spine',(8,0,0))],[.5,18,0,0],[.95,13,0,0],[1.58,2,0,0],[10,3,0,0],[32,4,0,0]]
  if r in ['denis','vera']:act['drop']=[[0,*prior('drop',(0,))],[5,-.03],[12,-.01],[20,-.03],[23.5,-.135],[25,-.162],[28,-.160],[30.5,-.064],[32,-.02]]
  for (who,h),q in hs.items():
   if who==r:
    # The short initial transfer and later mic landing can share a hand; select latest valid production action without duplicate times.
    times={}; 
    for row in q:
     if row[0] not in times or row[4]>times[row[0]][4]:times[row[0]]=row
    out=list(dict(sorted(times.items())).values());hand(act,h,out,[[z[0],z[4]*.51] for z in out]);act['hands'][h]['pad']='palm_locked'
  feet={h:z[-1][1:] for h,z in o.get('feet',{}).items()};bake(act,32,feet or None)
 # Identify actual planted feet followed by lift on the last civilian's walk, rather than inventing timecoded stains.
 marks=[]
 for h,tab in a['adultb']['feet'].items():
  last=-5
  for u,v in zip(tab,tab[1:]):
   if 1.6<=u[0]<=9.5 and u[0]-last>.42 and u[3]<.085 and v[3]>.087:
    exists=any(h==q[3] and hypot(u[1]-q[1],u[2]-q[2])<.09 for q in marks)
    if not exists:marks.append((u[0],u[1],u[2],h));last=u[0]
 marks=sorted(marks)[:12]
 for k,(time,x,y,h) in enumerate(marks):
  yaw=at(paths['adultb'],time)[2];p[f'dry_step_{k:02}']={**tr((0,x,y,0,0,0,yaw),(32,x,y,0,0,0,yaw)),'visible':[[0,0],[time,0],[time+.045,1],[32,1]]}
 return a,p,marks
def camera(s):
 # Anchored witnesses (never a dead/injured commander's eyes) turn to the speaker, then follow different paper and equipment lanes.
 if s=='d':return [[0,.89,-.97,1.47,1.82,1.64,1.32,44],[2,1.05,-1.05,1.54,1.90,.84,1.41,40],[5,1.46,-2.14,1.46,2.22,-.63,1.38,46],[8.2,2.36,-2.28,1.50,2.78,-1.01,1.36,51],[10,1.26,-1.76,1.56,3.28,.53,1.35,44],[14,2.22,-1.55,1.53,3.42,.70,1.48,33],[18,1.94,-1.53,1.46,3.56,.80,1.41,36],[21.5,.20,-1.78,1.50,-.91,-.12,1.23,45],[25,-.40,-1.20,1.52,-1.145,.468,.905,39],[28,-.38,-1.13,1.31,-1.145,.468,.905,35],[30,-.85,-1.76,1.28,-2.14,-1.32,1.01,42],[32,-2.04,-2.66,1.34,-3.98,-1.46,.86,39]]
 return [[0,3.76,1.63,1.57,1.82,1.64,1.35,42],[2,3.59,1.57,1.59,1.92,.76,1.44,42],[5,3.58,1.42,1.56,2.31,-.71,1.19,42],[8.2,3.69,.99,1.55,2.67,-1.03,1.26,43],[10,3.74,1.44,1.52,3.22,.49,1.39,48],[14,4.0,1.72,1.57,3.40,.69,1.44,45],[18,3.88,1.92,1.59,3.57,.82,1.48,40],[20.5,2.57,-1.27,1.55,1.22,.43,1.11,40],[21.5,1.68,-1.10,1.44,.84,.67,.99,36],[25,.34,-.74,1.24,.86,.67,.99,34],[28,.34,-.73,1.22,.86,.67,.99,31],[30,.37,-.70,1.21,.86,.67,.99,32],[32,.38,-.69,1.22,.84,.69,.97,33]]
def create(root=ROOT):
 root=Path(root);gr={};art_record(root)
 alive=lambda r:{'not':{'eq':['state.'+r,'dead']}}
 for s,r,j,k in [('d','denis',9,5),('v','vera',10,6)]:
  last=json.loads((root/(V+f'clips/e09_exit_p{j:02}.json')).read_bytes());entry=json.loads((root/(V+f'clips/e09_print_{r}_{k:02}.json')).read_bytes());a,p,marks=master(last,entry['props'])
  mod=V+'e09_return_'+s+'.glb';fixture(s,marks).emit(root/mod);combine_static(root/mod,root/(V+'e09_exit_'+s+'.glb'))
  p.pop('print_source_mount',None)
  if s=='v':p['print_source_mount']={'visible':[[0,0],[32,0]]};p['last_post_image']={'visible':[[0,0],[21.49,0],[21.5,1],[29.5,1],[29.68,0],[32,0]]}
  for n,t0,t1 in [(1 if s=='d' else 2,0,10),(19 if s=='d' else 20,10,32)]:
   actors=window(a,t0,t1);props=window(p,t0,t1)
   for act in actors.values():
    for h,f in act['feet'].items():act['feet'][h]=bounded_linear(f)
   cam=window(camera(s),t0,t1);name=V+f'clips/ce09s06p{n:02}.json'
   write(root/name,dict(version=1,clock='shot',baked=True,duration=t1-t0,camera=cam,actors=actors,props=props))
   val=dict(set='print_canopy',setup='measured',model=V+'e09_printworks.glb',dressing={'model':mod},cast=[],clip=name)
   for q in actors:
    g=dict(role=q,model=V+MODELS[q]+'.glb')
    if q in ('denis','vera','asya'):g['when']={'eq':['state.'+q,'healthy']}
    if q=='lida':g['when']=alive(q)
    if q in ('marina','gleb'):g['when']={'all':[alive(q),{'eq':['flag.crew17','ally']}]}
    val['cast'].append(g)
   if n==20:val['portraits']=[dict(visibility='vera',node='last_post_image',photo=V+'portraits/e09_final_confirmation.webp',when={'all':[alive('denis'),alive('vera'),{'not':{'eq':['flag.lead.result','loss']}}]})]
   gr[f'E09.S06.P{n:02}']=val
 merge(root,'E09',{'schema':1,'shots':gr},gr)
if __name__=='__main__':create()
