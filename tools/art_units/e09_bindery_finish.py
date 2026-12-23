"""Public stock, boarded shelving and wearing course for the E09.S02 bindery.
No names, private documents, narrative marks or new external dependencies/assets.
Dimensions are metres in Blender XYZ; all textures are original seeded materials.
"""
from io import BytesIO
from math import cos,sin,pi
import struct,json
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter
from e03_court_model import js,align,ROOT
PREFIX='p52_s02_bay_'

def jpg(rgb,quality=86):
 b=BytesIO();Image.fromarray(np.uint8(np.clip(rgb,0,255))).save(b,'JPEG',quality=quality,subsampling=0,optimize=True);return b.getvalue()

def stock(w):
 # Shelves, the supporting posts and workshop outer envelope already exist.
 # These are actual shapes on the shelf tops at z=.17, .68, 1.18 and 1.71.
 # Different families of stock use their own actual dimensions, not billboards.
 mats=[('board','84613e',.86,.015),('inkboard','475a55',.79,.02),('oxboard','754e36',.81,.01),
       ('boardedge','a78f69',.9,0),('kraft','a8835d',.94,0),('paper','d4ccad',.93,0),
       ('cotton','9eab9b',.96,0),('canvas','6a746d',.96,0),('dark','433c2e',.9,0),
       ('metal','8c8974',.51,.64),('brass','aea072',.54,.48),('label','c4b998',.93,0)]
 for name,h,r,m in mats:w.mat(PREFIX+'stock_'+name,h,r,m)
 node=PREFIX+'shelf_stock'
 def B(m,x,y,z,dx,dy,dz):w.box(node,PREFIX+'stock_'+m,(x,y,z),(dx,dy,dz))
 def T(m,a,b,r,n=10,r2=None):w.tube(node,PREFIX+'stock_'+m,a,b,r,n,r2)
 def Q(m,a,b,c,d):w.quad(node,PREFIX+'stock_'+m,a,b,c,d)
 # Open cylindrical paper cores: the camera can see interior bore walls
 # behind the thickness of the rim, not a black decal over a solid disc.
 def bore(x,y,z,ln,ro,ri,mat,n=24):
  left=x-ln/2;right=x+ln/2
  for k in range(n):
   a=2*pi*k/n;b=2*pi*(k+1)/n
   def p(xx,rr,t):return (xx,y+rr*cos(t),z+rr*sin(t))
   Q(mat,p(left,ro,b),p(right,ro,b),p(right,ro,a),p(left,ro,a))
   Q('dark',p(left,ri,a),p(right,ri,a),p(right,ri,b),p(left,ri,b))
   Q('boardedge',p(left,ri,b),p(left,ro,b),p(left,ro,a),p(left,ri,a))
   Q('boardedge',p(right,ri,a),p(right,ro,a),p(right,ro,b),p(right,ri,b))
 def box_case(x,y,z,k):
  # Folding box + slightly domed envelope flap; real edge lap and woven handle.
  dx,dy,dz=.46,.40+.023*(k%3),.19+.016*(k%2);fx=x-dx/2
  B('kraft',x,y,z+dz/2,dx,dy,dz);B('boardedge',x,y,z+dz+.005,dx+.010,dy+.009,.010)
  B('kraft',fx-.006,y,z+dz-.017,.011,dy+.009,.040)
  for yy in (y-dy*.31,y+dy*.31):
   B('cotton',x,yy,z+dz+.011,dx+.011,.019,.003)
   B('cotton',fx-.013,yy,z+.48*dz,.0025,.019,.94*dz)
  B('label',fx-.013,y+.04,z+dz*.47,.003,.075,.035)
  B('canvas',fx-.014,y-.044,z+.092,.004,.060,.015)
 def binder(x,y,z,k):
  # Lying folio with a relief spine, two hard covers and five uneven edges.
  w0=.447;dx=.462;dy=.398;h=.070+.009*(k%3);fx=x-dx/2
  col=('inkboard','oxboard','board')[k%3]
  B(col,x,y,z+.006,dx,dy,.012)
  for i in range(5):B('paper' if i%2 else 'label',x+.001,y+.002*(i%2),z+.012+(i+.5)*(h-.022)/5,
                       w0-.001*(i%3),dy-.014-.001*(i%2),(h-.022)/5)
  B(col,x,y,z+h-.005,dx,dy,.010)
  B(col,fx+.006,y,z+h/2,.016,dy,h-.006)
  for yy in (y-.142,y+.126):
   B('brass',fx-.003,yy,z+h*.5,.004,.014,h-.010)
  B('label',fx-.004,y-.014,z+h*.56,.003,.092,.026)
  return h
 def typecase(x,y,z,k):
  # Open front pocket drawer with a genuine inset pull cavity, rolled handle.
  dx=.506;dy=.48;h=.21;fx=x-dx/2;col='inkboard' if k%2 else 'board'
  B('board',x,y,z+.016,dx,dy,.032);B(col,x+dx/2-.022,y,z+.116,.044,dy,.194)
  for sign in (-1,1):B(col,x,y+sign*(dy/2-.012),z+h/2,dx,.024,h)
  B(col,fx+.013,y,z+.068,.026,dy-.044,.125)
  for i in range(4):
   yy=y-.170+i*.103;B('dark',x-.016,yy,z+.079,.363,.092,.081)
   for j in range(2+(i+k)%3):
    B('paper' if (i+j)%3 else 'boardedge',x-.063+(j%2)*.018,yy-.026+.020*j,z+.150+.009*((i+j)%3),
      .288+.016*(i%2),.011,.088+.018*((i+j)%3))
  B('brass',fx-.006,y,z+.072,.008,.125,.043)
  for yy in (y-.046,y+.046):T('metal',(fx-.008,yy,z+.079),(fx-.032,yy,z+.079),.006,9)
  T('metal',(fx-.032,y-.047,z+.079),(fx-.032,y+.047,z+.079),.006,10)
 for idx,centre in enumerate((-4.30,-.65,3.94)):
  x=6.87
  for tier,top in enumerate((.17,.68,1.18,1.71)):
   # Left and right cells are separated by 0.2–0.35m clear air. Keep some
   # cells empty or half-height: no identical wallpaper of crates.
   for col,dy in enumerate((-.42,.39)):
    typ=[['case','book','drawer','tube'],['tube','drawer','book','case'],['book','case','tube','drawer']][idx][(tier+2*col)%4]
    y=centre+dy+(.018 if (idx+tier+col)%2 else -.013);k=idx*11+tier*2+col
    if typ=='case':box_case(x-.016,y,top,k)
    elif typ=='book':
     z=top
     for i in range(2+(k%2)):z+=binder(x-.014+.008*(i%2),y+.008*i,z,k+i)
    elif typ=='drawer':typecase(x-.011,y,top,k)
    else:
     # Wedges support two rolls; they cannot roll off a flat shelf.
     for j,r in enumerate((.076,.064,.082)):
      cy=y+(j-1)*.142;xx=x+.018*(j%2)
      B('board',xx,cy,top+.011,.336,.142,.022)
      for side in (-1,1):B('boardedge',xx,cy+side*r*.68,top+.029,.335,.021,.036)
      bore(xx,cy,top+.022+r,.41+.04*(j%2),r,.022 if j!=2 else .029,'paper' if j!=1 else 'kraft')
  # Screws and ply edges sit ON the existing boards; holes use actual metal.
  for z in (.14,.65,1.15,1.68,2.12):
   fx=x-.335
   for zz in (-.014,.011):B('boardedge',fx-.0015,centre,z+zz,.003,1.677,.004)
   for yy in (centre-.74,centre+.74):
    T('metal',(fx-.004,yy,z),(fx-.009,yy,z),.008,10)

def floor_maps(n=768):
 # A sealed 1.2m square of cementitious flooring. Pigment and aggregate
 # have linked topography, albedo and gloss, no pre-painted directional light.
 rng=np.random.default_rng(907712);f=rng.standard_normal((n,n))
 def octave(a):
  d=gaussian_filter(f,a,mode='wrap');return d/max(d.std(),1e-8)
 broad=octave(46);mid=octave(11);stone=octave(1.05);grain=octave(.43)
 yy,xx=np.mgrid[:n,:n];u=(xx+.5)/n;v=(yy+.5)/n
 # Very shallow sealed expansion channel; the 1.205m pitch matches the GLB's
 # default .83 tiles per metre. Irregular chips and edges filter to gray at distance.
 edge=np.minimum.reduce([u,1-u,v,1-v])*n
 joint=np.exp(-np.power(edge/(1.45+.30*np.clip(mid,-1,1)),2))
 rim=np.exp(-np.power((edge-2.7)/1.16,2))
 fleck=np.clip((stone-.87)*1.6,0,1);pepper=np.clip((-stone-1.11)*1.7,0,1)
 pigment=broad*2.7+mid*2.1+grain*1.6+7.5*fleck-9.5*pepper-27*joint+2.8*rim
 # Occasional faint roller/shoe burnish. Orientations are mixed so seams do
 # not turn into a repeating row of conspicuous circular stains.
 sc=Image.new('L',(n,n));dr=ImageDraw.Draw(sc)
 for i in range(38):
  x,y=rng.uniform(30,n-30,2);length=rng.uniform(4,44);theta=rng.uniform(-pi,pi)
  dr.line((x,y,x+length*cos(theta),y+length*sin(theta)),fill=int(rng.uniform(25,112)),width=int(rng.integers(1,3)))
 scuff=gaussian_filter(np.asarray(sc,dtype=float)/255,.7)
 pigment-=11*scuff
 color=np.array([157.,166.,159.])+pigment[:,:,None]*np.array([.99,1.,.96])
 height=-1.05*joint+.12*stone+.08*grain+.07*mid-.10*scuff
 sx=(np.roll(height,-1,1)-np.roll(height,1,1))*.68;sy=(np.roll(height,-1,0)-np.roll(height,1,0))*.68
 norm=np.dstack([-sx,sy,np.ones_like(sx)]);norm/=np.linalg.norm(norm,axis=2)[:,:,None]
 rough=np.clip(182.+7.5*mid+12*joint+6*pepper-43*scuff-2.5*fleck,110,223)
 mr=np.dstack([np.full_like(rough,255),rough,np.zeros_like(rough)])
 return jpg(color,86),jpg(127.5+127.5*norm,89),jpg(mr,85)

def wood(gl,buffer,root=ROOT,dressing=False):
 # Photo-derived PBR wood is already shipped and attributed in set01.glb /
 # art/sources/office-surfaces.json (Poly Haven wood_table, CC0). Embed a
 # reduced copy; no external request or dependency in either game client.
 raw=(root/'assets/visual/set01.glb').read_bytes();nn=struct.unpack_from('<I',raw,12)[0];src=json.loads(raw[20:20+nn])
 bb=bytearray(buffer);names=[im.get('name') for im in gl.get('images',[])]
 def map_(key):
  name='bindery_'+key
  if name in names:return {'index':next(i for i,tx in enumerate(gl['textures']) if tx['source']==names.index(name))}
  im=next(q for q in src['images'] if q['name']==key);v=src['bufferViews'][im['bufferView']];o=28+nn+v.get('byteOffset',0)
  bitmap=Image.open(BytesIO(raw[o:o+v['byteLength']])).convert('RGB').resize((512,512),Image.Resampling.LANCZOS)
  out=BytesIO();bitmap.save(out,'JPEG',quality=86,subsampling=0,optimize=True);blob=out.getvalue()
  vi=len(gl['bufferViews']);gl['bufferViews'].append(dict(buffer=0,byteOffset=len(bb),byteLength=len(blob)));bb.extend(align(blob))
  image=len(gl['images']);gl['images'].append(dict(name=name,mimeType='image/jpeg',bufferView=vi));names.append(name)
  idx=len(gl['textures']);gl['textures'].append(dict(source=image));return {'index':idx}
 if dressing:
  oakwall=next(m for m in gl['materials'] if m['name']=='oakwall');albedo=dict(oakwall['pbrMetallicRoughness']['baseColorTexture'])
 else:albedo=map_('oak-albedo')
 normal=map_('wood_table-normal');rough=map_('wood_table-rough')
 for m in gl['materials']:
  if m['name'] not in (('oak','oakwall') if dressing else ('oak','p52_veneer',PREFIX+'stock_board')):continue
  pbr=m['pbrMetallicRoughness']
  if m['name']!='oakwall':
   pbr.update(baseColorFactor=[.93,.96,.98,1],baseColorTexture=albedo)
  pbr['metallicRoughnessTexture']=rough;pbr['roughnessFactor']=1;m['normalTexture']={**normal,'scale':.27}
 gl['buffers'][0]['byteLength']=len(bb)
 return bytes(bb)

def station_file(p,root=ROOT):
 # Scope by exact name: the other chapters' shared furniture is untouched.
 if p.name not in ('e09_accounts_d.glb','e09_accounts_v.glb'):return
 raw=p.read_bytes();n=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+n]);b=wood(g,raw[28+n:],root,True)
 q=align(js(g),b' ');p.write_bytes(struct.pack('<III',0x46546c67,2,28+len(q)+len(b))+struct.pack('<II',len(q),0x4e4f534a)+q+struct.pack('<II',len(b),0x004e4942)+b)

def finish(g,buf,root=ROOT):
 # Retain underlying generic hall bytes. Remove ONLY orphaned triangles
 # belonging to the former interpenetrating eastern stock in this local
 # E09.S02 render, not the other room's public shell or western stores.
 bb=bytearray(buf)
 def view(blob,target=None):
  i=len(g['bufferViews']);g['bufferViews'].append(dict(buffer=0,byteOffset=len(bb),byteLength=len(blob),**({'target':target} if target else {})));bb.extend(align(blob));return i
 def tex(name,blob):
  i=len(g['images']);g['images'].append(dict(name=name,mimeType='image/jpeg',bufferView=view(blob)));j=len(g['textures']);g['textures'].append(dict(source=i));return {'index':j}
 materials=g['materials'];mesh=next(m for m in g['meshes'] if m['name']=='p52_return_perimeter')
 for p in mesh['primitives']:
  if materials[p['material']]['name'] not in ('p52_kraft','p52_wrap'):continue
  acc=g['accessors'][p['attributes']['POSITION']];idx=g['accessors'][p['indices']];vi=g['bufferViews'][idx['bufferView']];vp=g['bufferViews'][acc['bufferView']]
  typ='<u2' if idx['componentType']==5123 else '<u4'
  pos=np.frombuffer(buf,dtype='<f4',count=acc['count']*3,offset=vp['byteOffset']).reshape((-1,3))
  ii=np.frombuffer(buf,dtype=typ,count=idx['count'],offset=vi['byteOffset']).reshape(-1,3)
  keep=ii[np.min(pos[ii,0],axis=1)<6.25].copy().ravel();assert 0<len(keep)<len(ii)*3
  p['indices']=len(g['accessors']);g['accessors'].append(dict(bufferView=view(keep.tobytes(),34963),componentType=idx['componentType'],count=len(keep),type='SCALAR'))
 floor=next(m for m in materials if m['name']=='tile');a,normal,mr=floor_maps();fm=floor['pbrMetallicRoughness']
 fm.update(baseColorFactor=[1,1,1,1],roughnessFactor=1,metallicFactor=0,baseColorTexture=tex('bindery_wearing_aggregate',a),metallicRoughnessTexture=tex('bindery_wearing_gloss',mr))
 floor['normalTexture']={**tex('bindery_wearing_relief',normal),'scale':.57}
 g['buffers'][0]['byteLength']=len(bb)
 return wood(g,bb,root)
