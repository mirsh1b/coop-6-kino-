"""One authorised epilogue for the existing MA outcome. Re-use E01's real machine,
original movable sheet, neighbouring chairs, 40 mm lock and paper feed. One shared
copy (not independent private documents); no replay or outcome is introduced."""
from math import sin,cos,radians
from pathlib import Path
import json
from e09_print_set import ROOT,V,model,painted
from e02_street_reels import rig,hand,tr,write,MODELS
from e04_reels import at
from e04_balance import bake
from e06_relief_walk import bounded_linear
P=(-1.707475185394287,.4982898235321045,.9380000233650208);yaw=radians(138);C,S=cos(yaw),sin(yaw)
LOCK=[-3.06,-2.47,1.16,-.93,1.34,1.10,40]
TIMES=sorted(set([i/8 for i in range(161)]+[.20,.27,.3,1.4,4.35,6.6,7.22,7.4,7.72,9.3,11.38,14.2,17.4,19.5]))
def h(t,a,b):
 f=min(1.,max(0.,(t-a)/(b-a)));return f*f*(3-2*f)
def pose(t):
 feed=.134*h(t,.3,4.35);lift=h(t,7.72,11.38);settle=h(t,13.3,16.9)
 return P[0]+S*feed+.146*lift+.014*settle,P[1]-C*feed+.255*lift+.018*settle,P[2]+.272*lift-.018*settle,32*lift+4*settle
def spot(t,x,y,z):
 px,py,pz,tilt=pose(t);q=radians(tilt);a,b=x*C-y*S,x*S+y*C
 return [px+a,py+b*cos(q)-z*sin(q),pz+b*sin(q)+z*cos(q)]
PAPER={
 'A': ('Исправление внесено.','Исходник сохранён.'),
 'B': ('Конкурсная строка не заполнена.','Встреча семей состоялась.'),
 'C': ('Отчёт принят.','Обращения остаются в работе.'),
 'D': ('Два стола принимают заявления.','Проверка продолжается.'),
}
def layer(ending='A'):
 m=model();a,b=PAPER[ending]
 painted(m,'ma_print',[('ФОРМА   052  /  ПОПРАВКА',38),(a,50),(b,50)],palette=('f3e8c9','3b4e4c'),size=(960 if ending!='A' else 720,224))
 # Printed ink layer only; original paper thickness, paper corner and reverse stay the physical set01 mesh.
 def v(x,y):return (x*C-y*S,x*S+y*C,.00165)
 m.quad('final_form_ink','ma_print',v(-.102,-.101),v(.102,-.101),v(.102,-.040),v(-.102,-.040),[(0,1),(1,1),(1,0),(0,0)])
 return m
def actors():
 d=rig([(0,-1.80,1.02,16),(.27,-1.795,1.02,16),(2,-1.79,1.03,20),(4.5,-1.77,1.04,18),(6.6,-1.765,1.043,22),(8.2,-1.73,1.08,24),(11.38,-1.725,1.12,35),(15,-1.735,1.14,42),(20,-1.745,1.145,48)])
 v=rig([(0,-.52,1.04,-43),(2.2,-.55,1.035,-47),(4.35,-.67,1.043,-60),(6.6,-.93,1.035,-66),(7.7,-1.147,.996,-74),(9.5,-1.146,1.047,-76),(11.38,-1.07,1.135,-67),(15,-1.053,1.14,-65),(20,-1.045,1.142,-64)])
 for r,a in [('denis',d),('vera',v)]:
  de=r=='denis';a['neck']=[[0,21 if de else 5,0,0],[.27,19 if de else 6,1,1],[1.40,14,9 if de else -4,0],[2.43,11,8 if de else -12,0],[5.3,23 if de else 16,2,0],[7.4,24 if de else 13,-3 if de else -8,0],[9.3,22 if de else 18,2,1],[11.38,16,1,0],[14.2,12,9 if de else -8,0],[17.4,8,13 if de else -12,1],[20,12,6 if de else -6,0]]
  a['spine']=[[0,20 if de else 8,3 if de else -2,0],[.4,15 if de else 6,2 if de else -1,0],[1.4,11 if de else 8,3,0],[4.35,18 if de else 12,2,0],[7.3,24 if de else 23,3 if de else -3,0],[8.6,25 if de else 24,4 if de else -4,0],[11.4,15,3 if de else -3,0],[16,10,3 if de else -2,0],[20,8,4 if de else -3,0]]
  a['drop']=[[0,-.142 if de else -.02],[.4,-.14 if de else -.025],[1.4,-.095 if de else -.02],[4.35,-.125 if de else -.055],[6.8,-.165 if de else -.123],[7.72,-.177 if de else -.231],[8.7,-.158 if de else -.181],[11.38,-.055 if de else -.040],[16,-.025 if de else -.023],[20,-.022 if de else -.019]]
  keys=[];grips=[]
  for t in TIMES:
   if de:
    tgt=spot(t,-.005,-.132,.005);start=[-1.566,.687,.925];u=h(t,.28,4.1);target=[start[k]+(v-start[k])*u for k,v in enumerate(tgt)]
    w=at([[0,1],[.12,1],[.27,0],[3.3,0],[5.35,.51],[6.6,.89],[7.24,1],[20,1]],t)[0]
   else:target=spot(t,-.101,-.116,.0045);w=at([[0,0],[4.5,0],[6.15,.22],[7.2,.72],[7.68,1],[20,1]],t)[0]
   keys.append([t,*target,w]);grips.append([t,.25*w])
  side='l' if de else 'r';hand(a,side,keys,grips);a['hands'][side]['pad']='palm_locked';bake(a,20)
  for side,tab in a['feet'].items():a['feet'][side]=bounded_linear(tab)
 return {'denis':d,'vera':v}
def common_cast():
 # Same shared fixed lens as shift one. Keep the gaze exchange legible behind
 # the printer: hips transfer weight to the already fixed (world-space) feet.
 cast=actors()
 for role,delta,strength in [('denis',-.045,{6.6:.6,8.2:1,11.38:.5}),('vera',.135,{6.6:.12,7.7:1,9.5:1,11.38:.53})]:
  for key in cast[role]['root']:
   step=delta*strength.get(key[0],0);key[1]=round(key[1]+.90*step,5);key[2]=round(key[2]-.44*step,5)
 from e10_return_shoulder_keys import apply
 return apply(cast)

def register(root, rows):
 # PR.* is intentionally not an ordinary E10.Sxx.Pxx key. Preserve the chapter
 # slot validator and every unrelated entry in the shared catalog.
 f=root/'art/catalog.json';book=json.loads(f.read_bytes())
 for key,shot in rows.items():
  old=book['shots'].get(key)
  if old is not None and old!=shot:raise ValueError('conflicting printer shot '+key)
  book['shots'][key]=shot
 f.write_text(json.dumps(book,ensure_ascii=False,separators=(',',':'))+'\n')

def ending_ink(root, ending):
 path=V+'e10_return_printer_ink'+('' if ending=='A' else '_'+ending.lower())+'.glb'
 layer(ending).emit(root/path)
 return path

def create(root=ROOT):
 root=Path(root);sheet=[];ink=[]
 for t in TIMES:
  x,y,z,tilt=pose(t);sheet.append([t,x-P[0],y-P[1],z-P[2],tilt,0,0]);ink.append([t,x,y,z,tilt,0,0])
 props={'sheet':{**tr(*sheet),'visible':[[0,1],[20,1]],'edgePinch':[{'actor':'denis','hand':'l','x':.027},{'actor':'vera','hand':'r','x':-.072}]},'final_form_ink':tr(*ink)};clip=V+'clips/e10_final_printer_ma.json'
 write(root/clip,dict(version=1,clock='shot',baked=True,duration=20,camera=[[0,*LOCK],[20,*LOCK]],actors=common_cast(),props=props))
 shot=dict(set='office',setup='return-printer',model=V+'set01.glb',cast=[dict(role=r,model=V+MODELS[r]+'.glb') for r in ['denis','vera']],clip=clip)
 # Per-ending ink is private to the authored resolved view. The authored M
 # poses are the same in A–D, so there is only one physical animation.
 register(root,{'E10.PR.M'+e:{**shot,'dressing':{'model':ending_ink(root,e)}} for e in PAPER})
if __name__=='__main__':create()
