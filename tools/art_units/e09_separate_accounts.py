"""E09.S02D, ordinary recipe A. An adult conversation in a municipal print room,
and an independent view of a wet window, ledger and stopped wall clock. No
operable lock, forced movement, weapons, tactical paths or alternate answers.
Visual sources are projected per seat using existing conditional host grants."""
from pathlib import Path
from math import sin,cos,pi,radians,hypot
from copy import deepcopy
import json,struct
from PIL import Image,ImageDraw,ImageFont
from e03_court_model import js,align,texture_from_set
from e09_print_set import ROOT,V,face,top,painted
from e09_print_continue import shape
from e02_street_reels import MODELS,rig,hand,tr,write
from e04_balance import bake
from e04_reels import at,window
from e06_relief_walk import bounded_linear
from merge_unit import write as merge
D=47
def station(s):
 w=shape('denis' if s=='d' else 'vera');w.maps.update(print_wood=texture_from_set('oak-albedo'),print_render=texture_from_set('plaster-albedo'))
 for n,h,r,k,texture in [('roomlime','b2b6ab',.90,0,'print_render'),('oakwall','a08c75',.80,0,'print_wood'),('frame','77867f',.55,.47,None),('fog','adbbb9',.48,.06,None),('topglass','a9c1bc',.22,.13,None),('wetline','9fb5b0',.25,.25,None),('ceramic','b5b6a5',.67,.11,None),('felt','65756c',.97,0,None),('milled','a9aa99',.53,.39,None),('registered','a59479',.82,.05,None),('crayon','a68558',.75,.08,None),('paperlight','d4cbb6',.93,0,None)]:w.mat(n,h,r,k,texture)
 n='press_quiet_room';B=lambda mat,p,d:w.box(n,mat,p,d)
 B('roomlime',(4.01,-4.40,1.51),(3.75,.12,3.02));B('roomlime',(5.82,-2.83,1.51),(.13,3.18,3.02))
 for y in [-4.25,-3.69,-3.11,-2.53,-1.96]:B('frame',(5.729,y,1.23),(.017,.029,2.4))
 for z in [.29,1.17]:B('oakwall',(5.721,-2.85,z),(.062,3.0,.085))
 # The room is open beside the translucent panel. The actors have independent normal walking marks.
 for x in [3.23,4.14,5.04,5.78]:
  B('frame',(x,-1.23,1.39),(.049,.080,2.78))
 for z in [.10,.93,2.74]:B('frame',(4.50,-1.23,z),(2.58,.086,.061))
 for a,b in [(3.255,4.11),(4.17,5.01),(5.07,5.75)]:
  B('fog',((a+b)/2,-1.23,.508),(b-a,.015,.784));B('topglass',((a+b)/2,-1.23,1.841),(b-a,.009,1.74))
 for i in range(21):
  x=3.33+(i*137%226)/100;z=.56+(i*61%53)/100;w.tube(n,'wetline',(x,-1.193,z),(x+.002*sin(i),-1.190,z-.03-.008*(i%4)),.0018,6)
 # Original workbench, misshapen bundled notice stock, pencil glass and discreet task lamps.
 B('oakwall',(4.49,-3.65,.775),(1.72,.53,.080))
 for x in [3.74,5.24]:
  for y in [-3.84,-3.47]:B('frame',(x,y,.387),(.055,.055,.774))
 for j in range(5):B('paperlight',(4.90+.002*j,-3.62,.826+j*.008),(.36,.22,.006))
 for i in range(9):B('milled',(4.04+(i%3)*.035,-3.70+(i//3)*.036,.836),(.031,.032,.038))
 B('felt',(4.63,-3.00,.445),(.50,.45,.071));B('oakwall',(4.89,-3.00,.72),(.057,.45,.51))
 for x in [4.42,4.84]:
  for y in [-3.18,-2.82]:B('frame',(x,y,.208),(.035,.035,.416))
 B('oakwall',(4.52,-.30,.898),(.96,.44,.066));B('felt',(4.48,-.30,.937),(.76,.38,.012))
 for x in [4.09,4.93]:
  for y in [-.47,-.13]:B('frame',(x,y,.448),(.038,.038,.896))
 # Circle, twelve real ticks and fixed minute/hour hands. It is not labelled with the unknown time of filming.
 n='print_wall_clock';xx=5.17;yy=-1.172;zz=2.14
 w.tube(n,'frame',(xx,yy,zz),(xx,yy+.035,zz),.19,40);w.tube(n,'paperlight',(xx,yy+.036,zz),(xx,yy+.040,zz),.175,40)
 for i in range(12):
  aa=i*pi/6;w.tube(n,'ink',(xx+.142*sin(aa),yy+.045,zz+.142*cos(aa)),(xx+.161*sin(aa),yy+.045,zz+.161*cos(aa)),.0028,7)
 for a,len_,rad in [(2.19,.095,.005),(4.503,.141,.0035)]:
  w.tube(n,'ink',(xx,yy+.048,zz),(xx+sin(a)*len_,yy+.048,zz+cos(a)*len_),rad,7)
 # Interior prop with distinct crease facets rather than a perfectly flat hovering sheet.
 n='folded_pavel_note'
 for j in range(4):
  x=-.068+j*.034;nx=x+.034;z=.007*(j%2);nz=.007*((j+1)%2)
  w.quad(n,'paperlight',(x,-.049,z),(nx,-.049,nz),(nx,.049,nz),(x,.049,z))
 w.tube(n,'crayon',(-.045,-.025,.007),(.046,-.024,.007),.0014,7)
 n='transfer_folio';w.box(n,'felt',(0,0,0),(.277,.175,.012));w.box(n,'registered',(0,0,.009),(.242,.148,.005));w.box(n,'milled',(.105,.026,.014),(.027,.058,.005))
 n='receipt_book';w.box(n,'ink',(0,0,0),(.218,.163,.019));w.box(n,'paperlight',(0,-.004,.012),(.203,.150,.007))
 for i in range(4):w.box(n,'registered',(-.008,-.038+i*.022,.016),(.14,.0015,.001))
 if s=='v':
  n='press_outside_terminal';B('rubber',(4.43,-.344,1.065),(.39,.052,.245));B('frame',(4.43,-.32,.948),(.42,.15,.018))
  # Seen from y+ toward the north-facing screen. No lens or paper from the private interior is shared.
  w.quad('print_source_mount','ink',(4.611,-.316,.972),(4.249,-.316,.972),(4.249,-.316,1.157),(4.611,-.316,1.157),[(0,1),(1,1),(1,0),(0,0)])
 return w
def glassfile(p):
 raw=p.read_bytes();n=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+n]);b=raw[28+n:]
 for m in g['materials']:
  if m['name'] in ['fog','topglass']:
   m['alphaMode']='BLEND';m['doubleSided']=True;m['pbrMetallicRoughness']['baseColorFactor'][3]=.49 if m['name']=='fog' else .075
   # These two station dressings use the native optical-glass name.
   # The translucent low-alpha source used to be masked out by High.
   # Leave the frosted privacy strip and other E09 sets untouched.
   if m['name']=='topglass' and p.name in ('e09_accounts_d.glb','e09_accounts_v.glb'):
    m['name']='clear_glass'
 g['buffers'][0]['byteLength']=len(b);q=align(js(g),b' ');p.write_bytes(struct.pack('<III',0x46546c67,2,28+len(q)+len(b))+struct.pack('<II',len(q),0x4e4f534a)+q+struct.pack('<II',len(b),0x004e4942)+b)
 from e09_bindery_finish import station_file
 station_file(p)
def records(root):
 font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';bold=font.replace('.ttf','-Bold.ttf')
 labels={'sender':('Поступило лично','Источник на связи'),'desk':('Через посредника','Получено извещение'),'held':('Оставлено на месте','Сверка ожидается'),'original':('Оригинал','Две раздельные отметки'),'fragment':('Фрагмент','Одна отметка в копии'),'kept':('Свой экземпляр','Проверка у стекла')}
 for key,(title,sub) in labels.items():
  im=Image.new('RGB',(640,400),'#d0c8b3');d=ImageDraw.Draw(im);d.rectangle((20,22,619,377),outline='#869085',width=3);d.text((42,41),'АРХИВ ПЕЧАТНОЙ',font=ImageFont.truetype(font,24),fill='#47645f');d.text((42,98),title,font=ImageFont.truetype(bold,48),fill='#343e3b');d.text((42,196),sub,font=ImageFont.truetype(font,29),fill='#49504b')
  for i in range(2 if key=='original' else 1):d.line((50+263*i,312,253+263*i,312),fill='#867a66',width=2);d.text((48+i*263,267),('Отправка','Запись')[i],font=ImageFont.truetype(font,21),fill='#646a60')
  im.save(root/(V+'portraits/press_record_'+key+'.webp'),'WEBP',lossless=True)
def source_grant(resolved):
 eq=lambda k,v:{'eq':['flag.'+k,v]};release=eq('pap.release',True);kept={'any':[eq('pap.kept',True),eq('pap.corrected',True)]}
 return [dict(visibility='vera',node='print_source_mount',photo=V+'portraits/press_record_'+k+'.webp',when=cond) for k,cond in [(('original' if resolved else 'sender'),release),(('kept' if resolved else 'held'),{'all':[{'not':release},kept]}),(('fragment' if resolved else 'desk'),{'all':[{'not':release},{'not':kept}]})]]
def assemble(prev=None):
 roots={'denis':[(0,-1.41,.24,137),(2,-1.28,-.04,89),(4,-.14,-.26,83),(6,1.11,-.37,81),(8.2,2.21,-.57,59),(10.2,2.62,-1.47,12),(12.2,2.74,-2.17,29),(15,3.05,-2.39,65),(19,3.17,-2.53,78),(24,3.22,-2.66,78),(29,3.30,-2.78,79),(32,3.34,-2.81,74),(37,3.40,-2.91,71),(42,3.44,-2.97,63),(47,3.49,-3.01,69)],
 'vera':[(0,1.41,.31,-139),(2.2,1.59,.18,87),(4.3,2.36,.21,89),(6.1,3.12,.28,84),(8.6,3.76,.36,20),(11.8,3.97,.30,-10),(15,4.02,.29,5),(21,4.09,.12,14),(27,4.00,.24,4),(32,4.07,.27,6),(37,4.09,.115,7),(42,4.03,.14,-4),(47,4.04,.22,-7)],
 'lida':[(0,.29,1.17,-18),(4,.32,1.23,18),(9,1.53,1.51,77),(13,2.24,1.40,75),(20,2.36,1.40,65),(32,2.42,1.39,71),(47,2.48,1.39,75)],
 'asya':[(0,3.39,1.49,-111),(3,3.33,1.42,-89),(8,3.53,1.12,-32),(12,3.70,.96,-21),(16,3.62,.94,14),(22,3.50,.90,16),(28,3.75,1.04,46),(34,3.84,1.10,62),(42,3.78,1.12,45),(47,3.75,1.08,43)],
 'older':[(0,-3.15,1.98,166),(2,-3.18,1.45,-8),(4,-3.18,.40,0),(6,-2.62,-.54,41),(8,-1.44,-.84,79),(10,.03,-.89,85),(12,1.42,-.97,85),(14,2.46,-1.22,55),(16,2.78,-1.72,91),(19,3.43,-1.88,66),(23,3.70,-2.07,33),(28,3.79,-2.17,29),(32,3.79,-2.20,-14),(37,3.83,-2.28,-5),(43,3.84,-2.36,-23),(47,3.82,-2.41,-35)],
 'adultb':[(0,4.62,-3.0,-84),(15,4.62,-3,-82),(32,4.62,-3,-79),(47,4.62,-3,-78)],
 'archivist':[(0,4.72,-.83,174),(6.5,4.67,-.82,176),(10,4.65,-.87,178),(14,4.65,-.89,177),(21,4.63,-.88,176),(29,4.62,-.86,171),(35,4.60,-.86,173),(47,4.61,-.87,175)]}
 roots['adulta']=[(0,4.12,1.72,-81),(4,4.18,1.79,-30),(10,4.78,1.75,77),(18,5.08,1.47,44),(33,5.11,1.38,29),(47,5.12,1.36,19)]
 tt=sorted({i*.125 for i in range(377) if i*.125<D}|{D,2.6,5.2,7.3,8.5,11,13,15,16.3,18.6,21.5,24.3,27,29.3,32,34.8,36.1,39,42})
 if prev:
  for r in set(prev['actors'])&set(roots):roots[r][0]=(0,*prev['actors'][r]['root'][-1][1:])
 p={k:[] for k in ['folded_pavel_note','transfer_folio','receipt_book']};hands={};H=lambda r,s,t,x,f:hands.setdefault((r,s),[]).append([t,*x,f])
 for t in tt:
  x,y,yaw=at(roots['older'],t);aa=radians(yaw);side=(-cos(aa),-sin(aa));fw=(sin(aa),-cos(aa));near=at([(0,.29),(15,.31),(17,.27),(20,.08),(22,.07),(47,.07)],t)[0];z=at([(0,1.07),(15,1.13),(16.3,1.16),(18.6,1.04),(20.8,.884),(47,.884)],t)[0];px=x+.21*side[0]+near*fw[0];py=y+.21*side[1]+near*fw[1];p['folded_pavel_note'].append((t,px,py,z,62,0,yaw));ox,oy,oz=-.031,-.018,.012;oy1=oy*cos(radians(62))-oz*sin(radians(62));oz1=oy*sin(radians(62))+oz*cos(radians(62));H('older','r',t,[px+ox*cos(aa)-oy1*sin(aa),py+ox*sin(aa)+oy1*cos(aa),z+oz1],at([(0,0),(.72,1),(21.2,1),(22.1,0),(47,0)],t)[0])
  q=at([(0,4.84,-.58,1.26),(3,4.72,-.45,1.18),(5.2,4.60,-.32,.956),(8.5,4.60,-.32,.956),(13,4.63,-.38,.971),(15,4.64,-.42,1.02),(20,4.63,-.32,.958),(47,4.63,-.32,.958)],t);p['transfer_folio'].append((t,*q));H('archivist','l',t,[q[0]-.10,q[1]-.045,q[2]+.01],at([(0,1),(5.2,1),(6.5,0),(12,0),(13,1),(20,1),(21.5,0),(47,0)],t)[0])
  q=[4.25,-.28,.946];p['receipt_book'].append((t,*q));vx,vy,vyaw=at(roots['vera'],t);H('vera','l',t,[4.19,-.22,.962],at([(0,0),(14.6,0),(18.6,.68),(20,1),(22,1),(23.4,0),(34.8,0),(36.1,.88),(39,1),(42,0),(47,0)],t)[0])
 a={}
 for i,(r,path) in enumerate(roots.items()):
  pr=prev['actors'].get(r,{}) if prev else {};neck=pr.get('neck',[[0,5,0,0]])[-1][1:];act=a[r]=rig(path,[(0,*neck),(3.3,9,-3,1),(7.2,6,9,0),(10.7,4,-3,0),(13,1,7,0),(15,6,-3,0),(18.6,14,-4,1),(22,10,5,0),(24.3,4,-9,0),(27,6,7,1),(32,9,-6,0),(35,8,7,0),(38,6,-9,-1),(42,5,4,0),(47,6,-4,0)])
  for (who,h),track in hands.items():
   if who==r:hand(act,h,track,[[u[0],u[4]*.50] for u in track]);act['hands'][h]['pad']='palm_locked'
  if r=='adultb':
   act['drop']=[[0,-.465],[14,-.466],[29,-.467],[47,-.466]];act['spine']=[[0,9,0,0],[12,11,0,0],[25,8,0,0],[37,12,0,0],[47,9,0,0]]
   act['feet']={h:[[0,4.25,-3+j*.118,.079],[47,4.25,-3+j*.118,.079]] for h,j in [('l',-1),('r',1)]}
  if r in ['vera','archivist','older']:act['drop']=[[0,pr.get('drop',[[0,0]])[-1][1]],[1.0,-.045],[8,-.050],[15,-.075],[18.6,-.139],[22,-.144],[28,-.067],[35,-.087],[39,-.137],[44,-.06],[47,-.05]]
  bake(act,D,{h:q[-1][1:] for h,q in pr['feet'].items()} if pr.get('feet') else None)
 p={n:tr(*v) for n,v in p.items()};p['folded_pavel_note']['visible']=[[0,0],[.38,0],[.44,1],[20.75,1],[20.85,0],[47,0]]
 # Common model has these four pivots. Keep the final state from S01 when available. They are never private facts.
 base=prev.get('props',{}) if prev else {}
 for n,std in [('p09_headset',[-.67,.82,.887,0,0,0,1]),('p09_plan',[.52,.90,.8775,0,0,0,1]),('p09_rain',[-3.98,-1.46,.425,0,0,0,1]),('p09_ripple',[-3.98,-1.46,.432,0,0,0,1])]:
  if n in base:p[n]={k:[[0,*v[-1][1:]],[47,*v[-1][1:]]] for k,v in base[n].items()}
  else:p[n]={'transform':[[0,*std],[47,*std]]}
 for n,v in base.items():
  if n not in p:p[n]={k:[[0,*tab[-1][1:]],[47,*tab[-1][1:]]] for k,tab in v.items()}
 return a,p
def lens(r,a,start,end,opening):
 outer=r=='vera';lines=[(0,*opening[4:]),(2.6,.01,.95,1.12,23),(5.8,2.77,-1.23,1.51,23),(8.2,3.54,-2.15,1.42,23),(11.3,4.61,-2.98,1.16,25),(12.3,4.18,-2.14,1.36,23),(13.0,3.38,-1.44,1.40,22),(13.6,2.52,-1.17,1.43,22),(14.4,2.54,-1.32,1.44,24),(15,2.69,-1.38,1.46,22),(17.2,3.01,-1.81,1.39,25),(20,3.59,-2.02,.97,26),(23.1,3.70,-2.08,1.49,26),(26.6,4.62,-2.99,1.19,25),(30,4.63,-3,1.10,24),(32,4.49,-3.64,.89,23),(35.2,3.82,-2.26,1.46,26),(38,3.83,-2.28,1.42,27),(42,4.64,-3.00,1.14,25),(45,4.54,-3.04,1.16,27),(47,4.57,-3.02,1.13,27)] if not outer else [(0,*opening[4:]),(2.6,4.74,-.45,1.20,24),(5.2,4.61,-.32,.97,26),(7.7,4.44,-.314,1.07,26),(10,5.17,-1.13,2.14,23),(12.4,3.69,.99,1.44,24),(15,4.43,-.315,1.07,25),(18.3,4.47,-.32,1.08,27),(21.2,4.23,-.27,.95,25),(24.8,5.17,-1.13,2.14,25),(28,5.17,-1.13,2.14,24),(31,4.62,-.41,1.05,25),(32,4.42,-.316,1.07,26),(34.5,4.63,-.87,1.44,24),(36.1,4.43,-.316,1.066,28),(39,4.43,-.316,1.065,28),(41.2,3.83,-2.31,1.45,23),(44,4.61,-3,1.20,24),(47,4.23,-.28,.97,25)]
 times=sorted({start,end,*[t for t,*_ in lines if start<t<end],*[i*.25 for i in range(int(start*4),int(end*4)+1)]});out=[]
 for t in times:
  if t==0:out.append([0,*opening[1:]]);continue
  x,y,_=at(a[r]['root'],t);tx,ty,tz,l=at(lines,t);dist=max(.001,hypot(tx-x,ty-y));eye=.21;z=(1.54 if outer else 1.57)+.007*sin(t*1.83);out.append([t-start,x+eye*(tx-x)/dist,y+eye*(ty-y)/dist,z,tx,ty,tz,l])
 if outer and start==0:
  from e09_station_orbit import sweep
  return sweep(out,a[r]['root'])
 return out
def create(root=ROOT,select='all'):
 root=Path(root);gr={};records(root)
 for s,r,prior in [('d','denis',5),('v','vera',6)]:
  last=json.loads((root/(V+f'clips/e09_print_{r}_{prior:02}.json')).read_bytes());a,p=assemble(last)
  mod=V+'e09_accounts_'+s+'.glb';station(s).emit(root/mod);glassfile(root/mod)
  for n,t0,t1 in [(1 if s=='d' else 2,0,15),(3 if s=='d' else 4,15,32),(5 if s=='d' else 6,32,47)]:
   if select=='open' and t0 or select=='rest' and not t0:continue
   actors=window(a,t0,t1);props=window(p,t0,t1)
   for act in actors.values():
    for h,f in act['feet'].items():act['feet'][h]=bounded_linear(f)
   if s=='v' and t0==32:props['print_source_mount']={'visible':[[0,0],[2.98,0],[3.00,1],[15,1]]}
   cam=lens(r,a,t0,t1,last['camera'][-1]);name=V+f'clips/ce09s02dp{n:02}.json';write(root/name,dict(version=1,clock='shot',baked=True,duration=t1-t0,camera=cam,actors=actors,props=props))
   val=dict(set='print_canopy',setup='measured',model=V+'e09_printworks.glb',dressing={'model':mod},cast=[dict(role=q,model=V+MODELS[q]+'.glb') for q in actors],clip=name)
   if s=='v':val['portraits']=source_grant(t0==32)
   gr[f'E09.S02D.P{n:02}']=val
 merge(root,'E09',{'schema':1,'shots':gr},gr)
if __name__=='__main__':
 import sys
 create(select=sys.argv[1] if len(sys.argv)>1 else 'all')
