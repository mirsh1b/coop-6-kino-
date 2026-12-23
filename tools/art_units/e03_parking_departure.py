"""Last six seconds before the night cut. Original cart and the reflected
yard lamp; a scoped, minimal marked edge only for the pre-existing true flag."""
from pathlib import Path
from math import sin,cos,pi
from e03_court_model import Model,ROOT
from e03_parking_opening import X,Y,V
from e02_street_reels import tr,rows,rig,hand,MODELS,write
from merge_unit import write as merge

def stock(seat,marked):
 w=Model()
 for k,h,r,m in [('frame','687d77',.44,.55),('enamel','d5d9c7',.68,.17),('cloth','526b68',.9,0),('paint','c7ba8a',.84,0),('tyre','49504a',.88,0),('notebook','d4cbae',.93,0),('ink','657368',.91,0),('screen','454e52',.36,.2),('lamp','e8d094',.31,.10),('faded','979f8c',.84,0),('case','525b58',.7,.1)]:w.mat(k,h,r,m)
 n='depart_stand';w.box(n,'frame',(0,0,.115),(.91,.42,.048));w.tube(n,'frame',(-.34,0,.12),(-.34,0,1.56),.021);w.tube(n,'frame',(.34,0,.12),(.34,0,1.56),.021);w.box(n,'enamel',(0,0,1.30),(.78,.039,.53))
 # Stylised identifier 03 (parking-zone number seen on both versions).
 for seg in [[-.14,.13,-.04,.13],[-.14,.13,-.14,-.035],[-.14,-.035,-.04,-.035],[-.04,-.035,-.04,.13],[.016,.13,.113,.13],[.113,.13,.113,-.035],[.015,.057,.113,.057],[.015,-.035,.113,-.035]]:
  ax,az,bx,bz=seg;w.tube(n,'frame',(ax,-.023,1.29+az),(bx,-.023,1.29+bz),.012,8)
 if seat=='v':
  # A wiped stripe and a few irregular chalk residues; no intact false winner's name.
  for i in range(10):w.box(n,'faded',(-.13+i*.027,-.021,1.16+.003*sin(i*3)),(.013+.006*cos(i),.002,.005))
 for sx in (-1,1):
  for sy in (-1,1):
   k='depart_wheel_'+('l' if sx<0 else 'r')+('f' if sy<0 else 'b');w.tube(k,'tyre',(0,-.015,0),(0,.015,0),.074,20);w.tube(k,'enamel',(0,-.016,0),(0,.016,0),.028,14)
 n='depart_lamp';w.tube(n,'frame',(0,0,0),(0,0,2.4),.031,12);w.box(n,'frame',(0,0,2.40),(.18,.15,.13));w.box(n,'lamp',(0,-.079,2.395),(.14,.009,.075))
 # Diffuse optical double image on the rear pane, not a second physical streetlamp.
 n='depart_reflection';w.box(n,'lamp',(0,0,0),(.026,.002,.013))
 n='depart_phone';w.box(n,'case',(0,0,0),(.065,.012,.127));w.box(n,'screen',(0,-.007,0),(.051,.002,.099))
 if seat=='d':
  n='private_map_edge';w.box(n,'notebook',(0,0,0),(.155,.006,.083))
  if marked:
   for a in range(2):w.tube(n,'ink',(-.031+a*.032,-.004,.020),(-.011+a*.032,-.004,-.009),.0018,9)
 return w
def stage(s,marked):
 sign=rows((0,X+1.86,Y+3.68,0),(.72,X+1.42,Y+3.68,0),(1.72,X+.67,Y+3.68,0),(2.62,X-.03,Y+3.68,0),(3.52,X-.86,Y+3.68,0),(4.58,X-1.67,Y+3.68,0),(6,X-2.67,Y+3.68,0))
 pp={'depart_stand':tr(*sign),'depart_lamp':tr((0,X+.43,Y+7.86,0),(6,X+.43,Y+7.86,0))}
 for sx in (-1,1):
  for sy in (-1,1):
   pp['depart_wheel_'+('l' if sx<0 else 'r')+('f' if sy<0 else 'b')]=tr(*[(t,x+sx*.335,y+sy*.14,.074,0,(x-(X+1.86))/.074*180/pi,0) for t,x,y,_ in sign])
 r='denis' if s=='d' else 'vera';d=-1 if s=='d' else 1;rx,ry=X+d*.40,Y-.025
 a=rig([(0,rx,ry,d*4),(1.6,rx,ry,d*5),(3.9,rx+d*.005,ry,d*7),(6,rx,ry,d*4)],[(0,1,d*7,0),(.66,6,-d*4,0),(2.1,2,-d*9,0),(3.33,-3,d*13,1),(4.7,1,d*18,1),(6,1,d*9,0)],[(0,2,0,0),(2,5,-d*2,0),(4,1,d*1,0),(6,1,0,0)])
 a['drop']=[[0,-.52],[2.5,-.51],[6,-.52]];a['feet']={n:[[0,rx+k*.153,ry-.34,.213],[6,rx+k*.153,ry-.34,.213]] for n,k in [('l',1),('r',-1)]}
 ph=rows((0,rx+d*.17,ry-.16,.89,0,0,d*13),(.65,rx+d*.17,ry-.14,1.105,0,0,d*9),(2.05,rx+d*.163,ry-.135,1.13,0,0,d*11),(3.62,rx+d*.170,ry-.135,1.11,0,0,d*8),(4.90,rx+d*.19,ry-.18,.89,0,0,d*15),(6,rx+d*.20,ry-.17,.826,0,0,d*11));pp['depart_phone']=tr(*ph)
 hand(a,'r' if d<0 else 'l',[[t,x+d*.032,y+.018,z-.015,1] for t,x,y,z,*_ in ph],[[0,.61],[3.6,.64],[6,.51]])
 if s=='d':
  p=rows((0,rx+.14,ry-.245,.862,-12,0,-12),(1.20,rx+.155,ry-.25,.904,-17,0,-10),(2.41,rx+.15,ry-.23,.873,-14,0,-8),(3.25,rx+.135,ry-.20,.762,-3,0,-5),(6,rx+.128,ry-.19,.754,-3,0,-5));pp['private_map_edge']=tr(*p)
  hand(a,'l',[[t,x+.051,y+.006,z-.023,1] for t,x,y,z,*_ in p],[[0,.41],[3,.43],[6,.42]])
 # Small moving reflected highlight enters only at the cut, at measured rear-window height.
 pp['depart_reflection']={**tr((0,X+.24,Y+1.016,1.132),(4.5,X+.24,Y+1.016,1.132),(6,X+.19,Y+1.033,1.147)),'visible':[[0,0],[4.42,0],[4.45,1],[6,1]]}
 # The first lens is inside its own half, low and looking back towards the page;
 # both thereafter look out the rear glass as the wheeled sign passes in depth.
 # Edit between two physical camera positions; a dolly through a solid seat blocks both roles.
 cam=[[0,rx+d*.12,ry-.53,1.041,rx-d*.08,ry-.18,.947,38],[1.20,rx+d*.12,ry-.51,1.065,rx-d*.10,ry-.19,.952,40],[1.899,rx+d*.115,ry-.50,1.077,rx-d*.10,ry-.18,.955,39],[1.900,rx+d*.05,ry+.43,1.195,X+.42,Y+3.68,1.30,42],[2.78,rx+d*.05,ry+.43,1.195,X-.12,Y+3.3,1.28,41],[3.56,rx+d*.03,ry+.45,1.194,X-.77,Y+3.68,1.29,44],[4.48,rx+d*.025,ry+.46,1.20,X-.08,Y+3.6,1.31,39],[5.3,rx+d*.045,ry+.48,1.17,X+.18,Y+1.04,1.145,37],[6,rx+d*.05,ry+.49,1.17,X+.19,Y+1.035,1.144,40]]
 return {r:a},pp,cam
def create(root=ROOT):
 root=Path(root);gr={}
 for i,s,m in [(7,'d',False),(8,'v',False),(9,'d',True)]:
  dr=V+f"e03_depart_{s}{'m' if m else 'n'}.glb";stock(s,m).emit(root/dr);a,p,cam=stage(s,m);fp=V+f'clips/ce03s05p{i:02}.json';write(root/fp,dict(version=1,clock='shot',baked=True,duration=6,camera=cam,actors=a,props=p));gr[f'E03.S05.P{i:02}']=dict(set='courtyard',setup='measured',model=V+'e03_park_car.glb',dressing=dict(model=dr),cast=[dict(role=r,model=V+MODELS[r]+'.glb') for r in a],clip=fp)
 merge(root,'E03',dict(schema=1,shots=gr),gr,replace=True)
if __name__=='__main__':create()
