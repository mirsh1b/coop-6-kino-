"""E10.S02 last eighteen seconds. Official image, fictional stage speech, no animated rendition.
The narrow leaf on the opposite desk is not shared: only the host-authorized picture is projected.
"""
from pathlib import Path
from math import sin,cos,pi,radians
import hashlib
from PIL import Image,ImageDraw,ImageFont
from e02_street_reels import MODELS,load,write,rig,hand,tr
from e04_balance import bake
from e04_reels import at
from e10_reinforced import state,lock
from e07_key_return import combine_static
from e10_competition_hall import tools,V,ROOT
from e09_print_set import face
from merge_unit import write as merge
REF=(4.69,5.59,1.02)
def pictures(root,photo=None):
 pf=root/(V+'portraits');font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';bold=font.replace('.ttf','-Bold.ttf')
 if photo:
  assert hashlib.sha256(Path(photo).read_bytes()).hexdigest()=='7837fe27d5b6c08d7dd979bd9d037b009dd0ff6fb97d7ee45379ce4b7965b149'
  im=Image.new('RGB',(800,500),(44,48,44));a=Image.open(photo).convert('RGB');a.thumbnail((510,385),Image.Resampling.LANCZOS);im.paste(a,((800-a.width)//2,9))
  d=ImageDraw.Draw(im);d.line((50,402,750,402),fill=(156,147,120),width=2)
  d.text((39,412),'Фото: Kremlin.ru • CC BY 4.0',font=ImageFont.truetype(bold,28),fill=(240,232,210))
  d.text((39,452),'Реплика сценарная, не цитата.',font=ImageFont.truetype(font,24),fill=(216,215,196));im.save(pf/'e10_g06_official.webp','WEBP',quality=96,method=6)
 for k,sub,tag in [('approved','Размещено по действующему порядку.','УТВЕРЖДЕНО'),('cell','Белая лента на открытой двери.','ОТМЕТКА ОЧЕВИДЦА'),('lens','Стул перед объективом.','ОТМЕТКА ОЧЕВИДЦА'),('correction','Надпись повернули при свидетелях.','ОТМЕТКА ОЧЕВИДЦА')]:
  im=Image.new('RGB',(800,500),(208,199,170));d=ImageDraw.Draw(im);d.line((38,91,748,91),fill=(135,139,112),width=4);d.text((39,33),tag,font=ImageFont.truetype(bold,37),fill=(59,72,65))
  d.text((39,145),sub,font=ImageFont.truetype(font,30),fill=(47,54,49));d.text((45,210),'Экземпляр поста',font=ImageFont.truetype(font,25),fill=(90,99,81))
  for j in range(3):d.line((43,283+j*44,724-j*21,284+j*44),fill=(142,146,122),width=2)
  im.save(pf/('e10_text_'+k+'.webp'),'WEBP',lossless=True)
def furniture(path,base):
 m=tools();m.mat('u_book','554f42',.90,.03);m.mat('u_card','e3dac6',.81,0);m.mat('u_foil','8d876d',.52,.23);m.mat('u_mount','181b19',.87,0)
 # Book has an opaque back and a lifted leaf; on closure no duplicate open photo is left in view.
 for n,w,h in [('ceremony_g06',.236,.171),('ceremony_paper',.198,.142)]:
  b=n+'_back';m.box(b,'u_book',(0,.010,h/2),(w+.020,.015,h+.019));m.box(b,'u_foil',(0,.004,.004),(w+.023,.009,.012))
  face(m,n,'u_card',0,0,h/2,w,h)
 m.box('ceremony_copy','u_card',(0,0,0),(.163,.082,.002))
 for i in range(3):m.box('ceremony_copy','u_foil',(.001,-.017+i*.015,.0018),(.11-.009*i,.001,.001))
 m.emit(path);combine_static(path,base)
def continuity(t0,r,k):
 # P13/P14 moves to actual frozen first camera and posture of the next legal scene.
 end={v:seq[0][1:] for v,seq in t0.items()if isinstance(seq,list)and seq and isinstance(seq[0],list)}
 x,y,yaw=end['root'];diff={'denis':(-.10,.01,-23),'vera':(.24,-.08,-7),'major':(.01,.0,0),'archivist':(-.06,.02,-3),'marina':(-.11,-.03,4),'gleb':(.09,-.02,6),'asya':(-.40,-.14,-7),'lida':(-.17,.09,7)}.get(r,(0,0,0));dx,dy,da=diff
 def body(name,initial,mid,fin):return [[0,*initial],[3.3,*mid],[7.4,*mid],[12.9,*fin],[18,*end.get(name,fin)]]
 old=lambda v,default:end.get(v,default)
 a=rig([[0,x+dx,y+dy,yaw+da],[5.3,x+dx*.92,y+dy*.94,yaw+da*.74],[9.6,x+dx*.76,y+dy*.73,yaw+da*.58],[14.5,x+dx*.3,y+dy*.26,yaw+da*.23],[17.6,x,y,yaw],[18,x,y,yaw]],
 body('neck',(6,-8+k,1),(14,7-k,0),(3,-3,0)),body('spine',(3,1,1),(9,-3+k*.4,0),(3,0,-1)),[[0,0],[12,0],[18,*old('drop',[0])]])
 bake(a,18)
 # Preserve each real first planted heel including period of settling; no snap at the next cut.
 for s,ks in t0.get('feet',{}).items():
  z=a['feet'][s];a['feet'][s]=[v for v in z if v[0]<16.2]+[[16.2,*z[-1][1:]],[17.9,*ks[0][1:]],[18,*ks[0][1:]]]
 return a
def create(root=ROOT,attach=False,photo=None):
 root=Path(root);pictures(root,photo);units={};dst=V+'e10_ceremony_papers.glb';furniture(root/dst,root/(V+'e10_quiet_call.glb'))
 for i,seat in enumerate(('denis','vera')):
  nx=load(root/(V+f'clips/ce10s03p0{i+1}.json'));a={r:continuity(o,r,k)for k,(r,o)in enumerate(nx['actors'].items())}
  p={name:{k:[[0,*row[0][1:]],[18,*row[0][1:]]]for k,row in v.items()if k in ('visible','transform')and row}for name,v in nx['props'].items()}; 
  for name in ('call_officer_cap','call_visitor_device'):
   if name in nx['props']:p[name]=nx['props'][name]|p[name]
  for who,old in nx['actors'].items():
   if who=='major':continue
   for side,h in old.get('hands',{}).items():
    first=h['keys'][0];a[who].setdefault('hands',{})[side]={**h,'keys':[[0,*first[1:]],[18,*first[1:]]],'grip':[[0,*h['grip'][0][1:]],[18,*h['grip'][0][1:]]]}
  # Existing telephone and case stay still; their first P03 visible states are respected, and no new call is made.
  frames=sorted({n/8 for n in range(145)}|{.3,1.3,2.4,6.6,9.3,11.3,12.4,14.4,15.3,17.4})
  def lift(t,which):
   raw=([(0,-8),(1.3,-8),(3.25,-8),(7.7,-8),(10,-8),(12.4,8),(13.8,46),(14.6,77),(15.3,89.7),(18,89.7)] if which==0 else [(0,-24),(2.4,-22),(6.6,-19),(8.4,-24),(9.3,-12),(11.3,53),(12.4,88),(18,88)])
   return at(raw,t)[0]
  for ni,(n,x,y,z)in enumerate([('ceremony_g06',4.68,5.49,.905),('ceremony_paper',5.04,5.51,.891)]):
   fr=[]
   for t in frames:
    f=at([(0,0),(11.8,0),(14.9,1),(18,1)],t)[0]
    # The closed inner folio lands on the same opaque archival sleeve subsequently seen in S03,
    # not a second portable folder disappearing from an open tabletop.
    dest=(4.77,5.654,.904)if ni==0 else(4.77,5.642,.896)
    fr.append((t,x+(dest[0]-x)*f,y+(dest[1]-y)*f,z+(dest[2]-z)*f,lift(t,ni),0,0))
   for o in (n,n+'_back'): p[o]=tr(*fr)
  # The officer briefly slips the carbon copy beneath the official folder.
  pp=[(0,*REF),(4.1,*REF),(6.1,4.71,5.56,1.035),(8.3,4.72,5.55,1.035),(10.9,4.38,5.64,1.229),(12.05,4.37,5.64,1.184),(13.15,4.43,5.62,1.067),(14.6,4.70,5.60,.931),(15.3,4.76,5.60,.902),(18,4.76,5.60,.902)]
  p['ceremony_copy']=tr(*[(t,*at(pp,t),-8*(1-min(1,max(0,(t-9)/3))),0,2)for t in frames]);p['ceremony_copy']['visible']=[[0,1],[15.4,1],[15.5,0],[18,0]]
  for s,dx in [('l',.078),('r',-.078)]:
   vals=[];w=[(0,1),(6.9,1),(9,1),(11,1),(14.55,.97),(15.55,0),(18,0)]
   for t in frames:
    x,y,z=at(pp,t);vals.append([t,x+dx,y+.031,z+.009,at(w,t)[0]])
   lock(a['major'],s,vals,[[0,.46],[8,.43],[12,.39],[13,0],[18,0]])
  cams=[
   [(0,3.85,4.59,1.51,4.69,5.30,1.16,35),(1.25,4.02,4.79,1.47,4.68,5.48,1.06,38),(4.4,4.11,4.83,1.41,4.68,5.48,1.064,42),(6.7,4.23,4.90,1.41,5.04,5.51,.979,40),(9.5,4.23,4.93,1.38,4.98,5.53,.982,35),(12.3,4.05,4.91,1.54,4.37,5.64,1.183,39),(14.4,3.98,4.68,1.54,4.68,5.5,1.12,35),(18,*nx['camera'][0][1:])],
   [(0,5.39,4.89,1.66,4.72,5.32,1.18,35),(1.6,5.35,4.80,1.48,4.68,5.48,1.054,39),(3.75,5.24,4.84,1.43,4.68,5.48,1.055,38),(5.5,5.34,4.92,1.41,5.04,5.51,.978,40),(9.3,5.29,4.92,1.36,5.04,5.53,.964,42),(11.55,5.21,4.94,1.67,4.37,5.64,1.20,36),(14.5,5.34,4.71,1.46,4.69,5.55,1.06,34),(18,*nx['camera'][0][1:])]][i]
  cam=[[t,*at(cams,t)] for t in sorted(set(frames)|{v[0]for v in cams})];clip=V+f'clips/ce10s02p{13+i}.json'
  write(root/clip,dict(version=1,clock='shot',baked=True,duration=18,camera=cam,actors=a,props=p))
  cast=[dict(role=r,model=V+MODELS[r]+'.glb',**({'when':{'eq':['state.'+r,'healthy']}}if r in ('denis','vera','asya','lida','marina','gleb')else{}))for r in a]
  rows=[dict(node='ceremony_g06',visibility=seat,photo=V+'portraits/e10_g06_official.webp')]
  for k in (['approved']if i==0 else ['cell','lens','correction']):
   rows.append(dict(node='ceremony_paper',visibility=seat,photo=V+'portraits/e10_text_'+k+'.webp',**({'when':{'eq':['flag.zolo.clip',k]}}if i else {})))
  units[f'E10.S02.P{13+i}']=dict(set='contest_hall',setup='measured',model=V+'e10_competition_hall.glb',dressing={'model':dst},clip=clip,cast=cast,portraits=rows)
 if attach:merge(root,'E10',{'schema':1,'shots':units},units)
 return units
if __name__=='__main__':
 import argparse
 q=argparse.ArgumentParser();q.add_argument('--attach',action='store_true');q.add_argument('--source-photo',type=Path);z=q.parse_args();create(attach=z.attach,photo=z.source_photo)
