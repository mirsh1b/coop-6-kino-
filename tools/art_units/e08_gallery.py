"""Public unoccupied service galleries. Coordinates in metres; static scenery only.
All textures come from the already packaged CC0 office/road materials credited
in art/sources/office-surfaces.json and e02-street-asphalt.json. No runtime I/O.
"""
import hashlib,json,struct
from pathlib import Path
from e03_court_model import ROOT,align,js

def materials(m):
 for k,h,r,me in [('gallery_terracotta','a09178',.85,0),('gallery_grout','685f50',.89,0),('gallery_oak','85725c',.67,.02),('gallery_gasket','343a34',.84,.01),('gallery_zinc','919892',.51,.43),('gallery_frame','586760',.49,.21),('gallery_enamel','788c87',.55,.14),('gallery_laminate','bcb6a6',.81,0),('gallery_reveal','9c9b8c',.84,0),('gallery_floor','8f8c79',.75,0),('gallery_sill','ada38e',.76,0),('gallery_light','e2d7b4',.43,.04),('clear_glass','c2cecc',.23,.04)]:
  m.mat(k,h,r,me)
 # Purpose-specific aging stays local to the courtyard. These colors remain
 # paint/stone/oxide rather than bright emissive detail in the blackout.
 for name,color,rough,metal in [
  ('gallery_terracotta_fired','94816d',.87,0),('gallery_terracotta_chalk','aea38a',.91,0),
  ('court_aged_zinc','798480',.66,.35),('court_iron_boot','505956',.85,.22),
  ('gallery_lower_paint','84938a',.79,0),('gallery_stairnose','858679',.81,.1),
  ('gallery_inner_dark','5d665f',.90,0),('gallery_earthenware','725e4b',.92,0)]:
  m.mat(name,color,rough,metal)

def section(m,direction,a,b,at,height,opening,mat,thick):
 """True rectangular opening cut out of its wall, closed at interior distance >2m."""
 X,Y,left,right=direction
 # Along horizontal U, outward to interior V, never extends into the playing area.
 def loc(u,v,z):return X*u+left*(at+v),Y*u+right*(at+v),z
 def box(tag,ma,u,v,z,w,d,h):
  m.box(tag,ma,loc(u,v,z),(abs(X)*w+abs(left)*d,abs(Y)*w+abs(right)*d,h))
 def panel(tag,ma,u,v,z,w,d,h):box(tag,ma,u,v,z,w,d,h)
 lo,hi,bottom,top=opening
 # Walls can continue beyond room edges, leaving originally open doors and cast.
 for l,h,z0,z1 in ((a,lo,0,height),(hi,b,0,height),(lo,hi,0,bottom),(lo,hi,top,height)):
  box('court_aperture_shell',mat,(l+h)/2,thick/2,(z0+z1)/2,h-l,thick,z1-z0)
 center=(lo+hi)/2;w=hi-lo;h=top-bottom;z=(bottom+top)/2
 # Existing reveal depth is extended behind the wall, no floating panes or card facades.
 for u in (lo+.046,hi-.046):box('court_aperture_reveal','gallery_reveal',u,.267,z,.092,.535,h)
 box('court_aperture_reveal','gallery_reveal',center,.285,top-.041,w,.57,.082)
 box('court_aperture_reveal','gallery_sill',center,.177,bottom+.028,w+.088,.46,.056)
 box('court_aperture_reveal','gallery_zinc',center,-.025,bottom+.029,w+.074,.013,.047)
 xl,xr=lo+.092,hi-.092;bottom+=.062;top-=.075
 mid=(bottom+top)/2;v=.315
 for u in (xl+.031,xr-.031):box('court_casements','gallery_frame',u,v,mid,.062,.105,top-bottom)
 for z0 in [bottom+.028,top-.028]:box('court_casements','gallery_frame',(xl+xr)/2,v,z0,xr-xl,.112,.056)
 bays=max(2,round((xr-xl)/.78));pitch=(xr-xl)/bays
 for i in range(bays):
  x=xl+(i+.5)*pitch
  if i:box('court_casements','gallery_frame',x-pitch/2,v-.017,mid,.044,.086,top-bottom-.074)
  # Individual enclosed panes. BLEND + no depth-write, supported by stock finishMaterial.
  ps=[loc(x-pitch*.5+.030,v+.018,bottom+.052),loc(x+pitch*.5-.030,v+.018,bottom+.052),loc(x+pitch*.5-.030,v+.018,top-.049),loc(x-pitch*.5+.030,v+.018,top-.049)]
  m.quad('court_glazing','clear_glass',*ps)
  if i==bays-1:
   uu=x+pitch*.32
   box('court_casements','gallery_zinc',uu,v-.069,mid-.094,.025,.069,.085)
   box('court_casements','gallery_frame',uu-.033,v-.096,mid-.066,.085,.023,.022)
 # A three-dimensional, dry rear wall with a recessed internal doorway and a jog.
 # A wall on the line of sight immediately after the near glass is intentionally absent.
 span=w+.35;back=2.84 if left or right<0 else 3.03
 # Small floor/ceiling returns rather than a point light that affects other cuts.
 for zi,th,material in [(.195,.146,'gallery_floor'),(2.94,.104,'gallery_laminate')]:
  box('court_gallery_room',material,center,(back+.20)/2,zi,span,back+.20,th)
 for k in (-1,1):
  box('court_gallery_room','gallery_laminate',center+k*(span*.5-.056),back*.57,1.52,.112,back*.92,2.77)
 doorC=center+.17*span;dw=min(.91,span*.33)
 for l,r,z0,z1 in [(center-span/2,doorC-dw/2,.265,2.90),(doorC+dw/2,center+span/2,.265,2.90),(doorC-dw/2,doorC+dw/2,2.13,2.90)]:
  box('court_gallery_room','gallery_laminate',(l+r)/2,back,(z0+z1)/2,r-l,.13,z1-z0)
 for u in [doorC-dw/2,doorC+dw/2]:box('court_gallery_room','gallery_frame',u,back+.048,1.19,.042,.28,1.87)
 # The actual inward-swung panel is built below, not a closed opaque box.
 # An actual exterior soffit, drip return and service rail plus wall protectors;
 # stripes stop at each rear doorway rather than passing invisibly through it.
 for l,r in [(center-span/2,doorC-dw/2-.022),(doorC+dw/2+.022,center+span/2)]:
  for zz,hh in [(.84,.087),(.32,.058)]:
   if r>l:box('court_gallery_room','gallery_oak',(l+r)/2,back-.09,zz,r-l,.063,hh)
 # Real light well and hung housing, gentle emissive diffuser only; no global light change.
 box('court_gallery_room','gallery_frame',center-.21,1.52,2.82,.74,.19,.075)
 box('court_gallery_room','gallery_light',center-.21,1.52,2.772,.67,.15,.025)
 # Masons' bonded plinth, irregular realistic short courses 21.5cm, no pasted facade.
 plinth=min(.646,bottom-.2);step=.465
 for row in range(3):
  z0=.035+row*.195
  x=a+(.245 if row%2 else 0)
  es=[a]+([x] if x>a+.03 else [])
  while x+step<b-.045:x+=step;es.append(x)
  es.append(b)
  for l,r in zip(es,es[1:]):
   if r-l>.04:box('court_plinth',('gallery_terracotta_fired','gallery_terracotta','gallery_terracotta_chalk','gallery_terracotta')[int(abs((l*321.1+r*17.3+row*13.7)))%4],(l+r)/2,-.024,z0+.087,r-l-.010,.054,.174)
 box('court_plinth','gallery_sill',(a+b)/2,-.038,.647,b-a+.005,.095,.082)

 # A folded drip cap and a real attached rainwater pipe, outside any actor
 # blocking. Elbow, soldered sections and wall clamps give the opening scale.
 def tube(tag,ma,a,b,r,n=10):
  m.tube(tag,ma,loc(*a),loc(*b),r,n)
 def body(ma,u,v,z,w,d,h):box('court_rain_return',ma,u,v,z,w,d,h)
 # Do not let a fabricated top protrude through the original pitched canopy.
 roof=min(height-.16,top+.26)
 body('court_aged_zinc',center,-.097,roof,w+.25,.244,.041)
 body('gallery_gasket',center,-.197,roof-.032,w+.232,.028,.041)
 piper=hi+.120 if hi+.19<b else lo-.11
 for z0,z1 in [(.21,.76),(.785,1.56),(1.585,roof-.169)]:
  tube('court_rain_return','court_iron_boot' if z1<1 else 'court_aged_zinc',(piper,-.122,z0),(piper,-.122,z1),.051,12)
 for zz in [.218,.768,1.571,roof-.187]:
  tube('court_rain_return','court_aged_zinc',(piper,-.122,zz-.025),(piper,-.122,zz+.027),.058,12)
 for zz in [.44,1.43,roof-.31]:
  body('court_iron_boot',piper,-.041,zz,.128,.077,.038)
  tube('court_rain_return','gallery_zinc',(piper,-.122,zz-.016),(piper,-.122,zz+.014),.056,12)
 tube('court_rain_return','court_aged_zinc',(piper,-.122,roof-.19),(piper,-.173,roof-.081),.051,12)
 tube('court_rain_return','court_aged_zinc',(piper,-.173,roof-.081),(piper,-.173,roof+.012),.051,12)
 tube('court_rain_return','court_iron_boot',(piper,-.122,.245),(piper-.097,-.161,.114),.051,12)
 tube('court_rain_return','court_iron_boot',(piper-.097,-.161,.114),(piper-.194,-.177,.095),.051,12)
 # Walls turn at the rear; belt stops at the inner door. Dark, empty reveal in
 # the partly open inner door reads as distance, not as painted rectangles.
 for l,r in [(center-span/2,doorC-dw/2-.022),(doorC+dw/2+.022,center+span/2)]:
  if r>l:
   box('court_gallery_detail','gallery_lower_paint',(l+r)/2,back-.08,.77,r-l,.027,1.01)
   box('court_gallery_detail','gallery_stairnose',(l+r)/2,back-.108,1.287,r-l,.042,.034)
 # Rigid panel pivots behind the real jamb, revealing the other side of the
 # room. It's part of the unoccupied architecture; none of the six outer
 # doors/windows moves or provides an action. No playable interior.
 hinge=doorC-dw/2; farU=hinge+.71*dw;farV=back+.28+.68*dw
 start=loc(hinge,back+.20,.27);end=loc(farU,farV,.27)
 backstart=loc(hinge-.025,back+.235,.27);backend=loc(farU-.025,farV+.035,.27)
 faces=[(start,end,tuple(v+(1.84 if i==2 else 0)for i,v in enumerate(end)),tuple(v+(1.84 if i==2 else 0)for i,v in enumerate(start)))]
 for pts in faces:m.quad('court_gallery_detail','gallery_enamel',*pts);m.quad('court_gallery_detail','gallery_enamel',*reversed(pts))
 box('court_gallery_detail','gallery_inner_dark',doorC,back+1.36,1.34,dw+.30,.088,2.38)
 box('court_gallery_detail','gallery_stairnose',doorC,back+.705,.31,dw+.17,.813,.114)
 # A two-bay radiator anchored to one side, with iron feet and ribs. To the
 # other side: a real shelf with unmarked shallow clay vessels; no text/people.
 rr=center-.27*span
 box('court_gallery_detail','gallery_gasket',rr,back-.228,.79,.63,.055,.65)
 for i in range(10):
  u=rr-.28+i*.063
  box('court_gallery_detail','gallery_sill',u,back-.286,.802,.041,.092,.671)
  box('court_gallery_detail','gallery_reveal',u,back-.342,.805,.023,.023,.59)
 for z0 in [.532,1.008]:tube('court_gallery_detail','court_aged_zinc',(rr-.46,back-.284,z0),(rr-.314,back-.284,z0),.014,8)
 # Mid-depth horizontal rail and drop at its returned end provide measurable
 # parallax without blocking the primary actor/prop foreground.
 railV=.95 if left else 1.21;railU=center+.10*w
 tube('court_gallery_detail','gallery_oak',(railU-.32*w,railV,1.007),(railU+.33*w,railV,1.007),.026,12)
 for u in [railU-.30*w,railU+.30*w]:
  tube('court_gallery_detail','gallery_frame',(u,railV,.275),(u,railV,.995),.016,10)
  box('court_gallery_detail','gallery_zinc',u,railV,.277,.075,.08,.019)
 # Higher architectural clue remains visible even when the actor covers the
 # bottom half: common electric conduit and two caged unlit fixtures.
 for zz in [2.208,2.239]:
  tube('court_gallery_detail','court_aged_zinc',(center-span*.46,back-.115,zz),(center+span*.43,back-.115,zz),.0075,7)
 for u in [center-span*.39,center+.385*span]:
  box('court_gallery_detail','court_iron_boot',u,back-.137,1.894,.175,.064,.272)
  box('court_gallery_detail','gallery_sill',u,back-.184,1.894,.126,.055,.205)
  for zz in [1.844,1.894,1.944]:box('court_gallery_detail','court_aged_zinc',u,back-.223,zz,.121,.010,.008)
 # Discrete public sill stock in front of distant wall: two different-sized,
 # round, glazed earthenware planters with a lip and dark planted earth.
 shelfU=center-.22*w;shelfV=.78
 box('court_gallery_detail','gallery_oak',shelfU,shelfV,bottom+.19,.59,.22,.034)
 for dx,rad in [(-.138,.080),(.086,.061)]:
  u=shelfU+dx;zf=bottom+.208;h=.19 if dx<0 else .145
  m.tube('court_gallery_detail','gallery_earthenware',loc(u,shelfV,zf),loc(u,shelfV,zf+h),rad*.75,14,rad)
  m.tube('court_gallery_detail','gallery_terracotta',loc(u,shelfV,zf+h-.018),loc(u,shelfV,zf+h+.007),rad*1.065,14)
  m.tube('court_gallery_detail','gallery_inner_dark',loc(u,shelfV,zf+h+.009),loc(u,shelfV,zf+h+.010),rad*.86,12)
 for u in [shelfU-.22,shelfU+.22]:
  box('court_gallery_detail','gallery_zinc',u,shelfV,bottom+.087,.021,.174,.188)

def door(m,x):
 # Same closed door/shadow silhouette as before, now an actual safety-lite
 # opening onto the stair return. Door position, tread geometry and scale fixed.
 def b(tag,mat,X,Y,Z,W,D,H):m.box(tag,mat,(x+X,Y,Z),(W,D,H))
 s='night_entry_west' if x<0 else 'night_entry_east'
 for l,r,z0,z1 in [(-.77,-.59,-.105,2.265),(.59,.77,-.105,2.265),(-.59,.59,-.105,1.376),(-.59,.59,2.008,2.265)]:
  b(s,'steel',(l+r)/2,6.47,(z1+z0)/2,r-l,.085,z1-z0)
 for u in [-.583,.583]:b('court_entry_door_lite','gallery_gasket',u,6.420,1.692,.034,.049,.646)
 for z in [1.393,1.991]:b('court_entry_door_lite','gallery_gasket',0,6.420,z,1.184,.049,.035)
 b('court_entry_door_lite','gallery_frame',-.094,6.398,1.691,.043,.074,.607)
 m.quad('court_glazing','clear_glass',(x-.566,6.441,1.411),(x+.566,6.441,1.411),(x+.566,6.441,1.974),(x-.566,6.441,1.974))
 b('court_entry_corridor','gallery_laminate',0,8.886,1.44,2.14,.097,2.89)
 for sx in [-1,1]:b('court_entry_corridor','gallery_laminate',sx*1.03,7.63,1.44,.084,2.49,2.89)
 for j in range(5):b('court_entry_corridor','gallery_floor',0,7.21+j*.279,.188+j*.073,1.95,.28,.145+j*.145)
 b('court_entry_corridor','gallery_frame',-.306,8.818,1.52,.64,.047,1.44)
 b('court_entry_corridor','gallery_enamel',-.306,8.784,1.52,.58,.035,1.39)
 for sx in [-1,1]:
  m.tube('court_entry_corridor','gallery_oak',(x+sx*.92,6.89,1.15),(x+sx*.92,8.51,1.82),.031,10)
 b('court_entry_corridor','gallery_light',.57,8.75,2.22,.22,.07,.155)

def pack(path):
 # Reuse actual embedded source pixels from previously verified distributed
 # public surfaces. Only a fixed image allowlist is read; no remote fetching.
 d=path.read_bytes();n=struct.unpack_from('<I',d,12)[0];g=json.loads(d[20:20+n]);out=bytearray(d[28+n:])
 source=json.loads((ROOT/'art/sources/e08-courtyard-gallery.json').read_bytes());raw=(ROOT/source['sourceModel']).read_bytes();k=struct.unpack_from('<I',raw,12)[0];s=json.loads(raw[20:20+k]);idx={}
 for name in ['asphalt_02_damp_albedo','asphalt_02_aggregate_normal','asphalt_02_damp_roughness','yard_painted_plaster_wall-normal','yard_plaster-albedo','yard_painted_plaster_wall-rough']:
  im=next(x for x in s['images'] if x['name']==name);v=s['bufferViews'][im['bufferView']];o=28+k+v.get('byteOffset',0);data=raw[o:o+v['byteLength']]
  if hashlib.sha256(data).hexdigest()!=source['packedJPEG_SHA256'][name]:raise ValueError('unverified packed map '+name)
  lo=len(out);out.extend(align(data));g['bufferViews'].append(dict(buffer=0,byteOffset=lo,byteLength=len(data)));g['images'].append(dict(name=name,mimeType=im['mimeType'],bufferView=len(g['bufferViews'])-1));g['textures'].append(dict(source=len(g['images'])-1));idx[name]=len(g['textures'])-1
 for m in g['materials']:
  name=m['name'];p=m['pbrMetallicRoughness']
  if name=='clear_glass':m.update(alphaMode='BLEND',doubleSided=True);p['baseColorFactor'][3]=.13
  if name=='gallery_light':m['emissiveFactor']=[.43,.39,.27]
  if name=='gallery_laminate':m['emissiveFactor']=[.033,.036,.031]
  if name=='gallery_enamel':m['emissiveFactor']=[.012,.025,.024]
  if name=='asphalt':
   p.update(baseColorTexture={'index':idx['asphalt_02_damp_albedo']},baseColorFactor=[.57,.62,.65,1],metallicRoughnessTexture={'index':idx['asphalt_02_damp_roughness']},roughnessFactor=.91,metallicFactor=0)
   m['normalTexture']={'index':idx['asphalt_02_aggregate_normal'],'scale':.68}
   for mesh in g['meshes']:
    for prim in mesh['primitives']:
     if g['materials'][prim['material']]['name']!='asphalt':continue
     a=g['accessors'][prim['attributes']['TEXCOORD_0']];v=g['bufferViews'][a['bufferView']];offset=v.get('byteOffset',0)+a.get('byteOffset',0)
     for i in range(2*a['count']):
      o=offset+4*i;struct.pack_into('<f',out,o,struct.unpack_from('<f',out,o)[0]/(.83*3))
  if name in ['stucco','gallery_terracotta_fired','gallery_terracotta_chalk','gallery_lower_paint','gallery_terracotta','gallery_reveal','gallery_laminate','gallery_sill','gallery_floor']:
   p['baseColorTexture']={'index':idx['yard_plaster-albedo']};p['metallicRoughnessTexture']={'index':idx['yard_painted_plaster_wall-rough']};p['roughnessFactor']=.91;p['metallicFactor']=0
   if name=='stucco':p['baseColorFactor']=[.54,.56,.47,1]
   m['normalTexture']={'index':idx['yard_painted_plaster_wall-normal'],'scale':.21 if name=='gallery_sill' else .45}
 g['buffers'][0]['byteLength']=len(out);j=align(js(g),b' ');path.write_bytes(struct.pack('<III',0x46546c67,2,28+len(j)+len(out))+struct.pack('<II',len(j),0x4e4f534a)+j+struct.pack('<II',len(out),0x004e4942)+out)
