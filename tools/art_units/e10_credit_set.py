"""Quiet disused duty-wing archive just beyond the authored final printer room.
Original details only, no readable records, faces or identities in any common prop."""
import struct,json,math,random
from pathlib import Path
from e03_court_model import Model,ROOT,texture_from_set,align,js
V='assets/visual/'
DESK=(0,.7,.95);FOLDER=(-.41,.84,.964);RADIO=(.70,.895,.967);DIAL=(.736,.849,1.112)
BOX=(-.753,.841,.963);HOUR=(.701,2.25,1.912)
COOK={'denis':(.690,.699,.966),'vera':(.693,.693,.966)}
def palette():
 m=Model();m.maps.update(wood=texture_from_set('oak-albedo'),plaster=texture_from_set('plaster-albedo'))
 for k,h,r,v,tex in [('timber','a39e84',.73,0,'wood'),('wall','ccc7ac',.88,0,'plaster'),('floor','675e50',.89,0,'wood'),('dark','384943',.81,0,None),('window','a4b9ae',.29,.17,None),('oakedge','8f826b',.64,.04,None),('ink','6b7162',.86,0,None),('page','dbd2b4',.92,0,None),('wool','96978b',.93,0,None),('steel','87918b',.42,.37,None),('brass','a19671',.58,.36,None),('tongue','a4745b',.68,.04,None),('paperedge','a99e87',.95,0,None),('mm','ded7bd',.65,0,None),('pencil','a28659',.80,0,None),('shine','cbd0a7',.38,.29,None),('rubber','424e47',.69,0,None),('red','845c53',.68,.13,None),('smalt','4d7378',.52,.11,None)]:
  m.mat(k,h,r,v,tex)
 return m
def common():
 m=palette();b=m.box;t=m.tube;q=m.quad;n='set_credit_archive'
 b(n,'floor',(0,.85,-.093),(8.2,6.65,.186));b(n,'wall',(0,2.39,1.44),(6.7,.21,2.88));b(n,'wall',(-3.25,.84,1.43),(.23,3.27,2.86));b(n,'wall',(3.25,.90,1.43),(.23,3.12,2.86))
 for j in range(13):
  x=-3.64+j*.60;b(n,'ink',(x,.85,.002),(.006,5.51,.004))
 b(n,'dark',(0,2.267,.36),(6.55,.026,.72));b(n,'oakedge',(0,2.233,.727),(6.55,.045,.045))
 # Tall shutter next to the shelving; close focus keeps the hand motion in lit midtones.
 for x in (-1.84,1.84):
  b(n,'dark',(x,2.255,1.84),(1.0,.078,1.58));b(n,'window',(x,2.209,1.88),(.906,.020,1.48))
  for j in range(9):b(n,'timber',(x,2.169,1.208+j*.15),(.951,.054,.083))
  for d in (-.497,.497):b(n,'oakedge',(x+d,2.150,1.88),(.062,.082,1.58))
 # Original linen edges, hinges, used marks and drawer rails.
 x,y,z=DESK
 b(n,'timber',(x,y,z-.041),(2.53,.783,.082));b(n,'oakedge',(x,y-.397,z-.058),(2.55,.038,.113))
 b(n,'dark',(x,y,z-.127),(2.46,.717,.086));b(n,'wool',(x,y,z+.003),(2.19,.636,.008))
 for a in (-1.105,1.105):
  for c in (-.33,.33):b(n,'dark',(x+a,y+c,.408),(.052,.057,.816))
 for j in range(6):
  bx=-1.24+j*.416;b(n,'timber',(bx,2.17,.944),(.392,.30,1.925));b(n,'oakedge',(bx,1.998,1.472),(.38,.069,.032))
  for k in range(4):b(n,'dark',(bx,1.994,.25+k*.241),(.371,.069,.20));b(n,'brass',(bx,1.944,.282+k*.241),(.085,.021,.022))
 for j in range(32):
  a=-1.07+.068*j;b(n,'ink',(a,.374,.957),(.002+(j%3)*.0004,.018,.002))
 for x in (-2.32,2.34):
  b(n,'oakedge',(x,2.22,2.32),(.19,.084,.173));b(n,'shine',(x,2.156,2.283),(.102,.062,.105))
 # Wall clock moved by a real axis. No time appears as a clinical claim in the credits.
 x,y,z=HOUR;t(n,'ink',(x,y+.027,z),(x,y-.011,z),.156,38)
 t(n,'page',(x,y-.011,z),(x,y-.016,z),.137,38)
 for j in range(12):
  u=j*math.tau/12
  t(n,'ink',(x+.107*math.sin(u),y-.020,z+.107*math.cos(u)),(x+.121*math.sin(u),y-.020,z+.121*math.cos(u)),.0029,8)
 t(n,'ink',(x,y-.021,z),(x-.051,y-.022,z+.027),.0042,8)
 t('credit_second','tongue',(0,0,-.021),(.0001,0,.117),.0025,8)
 t('credit_second','ink',(0,.001,0),(0,-.005,0),.0062,12)
 # Neutral working binder and closing cover. Left spine is the pivot of the actual book.
 b('credit_folder_base','ink',(0,0,-.011),(.428,.308,.031));b('credit_folder_base','page',(.01,.015,.009),(.385,.259,.022))
 for j in range(11):b('credit_folder_base','paperedge',(.028,-.091+.020*j,.021),(.273,.0024,.0015))
 b('credit_folder','wool',(.213,0,0),(.426,.303,.012));b('credit_folder','dark',(.034,0,0),(.068,.325,.013))
 b('credit_folder','paperedge',(.20,-.041,.008),(.132,.076,.003))
 # Soft canvas crate common to both views. No family object is part of this shared mesh.
 b('credit_box','timber',(0,0,.111),(.481,.362,.224));b('credit_box','oakedge',(0,0,.226),(.493,.374,.029))
 for dx in (-.217,.217):
  b('credit_box','dark',(dx,-.189,.147),(.030,.019,.177));b('credit_box','brass',(dx,-.202,.202),(.055,.016,.027))
 t('credit_box','rubber',(-.12,-.213,.145),(.123,-.213,.145),.012,12)
 for y in (-.169,.167):b('credit_box','paperedge',(0,y,.247),(.415,.013,.003))
 # Soft-loop cable and affordable tabletop radio. Knob parked at the true position.
 b('credit_radio','dark',(0,0,.071),(.294,.177,.142));b('credit_radio','steel',(0,-.092,.075),(.278,.018,.126))
 b('credit_radio','mm',(-.041,-.105,.096),(.122,.013,.04))
 for j in range(12):b('credit_radio','ink',(-.113+j*.020,-.102,.048),(.006,.009,.038))
 for i in range(12):
  u=i*math.tau/12;v=(i+1)*math.tau/12
  t('credit_radio','rubber',(-.09+.077*math.cos(u),.163+.048*math.sin(u),.009),(-.09+.077*math.cos(v),.163+.048*math.sin(v),.009),.004,8)
 t('credit_dial','rubber',(0,0,0),(0,0,.027),.025,20)
 t('credit_dial','brass',(0,0,.029),(.017,0,.030),.003,8)
 b('credit_channel','shine',(0,0,0),(.021,.004,.004));b('credit_dark','rubber',(0,0,0),(.021,.004,.004))
 # Quiet separate bundle slip; fold provides light-catch detail, no private label texture.
 for j in range(7):
  x=-.12+j*.035;nx=x+.035
  def f(x,y):return (x,y,.005+.014*math.cos(10*x+7*y)+.002*math.cos(34*x))
  q('credit_slip','page',f(x,-.063),f(nx,-.063),f(nx,.066),f(x,.066))
 for j in range(3):t('credit_slip','paperedge',(-.083,-.029+j*.028,.022),(.071,-.023+j*.028,.017),.0014,7)
 return m
def private(seat):
 m=palette();n='credit_own_memory';b=m.box;t=m.tube;q=m.quad
 if seat=='vera':
  # Her side alone can see the ceramic. There is no note, photo, likeness or private text embedded.
  for j in range(32):
   a=math.tau*j/32;c=math.tau*(j+1)/32
   for z,r,z2,r2 in ((.002,.032,.029,.041),(.029,.041,.064,.043),(.064,.043,.081,.044)):
    q(n,'smalt',(r*math.cos(a),r*math.sin(a),z),(r*math.cos(c),r*math.sin(c),z),(r2*math.cos(c),r2*math.sin(c),z2),(r2*math.cos(a),r2*math.sin(a),z2))
   t(n,'shine',(.044*math.cos(a),.044*math.sin(a),.082),(.044*math.cos(c),.044*math.sin(c),.082),.0017,7)
  for j in range(18):
   a=math.tau*j/18;c=math.tau*(j+1)/18;t(n,'smalt',(.055+.021*math.cos(a),0,.049+.025*math.sin(a)),(.055+.021*math.cos(c),0,.049+.025*math.sin(c)),.007,9)
  t(n,'smalt',(0,0,.002),(0,0,.013),.032,22);t(n,'ink',(0,0,.014),(0,0,.015),.030,22)
 elif seat=='denis':
  t(n,'ink',(0,0,.0),(0,0,.016),.040,28)
  for z,r,z2,r2 in [(.016,.040,.035,.038),(.035,.038,.047,.029),(.047,.029,.052,.010)]:
   t(n,'brass',(0,0,z),(0,0,z2),r,34,r2)
  t(n,'steel',(0,0,.052),(0,0,.056),.007,12);t(n,'steel',(-.007,-.021,.009),(-.06,-.053,.009),.006,9)
  b(n,'rubber',(-.059,-.053,.009),(.022,.016,.021))
 else:raise ValueError(seat)
 return m
def gltf(path,light):
 raw=path.read_bytes();j=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+j]);buf=raw[28+j:]
 for n in g['nodes']:
  if n['name'].startswith('credit_'):n['extras']={'stageGrantOnly':True}
 for m in g['materials']:
  if m['name']=='shine':m['emissiveFactor']=[.18,.19,.09]
  if m['name']=='page':m['doubleSided']=True
 if light:
  key='KHR_lights_punctual';g['extensionsUsed']=[key];g['extensions']={key:{'lights':[dict(type='point',color=[1.,.838,.66],intensity=7.8,range=4.2),dict(type='point',color=[.66,.82,1.],intensity=4.1,range=4.4)]}}
  for i,coords in enumerate([(-.48,1.929,.55),(1.39,1.87,.69)]):
   g['scenes'][0]['nodes'].append(len(g['nodes']));g['nodes'].append(dict(name='archive_practical_'+str(i),translation=list(coords),extensions={key:{'light':i}}))
 h=align(js(g),b' ');path.write_bytes(struct.pack('<III',0x46546c67,2,28+len(h)+len(buf))+struct.pack('<II',len(h),0x4e4f534a)+h+struct.pack('<II',len(buf),0x004e4942)+buf)
def create(root=ROOT):
 root=Path(root);d=root/(V+'e10_credit_archive.glb');common().emit(d);gltf(d,True)
 for s in COOK:p=root/(V+'e10_credit_'+s+'.glb');private(s).emit(p);gltf(p,False)
if __name__=='__main__':
 import sys
 create(*sys.argv[1:])
