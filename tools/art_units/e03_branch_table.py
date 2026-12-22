"""Final twenty-one seconds of E03.S02, tabletop evidence and an unanswered microphone.
Both roles share a moving open transport box. Only the assigned hand prop has readable ink.
The metal ring contacts its internal divider at scene +46.20 (local +12.20).
"""
from e03_court_entry import WORLD
from pathlib import Path
from math import sin,cos,pi,radians
from io import BytesIO
from PIL import Image,ImageDraw,ImageFont
from e03_court_model import Model
from e02_street_reels import ROOT,MODELS,rig,rows,tr,hand,write
from e04_balance import bake
from e04_reels import at
from merge_unit import write as merge
V='assets/visual/'
TABLE=.79;bx,by=-.23,.19

def material(seat):
 m=Model()
 for n,h,r,k in [('pine','ad8464',.87,0),('edge','927155',.84,0),('rubber','353b39',.90,0),('canvas','91887a',.91,0),('metal','9caba8',.36,.71),('dark','38474a',.58,.42),('stitch','d2c3a7',.81,0),('black','282d2e',.70,.08),('ink','9b9e8c',.76,0),('damp','626967',.70,.10),('glass','355354',.29,.50)]:m.mat(n,h,r,k)
 n='puck_table';m.box(n,'pine',(-.34,.20,TABLE-.025),(1.60,.78,.050));
 for x in (-1.04,.36):
  for y in (-.11,.51):m.box(n,'dark',(x,y,.383),(.047,.050,.765))
 m.box(n,'edge',(-.34,-.16,.729),(1.53,.042,.065));m.box(n,'canvas',(-.77,.16,TABLE+.006),(.38,.28,.012))
 # A real rubber puck: beveled dark pressing, shallow knurled edge, trace on the cloth.
 puck='real_rubber_puck';m.tube(puck,'rubber',(0,0,.002),(0,0,.006),.034,32,.038);m.tube(puck,'black',(0,0,.006),(0,0,.024),.038,32);m.tube(puck,'rubber',(0,0,.024),(0,0,.027),.038,32,.034)
 for i in range(32):
  a=2*pi*i/32;m.tube(puck,'rubber',(.038*cos(a),.038*sin(a),.008),(.038*cos(a+.048),.038*sin(a+.048),.021),.00065,5)
 if seat=='d':
  for x,y,a in [(-.017,-.008,.07),(-.012,-.006,.03),(-.003,-.002,-.04),(.002,.003,.1),(.009,.007,0)]:
   m.tube(puck,'ink',(x,y,.0276),(x+.003,y+.005+a*.01,.0280),.0007,6)
  for i in range(8):m.box(n,'black',(-.729+.006*i,.136+.007*sin(i*1.6),TABLE+.0128),(.002+.001*(i%3),.002,.001))
 # A washer has an actual hole, concentric burnished facets and a dark worn inside wall.
 ring='spare_steel_ring';R=.041;r=.018;h=.009
 for i in range(40):
  a,b=2*pi*i/40,2*pi*(i+1)/40
  def pt(rad,t,z):return rad*cos(t),rad*sin(t),z
  for mat,p,q,s,u in [('metal',pt(r,a,h),pt(R,a,h),pt(R,b,h),pt(r,b,h)),('dark',pt(r,b,0),pt(R,b,0),pt(R,a,0),pt(r,a,0)),('metal',pt(R,a,0),pt(R,b,0),pt(R,b,h),pt(R,a,h)),('dark',pt(r,b,0),pt(r,a,0),pt(r,a,h),pt(r,b,h))]:m.quad(ring,mat,p,q,s,u)
 box='competition_box';m.box(box,'pine',(0,0,.012),(.404,.238,.024));
 for x in (-.195,.195):m.box(box,'edge',(x,0,.057),(.014,.238,.09))
 for y in (-.112,.112):m.box(box,'pine',(0,y,.045),(.382,.014,.066))
 for x in (-.16,.16):m.box(box,'metal',(x,-.122,.046),(.032,.009,.041))
 # An inner divider is the single audible metal contact, not a fictional second puck.
 m.box(box,'dark',(.088,0,.045),(.012,.205,.037));m.box(box,'canvas',(-.057,.001,.025),(.271,.194,.003))
 lid='cabinet_lid';m.box(lid,'pine',(0,0,0),(.49,.28,.033));m.box(lid,'edge',(0,.124,-.023),(.47,.025,.02));
 for x in (-.16,.16):m.tube(lid,'metal',(x-.026,.124,.012),(x+.026,.124,.012),.009,10)
 # Camera and blank badge backing exist on both perspectives. Only the right seat receives printed ink.
 n='ceremony_camera';x,y=.70,.32;m.tube(n,'dark',(x,y,.08),(x,y,1.52),.025,10)
 for dx,dy in [(-.28,-.18),(.27,-.15),(0,.31)]:m.tube(n,'dark',(x,y,.48),(x+dx,y+dy,.024),.018,10)
 m.box(n,'dark',(x,y,1.53),(.23,.20,.14));m.tube(n,'black',(x,y-.095,1.54),(x,y-.19,1.54),.056,16);m.tube(n,'glass',(x,y-.19,1.54),(x,y-.191,1.54),.041,16)
 for xx in (x-.145,x+.145):m.tube(n,'stitch',(xx,y-.015,1.46),(xx,y-.016,1.353),.0022,6)
 m.box(n,'pine',(x,y-.018,1.27),(.357,.014,.171));
 if seat=='v':
  im=Image.new('RGB',(800,360),(224,216,185));d=ImageDraw.Draw(im);d.rounded_rectangle((14,14,785,345),16,outline=(68,81,73),width=6);f='/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'
  for text,yy,sz in [('ГЛАВНЫЙ',115,91),('ПО СПРАВЕДЛИВОСТИ',235,55)]:d.text((400,yy),text,anchor='mm',font=ImageFont.truetype(f,sz),fill=(43,62,55))
  b=BytesIO();im.save(b,'JPEG',quality=92);m.maps['printed_fairness']=('image/jpeg',b.getvalue());m.mat('printed','ffffff',.9,0,'printed_fairness')
  xx=x;yy=y-.027;zz=1.27;w=.170;h=.079;m.quad('quiet_queue_badge','printed',(xx-w,yy,zz-h),(xx+w,yy,zz-h),(xx+w,yy,zz+h),(xx-w,yy,zz+h),[(0,1),(1,1),(1,0),(0,0)])
 return m

def motion():
 # The box is returned to upright, with real palm contacts before the final pickup.
 tilt=rows((0,0),(4,0),(7.7,0),(9.4,-3),(10.7,-8),(11.8,-11),(12.2,-11),(13.0,-11),(15,-5),(17.2,0),(21,0))
 times=sorted({i/6 for i in range(127)}|{q[0] for q in tilt}|{11.55,11.80,12.05,12.20,12.28});box=[];washer=[];mh=[];mh2=[]
 for t in times:
  # The left side lifts and the ring rolls across less than eight centimetres until its rim touches the divider.
  a=at(tilt,t)[0];x=at([(0,-.038),(11.55,-.038),(11.80,-.030),(12.05,.010),(12.20,.041),(12.28,.040),(21,.040)],t)[0]
  # For positive blender Y roll the right lip is lower. User-facing angle has this sign.
  aa=-a;rr=radians(aa);pivot=.202*sin(rr)
  def trp(xx,yy,zz):return [bx+xx*cos(rr)+zz*sin(rr),by+yy,TABLE+.005+pivot-xx*sin(rr)+zz*cos(rr)]
  box.append([t,bx,by,TABLE+.005+pivot,0,aa,0]);washer.append([t,*trp(x,-.018,.0275),0,aa,0]);w=at([(0,0),(5,0),(7.7,.1),(9.2,1),(17.30,1),(18.4,0),(21,0)],t)[0]
  mh.append([t,*trp(.188,.09,.078),w]);mh2.append([t,*trp(-.18,.06,.076),w]);
 # The loose lid swings in a short gust. Gleb makes contact, co-moves with it then lays it down.
 lid=rows((0,-.89,.43,.815,0,0,0),(2.6,-.89,.43,.815,0,0,0),(3.25,-.89,.43,.825,4,-1,-1),(3.65,-.87,.45,.895,22,-4,-1),(4.05,-.86,.47,.962,38,-8,2),(4.45,-.86,.47,.965,40,-9,3),(5.15,-.88,.46,.932,31,-6,2),(6.3,-.89,.44,.854,11,-3,1),(7.05,-.89,.43,.815,0,0,0),(21,-.89,.43,.815,0,0,0))
 props={'court_bundle':tr((0,-2.16,1.41,.57),(21,-2.16,1.41,.57)),'court_deck':tr((0,-3.15,2.77,.061),(21,-3.15,2.77,.061)),'court_register':tr((0,-1.04,1.72,.51,-86),(21,-1.04,1.72,.51,-86)),'real_rubber_puck':tr((0,-.770,.16,TABLE+.013),(21,-.770,.16,TABLE+.013)),'competition_box':tr(*box),'spare_steel_ring':tr(*washer),'cabinet_lid':tr(*lid)}
 a={'gleb':rig([(0,-1.34,.83,154),(2.9,-1.27,.82,151),(3.8,-1.12,.78,148),(4.4,-1.12,.78,148),(5.8,-1.13,.77,149),(7.4,-1.22,.84,142),(9.3,-1.38,.88,131),(15,-1.39,.89,128),(21,-1.39,.89,114)],[(0,7,10,0),(2.8,12,-2,0),(4.2,30,-5,1),(6.8,20,6,-1),(9.2,5,-12,0),(15,6,9,0),(21,4,0,0)]),'marina':rig([(0,.17,.97,-160),(3.8,.14,.95,-152),(7,.07,.85,-155),(9.2,-.12,.65,-167),(12.8,-.13,.66,-172),(16.4,-.14,.65,-170),(18.9,-.08,.87,-146),(21,.06,.90,-135)],[(0,5,-13,0),(5,10,12,0),(9,27,-4,1),(12.2,19,-7,0),(15.2,13,16,1),(18,4,9,0),(21,5,-5,0)])}
 # Grips use the prop's authored contact point; boxes are never simply glued to the wrist.
 hand(a['marina'],'l',mh,rows((0,.07),(7.7,.10),(9.4,.74),(17.2,.72),(18.3,.05),(21,.04)));hand(a['marina'],'r',mh2,rows((0,.07),(7.7,.10),(9.4,.78),(17.2,.75),(18.4,.06),(21,.06)))
 gh=[]
 for t in sorted({i/7 for i in range(148)}|{q[0] for q in lid}):
  if t>21:continue
  q=at(lid,t);rx,ry,rz=map(radians,q[3:]);x,y,z=-.12,.045,.019;y,z=y*cos(rx)-z*sin(rx),y*sin(rx)+z*cos(rx);x,z=x*cos(ry)+z*sin(ry),-x*sin(ry)+z*cos(ry);x,y=x*cos(rz)-y*sin(rz),x*sin(rz)+y*cos(rz);gh.append([t,q[0]+x,q[1]+y,q[2]+z,at([(0,0),(2.7,0),(3.65,.45),(4.05,1),(6.4,1),(7.1,.63),(7.7,0),(21,0)],t)[0]])
 hand(a['gleb'],'r',gh,rows((0,.04),(3.65,.29),(4.12,.84),(6.55,.8),(7.4,.13),(21,.04)))
 for actor in a.values():bake(actor,21)
 return a,props

def create(root=ROOT):
 a,props=motion();root=Path(root);grants={};cams=[
 [[0,-1.87,-1.72,1.52,-.72,.20,.88,40],[2,-1.67,-1.49,1.49,-.80,.34,.90,41],[4.2,-1.51,-1.15,1.38,-.88,.45,.99,39],[6.6,-1.38,-.96,1.38,-.80,.32,.88,42],[8.6,-1.22,-.65,1.32,-.69,.16,.83,43],[10.5,-1.06,-.60,1.30,-.45,.17,.84,41],[12.2,-.85,-.54,1.34,-.25,.18,.84,46],[13.6,-.83,-.53,1.33,-.24,.18,.85,46],[16,-1.14,-.80,1.42,-.49,.18,.84,38],[18.6,-1.41,-1.16,1.53,-.42,.36,1.02,37],[21,-1.55,-1.37,1.51,-.42,.38,1.07,38]],
 [[0,2.36,-1.65,1.48,.46,.32,1.20,40],[2.5,2.20,-1.52,1.46,.27,.39,1.16,37],[4.6,1.94,-1.31,1.46,-.45,.57,1.17,37],[7.2,1.75,-1.18,1.44,-.45,.53,1.10,37],[10,1.71,-1.15,1.42,-.18,.31,.99,39],[12.2,1.65,-1.26,1.44,-.18,.32,1.02,37],[14.5,1.82,-1.46,1.51,.27,.37,1.16,38],[16.4,1.32,-1.03,1.42,.66,.29,1.30,40],[18.6,1.28,-.94,1.40,.69,.29,1.28,41],[21,1.57,-1.34,1.43,.44,.35,1.25,39]]]
 for n,seat,cam in zip((7,8),'dv',cams):
  tag=f'E03.S02.P0{n}';dress=V+f'e03_s02_table_{seat}.glb';clip=V+f'clips/ce03s02p0{n}.json';material(seat).emit(root/dress);write(root/clip,dict(version=1,clock='shot',baked=True,duration=21,camera=cam,actors=a,props=props));grants[tag]=dict(set='courtyard',setup='measured',model=WORLD,dressing={'model':dress},cast=[dict(role=r,model=V+MODELS[r]+'.glb') for r in a],clip=clip)
 merge(root,'E03',dict(schema=1,shots=grants),grants,replace=True)
if __name__=='__main__':create()
