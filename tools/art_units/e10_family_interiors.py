"""Original, faceless family inserts. Each home has its own layout, possessions, practical light,
views and physical business; no assets or camera paths from a different family's room can be granted.
"""
from pathlib import Path
from math import sin,cos,pi
from io import BytesIO
from PIL import Image,ImageDraw
from e09_print_set import ROOT,V,model,top
from e02_street_reels import tr,write
from e04_reels import at
from family_call_units import install
T=[i/4 for i in range(73)]
STYLE={'nina':('a59f84','857e63','667678',1),'anton':('9f8468','8b7057','6b7862',-1),'timur':('a4a8a0','746c60','69818b',1),'asya':('988c92','79685c','6d7575',-1),'denis':('a2a094','797465','697369',-1),'vera':('b1a092','927662','6e8898',1),'home':('b39d80','997a57','66826a',1)}
def tube_line(w,n,m,points,r=.006,steps=8):
 for a,b in zip(points,points[1:]):w.tube(n,m,a,b,r,steps)
def room(kin):
 w=model();wall,wood,color,side=STYLE[kin]
 for n,h in [('family_wall',wall),('family_table',wood),('family_trim',color),('family_milk','cfc5ac'),('family_warm','dfb674'),('family_cloth','a59179'),('family_glass','c1c6b8'),('family_line','4e5652')]:w.mat(n,h,.83 if n!='family_glass'else .36,.04)
 B=w.box;n='family_room';B(n,'family_table',(0,.0,-.045),(4.5,4.2,.09));B(n,'family_wall',(0,1.79,1.28),(4.55,.12,2.58));B(n,'family_wall',(side*2.15,.0,1.28),(.11,3.54,2.58));B(n,'family_trim',(.0,1.697,.097),(4.43,.049,.194));
 # A domestic window, working latch, recess and linen blind; warm daylight in a shaded ordinary interior.
 wx=-side*.85;B(n,'family_trim',(wx,1.674,1.67),(1.30,.085,.982));B(n,'family_glass',(wx,1.62,1.67),(1.208,.013,.88));B(n,'family_milk',(wx,1.601,1.67),(.027,.016,.90));B(n,'family_milk',(wx,1.603,1.605),(1.205,.019,.027));B(n,'family_table',(wx,1.54,1.16),(1.41,.24,.064));
 for i in range(6):B(n,'family_cloth',(wx,1.59,2.04-i*.037),(1.23,.023,.023));
 B(n,'steel',(wx+side*.522,1.584,1.57),(.012,.029,.065));B('family_blind_weight','family_trim',(0,0,0),(.022,.028,.052));
 n='family_furniture';B(n,'family_table',(0,.35,.817),(1.77,.91,.068));B(n,'family_trim',(0,-.102,.813),(1.77,.018,.031));
 for x in (-.738,.738):
  for y in (.03,.687):B(n,'family_table',(x,y,.392),(.052,.057,.784));
 B(n,'family_trim',(0,.75,.73),(1.47,.038,.129));B(n,'family_milk',(side*1.41,1.29,.607),(.73,.41,1.195));B(n,'family_trim',(side*1.41,1.07,.619),(.695,.028,.046));
 # A different ordinary phone, with no identifiable numbers or private content.
 n='family_landline';B(n,'family_line',(.583,.594,.869),(.221,.14,.037));B(n,'family_trim',(.590,.602,.892),(.198,.112,.016));
 for i in range(3):
  for j in range(3):B(n,'family_milk',(.553+.015*i,.566+.014*j,.902),(.009,.009,.006))
 w.tube(n,'family_line',(.509,.623,.913),(.672,.623,.913),.013,10)
 for x in (.511,.671):B(n,'family_line',(x,.615,.909),(.045,.044,.035));
 pts=[(.679+.087*j/26,.607+.010*sin(j*.8),.862+.004*cos(j*.8))for j in range(27)];tube_line(w,n,'darkmetal',pts,.0022,6)
 ps={'family_blind_weight':tr(*[(t,wx+side*.61+.006*sin(t*1.12),1.58+.004*cos(t*1.12),1.25,0,0,4*sin(t*1.12))for t in T])};return w,ps

def paper_map(w):
 n='child_map';im=Image.new('RGB',(768,520),'#d9c99f');d=ImageDraw.Draw(im)
 for j in range(14):d.line([(0,j*41+12),(767,j*41+6)],fill='#cebc95',width=2)
 for j in range(9):d.line([(83*j+33,0),(83*j+41,519)],fill='#cfbc94',width=2)
 d.line([(30,480),(154,389),(195,395),(263,315),(412,289),(506,189),(658,144),(751,65)],fill='#71969a',width=27,joint='curve');
 for road in [[(2,118),(190,150),(283,141),(395,170),(604,127),(767,111)],[(19,287),(181,241),(282,274),(421,220),(613,259),(756,214)],[(150,18),(165,156),(211,233),(173,354),(205,497)],[(538,9),(568,135),(505,207),(555,300),(542,501)],[(348,31),(359,123),(324,189),(370,235),(399,371),(393,488)]]:d.line(road,fill='#8a7863',width=7,joint='curve')
 points=[(114,410),(162,358),(203,359),(247,298),(228,259),(311,249),(337,202),(416,211),(437,180),(503,176),(507,123),(563,100)];d.line(points,fill='#a15745',width=10,joint='curve')
 for x,y in ((114,410),(563,100)):d.ellipse((x-14,y-14,x+14,y+14),outline='#a15745',width=5)
 for x,y in [(86,145),(132,178),(245,112),(457,156),(602,206),(656,295),(285,355),(364,376),(527,384),(113,301)]:d.polygon([(x-9,y),(x,y-12),(x+11,y)],fill='#a47754');d.rectangle((x-7,y,x+8,y+12),fill='#b29c73')
 out=BytesIO();im.save(out,format='PNG');w.maps['child_crease']=('image/png',out.getvalue());w.mat('child_crease','ffffff',.98,0,'child_crease');x,y,z=-.075,.311,.855;width,depth=.601,.416
 # Map remains bent, including the child's crooked street across a real fold.
 for i,(l,r,za,zb)in enumerate([(-.5,-.13,0,.009),(-.13,.14,.009,.001),(.14,.5,.001,.012)]):
  w.quad(n,'child_crease',(x+width*l,y-depth/2,z+za),(x+width*r,y-depth/2,z+zb),(x+width*r,y+depth/2,z+zb),(x+width*l,y+depth/2,z+za),[(l+.5,1),(r+.5,1),(r+.5,0),(l+.5,0)])
 w.tube('family_crayon','family_trim',(0,0,0),(.109,.020,0),.0058,8);w.tube('family_crayon','oak',(.109,.020,0),(.126,.023,-.002),.0058,8,r2=.0008)
 for x,y in ((-.42,.56),(-.36,.584),(-.463,.54)):w.tube('desk_crayons','family_warm',(x,y,.861),(x+.093,y+.033,.861),.0045,7)
 return {'family_crayon':tr(*[(t,-.354-.010*(1-min(1,t/4))**2,.101,.861,0,0,3)for t in T])}

def bridge(w,complete=False):
 n='bridge_piers';B=w.box
 for x in (-.385,.255):
  B(n,'family_trim',(x,.311,.892),(.148,.212,.077));B(n,'family_warm',(x,.308,.947),(.168,.226,.034))
 for k in range(15 if complete else 12):
  x=-.394+.047*k;B(n,'family_table',(x,.312,.977),(.044,.144,.012));
 for side in (-1,1):
  y=.312+side*.079;end=.275 if complete else .127
  w.tube(n,'oak',(-.417,y,.97),(end,y,.97),.0095,8)
  for k in range(3 if complete else 2):
   x=-.396+k*.21;tube_line(w,n,'family_warm',[(x,y,.984),(x+.096,y,1.065),(x+.195,y,.984)],.008,8)
  w.tube(n,'family_warm',(-.395,y,1.068),(-.01 if not complete else .22,y,1.068),.0075,8)
 # The unused span and pins remain apart; the next bank isn't quietly completed by the cut.
 for k in range(2 if complete else 4):B('bridge_spares','family_warm',(.331+k*.030,.185,.857+k*.002),(.016,.145,.009))
 B('bridge_toy','family_trim',(0,0,.023),(.061,.042,.034));B('bridge_toy','family_warm',(.004,.001,.048),(.037,.034,.018))
 for x in (-.021,.021):
  for y in (-.022,.022):w.tube('bridge_toy','rubber',(x,y-.003,.014),(x,y+.003,.014),.012,8)
 return {'bridge_toy':tr(*[(t,-.296+.056*(1-(1-min(1,t/5.6))**2),.300,.981,0,0,0)for t in T])}

def optical(kin,seat,focus):
 fx,fy,fz=focus;i=list(STYLE).index(kin);s=-1 if seat=='denis'else 1;k=i%3
 knots=[(0,.84*s,-.79+.02*k,1.29+.058*k,fx+.17*s,fy+.01,fz+.047,37),(2.65,.78*s,-.69,1.237+.014*k,fx+.077*s,fy+.055,fz+.037,35),(6.18,.677*s,-.59,1.204+.035*k,fx+.024*s,fy+.038,fz+.025,34),(9.65,.602*s,-.54,1.18+.017*k,fx-.046*s,fy+.018,fz+.019,34),(13.1,.659*s,-.565,1.19+.023*k,fx-.066*s,fy+.01,fz+.022,35),(16.0,.735*s,-.641,1.246,fx+.018*s,fy+.041,fz+.025,35),(18,.783*s,-.674,1.263,fx+.093*s,fy+.074,fz+.046,36)];return [[t,*at(knots,t)]for t in sorted(set(T)|{p[0]for p in knots})]

def create(root=ROOT,kin='nina',activate=False):
 root=Path(root);w,ps=room(kin)
 if kin=='nina':ps.update(paper_map(w));focus=(-.04,.302,.87)
 elif kin in ('anton','home'):ps.update(bridge(w,kin=='home'));focus=(-.10,.308,.99)
 else:raise ValueError('unbuilt family')
 dm=V+f'e10_family_{kin}.glb';w.emit(root/dm);gr={}
 for i,seat in enumerate(('denis','vera'),3):
  cp=V+f'clips/e10_family_{kin}_{i:02}.json';write(root/cp,dict(version=1,clock='shot',baked=True,duration=18,camera=optical(kin,seat,focus),actors={},props=ps));gr[f'E10.S04.P{i:02}']={'family/'+kin:dict(set='reading_hall',setup='measured',model=dm,cast=[],clip=cp)}
 if activate:install(root,gr)
 return gr
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('kin',choices=('nina','anton','home'));p.add_argument('--activate',action='store_true');q=p.parse_args();create(kin=q.kin,activate=q.activate)
