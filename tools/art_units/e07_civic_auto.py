"""Original understated municipally used wagon, posed rims, reflecting mirror and shared inspection props."""
from pathlib import Path
import math, io, random, struct, json
from PIL import Image,ImageDraw
from e03_court_model import Model,ROOT
from e07_civic_link import V,image,BOARD,LAMP
WHEELS={'fl':(-.882,1.265,.312),'fr':(.882,1.265,.312),'rl':(-.882,-1.31,.312),'rr':(.882,-1.31,.312)}
MIRROR=(-1.060,.715,1.172)
SEAL=(-1.63,.405,1.100); PHOTO=(-1.65,.630,1.089); CARD=(-2.33,.532,1.093)
SEAT=(-.39,.33,.520)
def linear(a,b,u):return [x+(y-x)*u for x,y in zip(a,b)]
def optic(m):
 # Stable, authored reflection during the stopped long-lens close insert. The visible surfaces correspond
 # to the actual garage exit, roof and wet pavement; this is not a dynamic player camera texture.
 rng=random.Random(1809);w,h=400,184;im=Image.new('RGB',(w,h),(104,126,126));d=ImageDraw.Draw(im)
 d.polygon([(0,0),(w,0),(w,48),(0,68)],fill=(64,85,87));d.polygon([(0,74),(w,47),(w,h),(0,h)],fill=(84,100,98))
 d.polygon([(40,42),(290,34),(329,135),(23,159)],fill=(129,147,143));d.polygon([(53,57),(285,49),(302,119),(39,138)],fill=(168,185,176))
 d.polygon([(57,108),(249,84),(307,113),(37,148)],fill=(98,120,112));d.polygon([(58,135),(244,106),(258,108),(67,138)],fill=(177,164,132))
 for i in range(3):
  x=80+i*94;d.line((x,33,x+15,49),fill=(199,199,177),width=4)
 for j in range(95):
  x,y=rng.randrange(w),rng.randrange(h);r=rng.randint(1,3)
  d.ellipse((x,y,x+r,y+r),fill=(140+(j%8),160+(j%8),157+(j%8)))
 image(m,'mirror_civic',im);m.mat('mirror_civic','d3ded7',.23,.20,'mirror_civic')
 # The shared bench picture shows the same painted bay from the opposite side.
 ph=im.transpose(Image.Transpose.FLIP_LEFT_RIGHT).crop((20,12,374,171));image(m,'bench_photo',ph);m.mat('bench_photo','d6d3bc',.69,0,'bench_photo')
def detail():
 m=Model(); optic(m)
 for k,c,r,z in [('body','495958',.35,.35),('bodytop','596b69',.37,.29),('bumper','3b4645',.66,.08),('rubber','2c3433',.89,.02),('rubberlight','3a4240',.81,.06),('hub','a7aeaa',.47,.56),('window','a4b9ae',.20,.12),('interior','323b38',.84,0),('seat','656965',.96,0),('tail','84413e',.39,.08),('day','ddd9bd',.38,.06),('chrome','909f96',.40,.53),('lampback','c1b895',.59,0),('paper','beba9f',.75,0),('blot','876e59',.72,0),('seal','9faea3',.42,.25),('sealcord','8b5949',.85,0)]:
  m.mat(k,c,r,z)
 b=m.box;q=m.quad;t=m.tube;n='civic_wagon'
 # Rounded cross-sections trend continuously into nose and tail, intersecting only the axle surfaces beneath doors.
 station=[(-2.04,.71,.415,.785),(-1.91,.891,.35,.900),(-1.58,.928,.31,.968),(-1.17,.933,.304,1.005),(-.78,.923,.31,1.033),(.20,.918,.324,1.027),(.72,.925,.319,1.008),(1.17,.931,.307,.973),(1.58,.918,.322,.930),(1.91,.843,.365,.822),(2.052,.684,.422,.743)]
 arc=[(-.78,0),(-.94,.16),(-1,.50),(-.95,.80),(-.79,1),(.79,1),(.95,.80),(1,.50),(.94,.16),(.78,0)]
 def sect(s):
  y,w,z,a=s;return [(w*u,y,z+(a-z)*v) for u,v in arc]
 for i in range(len(station)-1):
  a,b1=sect(station[i]),sect(station[i+1])
  for j in range(len(arc)-1):
   # True visible tire pockets: break the rocker's knee only around each rim, not cleanly through the fender.
   hit=abs((station[i][0]+station[i+1][0])*.5-1.28)<.37 or abs((station[i][0]+station[i+1][0])*.5+1.30)<.37
   if hit and j in (0,1,7,8):continue
   if j==4:
    # Give the occupied passenger cabin an actual opening. The old cross-
    # section stretched a horizontal body-coloured quad across every seat
    # at shoulder height. Preserve nose/trunk decks, pressed door edges,
    # and panel continuity; this is one physical wagon for all views.
    y0,y1=station[i][0],station[i+1][0]
    bounds=sorted({y0,y1,*[y for y in (-1.36,.91) if y0<y<y1]})
    for ya,yb in zip(bounds,bounds[1:]):
     def ends(y):
      f=(y-y0)/(y1-y0);return [tuple(x+(z-x)*f for x,z in zip(a[k],b1[k])) for k in (4,5)]
     l,r=ends(ya);s,v=ends(yb)
     if -1.36 < (ya+yb)/2 < .91:
      for side,u,endpt in [(-1,l,s),(1,r,v)]:
       u1=(side*.684,ya,u[2]-.012);t1=(side*.684,yb,endpt[2]-.012)
       q(n,'bodytop',u,endpt,t1,u1);q(n,'interior',u1,t1,(side*.661,yb,.412),(side*.661,ya,.412))
     else:q(n,'bodytop',l,r,v,s)
   else:q(n,'body',a[j],a[j+1],b1[j+1],b1[j])
 # Boot bulkhead and dark footwell close the remaining shell below the seats;
 # no outside sky or road is visible through a floor hole.
 b(n,'interior',(0,-.225,.367),(1.392,2.29,.087))
 b(n,'interior',(0,-1.337,.691),(1.385,.051,.591))
 b(n,'interior',(0,.890,.703),(1.384,.054,.612))
 for idx,rev in ((0,False),(-1,True)):
  ps=sect(station[idx]);m.mesh[n]['bumper'].face(ps[::-1] if rev else ps)
 b(n,'bumper',(0,-2.015,.423),(1.53,.121,.113));b(n,'bumper',(0,2.008,.465),(1.51,.115,.109))
 b(n,'chrome',(0,2.070,.656),(.845,.021,.081))
 for k in range(8):b(n,'rubber',(0,2.083,.614+.011*k),(.818,.010,.005))
 for sg in (-1,1):
  for y,k,zz in [(-2.015,'tail',.72),(2.018,'day',.710)]:
   b(n,k,(sg*.63,y,zz),(.377,.062,.105))
  b(n,'chrome',(sg*.901,-.413,.918),(.053,.133,.029));b(n,'chrome',(sg*.903,.508,.915),(.046,.128,.028))
  # A physically inset ventilation grill lives on the outside panel, never in the trunk cavity.
  if sg>0:
   for j in range(5):b(n,'rubber',(.922,-1.70+.039*j,.904),(.028,.016,.026))
 for y in (-1.71,1.25):
  b(n,'rubber',(0,y,.344),(1.542,.196,.137))
 # Windshield / rails / visible cabin (heavy green edge, clear centres).
 lo=[(-.810,-1.41,.997),(.810,-1.41,.997),(.809,1.04,1.005),(-.809,1.04,1.005)]
 hi=[(-.698,-1.04,1.514),(.698,-1.04,1.514),(.660,.42,1.511),(-.660,.42,1.511)]
 q(n,'bodytop',*hi);q(n,'bodytop',(-.57,-1.058,1.519),(.57,-1.058,1.519),(.52,.46,1.518),(-.52,.46,1.518))
 for a,c in zip(lo,hi):t(n,'rubber',a,c,.039,12)
 for j in range(4):t(n,'rubber',hi[j],hi[(j+1)%4],.022,10);t(n,'body',lo[j],lo[(j+1)%4],.025,10)
 for sg,j in [(-1,0),(1,1)]:
  t(n,'rubber',(sg*.793,-.225,1.012),(sg*.689,-.255,1.512),.036,12)
  t(n,'bodytop',(sg*.760,-1.20,1.136),(sg*.719,-.93,1.519),.025,10)
 for j in range(4):q('civic_windows','window',lo[j],hi[j],hi[(j+1)%4],lo[(j+1)%4])
 # Steering wheel / cloth seat intentionally visible through the physical driver's side window.
 b(n,'interior',(0,.79,1.049),(1.51,.289,.139));b(n,'interior',(0,-.02,.52),(.18,.98,.46))
 for sg in (-1,1):
  b(n,'seat',(sg*.384,.015,.54),(.43,.50,.153));b(n,'seat',(sg*.384,-.235,.817),(.429,.115,.599));b(n,'seat',(sg*.384,-.275,1.173),(.207,.086,.165))
 b(n,'seat',(0,-.88,.626),(1.27,.52,.161));b(n,'seat',(0,-1.14,.886),(1.24,.14,.53))
 def steer(j):
  a=j*math.tau/24;return (-.39+.119*math.cos(a),.718-.038*math.sin(a),1.004+.114*math.sin(a))
 for j in range(24):t(n,'rubber',steer(j),steer(j+1),.012,8)
 for j in (0,8,16):t(n,'interior',(-.39,.718,1.004),steer(j),.014,8)
 t(n,'interior',(-.39,.718,1.004),(-.39,.83,1.004),.027,12)

 # Mirror facets: an actual stalk, recessed elliptic glass, gasket and independently authored reflection.
 mx,my,mz=MIRROR;t(n,'rubber',(-.822,.69,1.109),(-1.035,.737,1.156),.044,14)
 def rim(name,material,rx,rz,y,N):
  ps=[(mx+(rx*math.cos(j*2*math.pi/N)),my+y-.26*rx*math.cos(j*2*math.pi/N),mz+rz*math.sin(j*2*math.pi/N)) for j in range(N)]
  for i in range(N):
   a=math.pi*2*i/N;c=math.pi*2*(i+1)/N;center=(mx,my+y,mz);u=lambda d:(.5+.49*math.cos(d),.5-.49*math.sin(d))
   m.mesh[name][material].face([center,ps[i],ps[(i+1)%N]],[(.5,.5),u(a),u(c)])
  return ps
 f=rim('civic_mirror','rubber',.154,.093,.017,32);back=rim('civic_mirror','bodytop',.128,.074,.073,32)
 for j in range(32):q('civic_mirror','bodytop',f[j],back[j],back[(j+1)%32],f[(j+1)%32])
 rim('civic_mirror','mirror_civic',.135,.070,.012,32)
 for key,(x,y,z) in WHEELS.items():
  n='civic_wheel_'+key;sg=1 if x>0 else -1
  t(n,'rubber',(-.106,0,0),(.106,0,0),.307,40);t(n,'rubberlight',(-.109,0,0),(.109,0,0),.247,40)
  t(n,'hub',(-.112,0,0),(.112,0,0),.197,36);t(n,'rubber',(-.115,0,0),(.115,0,0),.157,32)
  for j in range(7):
   z1=math.cos(2*math.pi*j/7);y1=math.sin(2*math.pi*j/7)
   t(n,'hub',(sg*.117,y1*.063,z1*.063),(sg*.118,y1*.168,z1*.168),.022,9)
  t(n,'hub',(-.122,0,0),(.122,0,0),.066,24)
  for j in range(28):
   a=math.pi*2*j/28;u=math.sin(a);v=math.cos(a);t(n,'rubberlight',(-.071,.306*u,.306*v),(.068,.306*u,.306*v),.0025,6)
 # Props use explicit small origins to make contact sampleable and keep the trunk closed.
 n='civic_wet_seal';b(n,'seal',(0,0,0),(.072,.048,.009))
 for i in range(8):b(n,'chrome',(-.023+i*.006,.006+(i%3)*.008,.005),(.002,.021,.001))
 t(n,'sealcord',(-.026,0,-.003),(-.052,-.023,-.006),.0028,8);t(n,'sealcord',(-.052,-.023,-.006),(-.067,-.018,-.005),.0026,8)
 n='civic_bench_photo';b(n,'paper',(0,0,0),(.149,.111,.004));q(n,'bench_photo',(-.069,-.049,.0025),(.069,-.049,.0025),(.069,.049,.0025),(-.069,.049,.0025),[(0,1),(1,1),(1,0),(0,0)])
 n='civic_card';b(n,'paper',(0,0,0),(.157,.098,.006))
 for i in range(6):b(n,'chrome',(-.017,-.036+i*.012,.004),(.091,.0025,.0018))
 n='civic_card_note';b(n,'blot',(0,0,0),(.053,.025,.002))
 n='civic_clock';t(n,'rubber',(0,0,.001),(0,0,.012),.076,28);t(n,'paper',(0,0,.013),(0,0,.015),.064,28)
 t(n,'body',(0,0,.016),(.029,.013,.017),.0017,6);t(n,'blot',(0,0,.017),(-.015,.042,.017),.0014,6)
 n='civic_direction';b(n,'bodytop',(0,0,0),(.44,.033,.20))
 for sg in (-1,1):
  q(n,'day',(-.144,sg*.019,-.015),(.115,sg*.019,-.015),(.115,sg*.019,.015),(-.144,sg*.019,.015));m.mesh[n]['day'].face([(.058,sg*.02,-.058),(.158,sg*.02,0),(.058,sg*.02,.058)])
 m.mat('crate','726f5c',.81,0);m.mat('web','434e4a',.91,0);m.mat('tile_pool','566c68',.40,.17);m.mat('chalk_faint','92a4a0',.38,.13)
 for key in ('a','b'):
  n='civic_crate_'+key;b(n,'crate',(0,0,.117),(.387,.345,.233))
  for sg in (-1,1):
   b(n,'chrome',(sg*.130,0,.235),(.061,.337,.009));b(n,'chrome',(sg*.13,.174,.159),(.061,.012,.141))
  b(n,'web',(0,.176,.162),(.135,.019,.032));b(n,'paper',(.096,0,.240),(.106,.099,.003))
 n='civic_wet_tile';q(n,'tile_pool',(-.24,-.26,0),(.33,-.20,0),(.32,.33,0),(-.29,.29,0))
 for j in range(13):
  y=-.19+j*.025;x=.024*math.sin(j*.83);a=(.18 if j%3 else .132)
  q(n,'chalk_faint',(x-a,y,.0018),(x+a,y+.004,.0018),(x+a-.005,y+.009,.0018),(x-a+.006,y+.007,.0018))
 n='civic_house_number';b(n,'paper',(0,0,0),(.024,.158,.095))
 for y in (-.039,.044):
  for z in (-.025,0,.025):b(n,'blot',(-.013,y,z),(.004,.035,.005))
  for z in (-.012,.013):b(n,'blot',(-.012,y+.017,z),(.004,.005,.021))
 n='civic_dash_reflect';q(n,'mirror_civic',(-.10,-.026,0),(.10,-.026,0),(.10,.024,0),(-.10,.024,0),[(0,1),(1,1),(1,0),(0,0)])
 for j in range(20):
  a=j*math.tau/20;v=(j+1)*math.tau/20
  m.mesh[n]['chalk_faint'].face([(.026*math.cos(a),.019*math.sin(a),.002),(.030*math.cos(a),.022*math.sin(a),.002),(.030*math.cos(v),.022*math.sin(v),.002),(.026*math.cos(v),.019*math.sin(v),.002)])

 return m
def finish(dst):
 dst=Path(dst);raw=dst.read_bytes();l=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+l]);tail=raw[20+l:]
 for m in g['materials']:
  m['doubleSided']=True
  if m['name']=='window':m.update(name='clear_glass',alphaMode='BLEND');m['pbrMetallicRoughness']['baseColorFactor'][-1]=.20
 for n in g['nodes']:
  if n['name'].startswith('civic_'):n.setdefault('extras',{}).update(stageGrantOnly=True)
 j=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode();j+=b' '*(-len(j)%4);dst.write_bytes(struct.pack('<5I',0x46546c67,2,20+len(j)+len(tail),len(j),0x4e4f534a)+j+tail)
def create(root=ROOT):
 dst=Path(root)/(V+'e07_civic_auto.glb');detail().emit(dst);finish(dst)
if __name__=='__main__':
 import sys
 create(*sys.argv[1:])
