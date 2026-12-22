"""E09.S05: actual transfer aperture and print equipment behind it.

Use --root <checkout> --bind to regenerate from the existing per-seat dressing.
The old booth's side wall is opened in its exact position. No actor, grant-only
prop, private label, animation, light or source texture is copied between seats.
"""
from pathlib import Path
from math import sin,cos,tau
import argparse, json, struct, os, tempfile, shutil
from e03_court_model import Model, align, js
from e07_key_return import combine_static

BASE='assets/visual/e09_printworks.glb'
SHELL='assets/visual/e09_printworks_return.glb'
PREFIX='r10_press_'
IDS={f'E09.S05.P{i:02}'for i in range(1,11)}
def read(path):
 raw=Path(path).read_bytes();n=struct.unpack_from('<I',raw,12)[0];return json.loads(raw[20:20+n]),raw[28+n:]
def pack(g,b):
 g['buffers'][0]['byteLength']=len(b);h=align(js(g),b' ')
 return struct.pack('<III',0x46546c67,2,28+len(h)+len(b))+struct.pack('<II',len(h),0x4e4f534a)+h+struct.pack('<II',len(b),0x004e4942)+b
def stock():
 w=Model();mats=[('iron','505855',.69,.32),('enamel','687569',.69,.18),('zinc','989c8d',.49,.38),('elm','958166',.84,.01),('kraft','a49a7e',.94,0),('stock','ccc3a9',.91,0),('rubber','414541',.89,.02),('mark','8f7657',.84,.03)]
 for n,col,r,m in mats:w.mat(PREFIX+n,col,r,m)
 def B(n,m,p,d):w.box(PREFIX+n,PREFIX+m,p,d)
 def T(n,m,a,b,r,k=10):w.tube(PREFIX+n,PREFIX+m,a,b,r,k)
 # The three exchange windows share 0.13 m wall reveals and a true, unfilled
 # opening between 1.235 and 2.405 metres. The former frame strips remain.
 n='jamb';lo,hi=-3.68,-1.55;bot,top=1.235,2.405;x=5.82
 def wall(ya,yb,za,zb):B(n,'enamel',(x,(ya+yb)/2,(za+zb)/2),(.130,yb-ya,zb-za))
 wall(-4.42,-1.24,0,bot);wall(-4.42,-1.24,top,3.02)
 wall(-4.42,lo,bot,top);wall(hi,-1.24,bot,top)
 for y in (lo,hi):
  B(n,'elm',(x-.009,y,1.820),(.181,.059,1.205))
  B(n,'zinc',(x-.102,y,1.822),(.015,.074,1.205))
 for z in (bot,top):B(n,'elm',(x-.023,(lo+hi)/2,z),(.202,hi-lo+.078,.061))
 B(n,'zinc',(x-.065,(lo+hi)/2,bot-.016),(.30,hi-lo+.139,.038))
 # Slid-open sash parked on right; the large central opening remains clear.
 B(n,'iron',(5.789,-1.765,1.820),(.032,.031,1.091))
 for z in (1.293,2.353):B(n,'iron',(5.789,-1.665,z),(.037,.214,.028))
 # Adjacent machine-room observation partition: two open sightlines, with
 # reveal, lintel and a projecting timber sill in front of actual machinery.
 n='gallery';xx=6.166
 for ya,yb in [(-1.22,2.49)]:
  B(n,'enamel',(xx,(ya+yb)/2,.365),(.125,yb-ya,.730))
  B(n,'elm',(xx-.026,(ya+yb)/2,.756),(.23,yb-ya+.040,.066))
  B(n,'enamel',(xx,(ya+yb)/2,2.766),(.130,yb-ya,.342))
  B(n,'iron',(xx-.009,(ya+yb)/2,2.593),(.145,yb-ya+.015,.055))
 for y in (-1.20,.46,2.47):
  B(n,'enamel',(xx,y,1.675),(.138,.072,1.865));B(n,'iron',(xx-.084,y,1.684),(.025,.081,1.842))
 # Cast press: supporting pedestal, feed board, real rollers, inspection
 # arch, axle, flywheel and five spokes of unequal visible orientations.
 n='proof_press';cx=6.54;cy=-2.51
 for dy in (-.58,.58):
  for dx in (-.235,.235):
   B(n,'iron',(cx+dx,cy+dy,.094),(.186,.146,.114))
   B(n,'enamel',(cx+dx,cy+dy,.596),(.091,.087,.901))
  B(n,'enamel',(cx,cy+dy,.708),(.531,.101,.136))
 for dx in (-.24,.24):
  B(n,'enamel',(cx+dx,cy,1.015),(.105,1.44,.233))
  B(n,'iron',(cx+dx,cy,1.179),(.053,1.33,.050))
 for i,dy in enumerate((-.27,-.015,.227)):
  T(n,'rubber'if i==0 else 'zinc',(cx-.225,cy+dy,1.219),(cx+.225,cy+dy,1.219),.108-.016*i,20)
  T(n,'iron',(cx-.333,cy+dy,1.219),(cx+.329,cy+dy,1.219),.044)
 B(n,'elm',(cx,cy-.528,1.175),(.505,.502,.058))
 B(n,'stock',(cx+.004,cy-.505,1.209),(.338,.349,.010))
 for dx in (-.261,.261):
  B(n,'enamel',(cx+dx,cy+.265,1.418),(.067,.097,.509))
  B(n,'iron',(cx+dx,cy+.241,1.703),(.087,.187,.052))
 T(n,'zinc',(cx-.293,cy+.263,1.640),(cx+.293,cy+.263,1.640),.039,12)
 ax=cx-.418;why=cy+.212;wz=1.057;rr=.282
 T(n,'zinc',(cx-.241,why,wz),(ax-.033,why,wz),.050,12)
 for i in range(24):
  a=tau*i/24;b=tau*(i+1)/24
  T(n,'iron',(ax,why+rr*cos(a),wz+rr*sin(a)),(ax,why+rr*cos(b),wz+rr*sin(b)),.024,7)
 for i in range(5):
  a=tau*(i+.22)/5
  T(n,'enamel',(ax,why+.065*cos(a),wz+.065*sin(a)),(ax,why+rr*cos(a),wz+rr*sin(a)),.017,7)
 # Long type-case rack beyond the outer transfer windows. Drawers protrude
 # by differing amounts, but none opens into the old acting lane.
 n='cases';xx=6.70
 for yy in (-.895,.75):
  for x0 in (xx-.220,xx+.217):B(n,'iron',(x0,yy,.795),(.048,.051,1.537))
 for i in range(6):
  z=.205+i*.226;B(n,'elm',(xx,-.075,z),(.467,1.69,.046))
  for j,yy in enumerate((-.483,.332)):
   dx=(-.042 if (i+j)%4==0 else .015)
   B(n,'enamel',(xx+dx-.018,yy,z+.080),(.415,.765,.106))
   B(n,'zinc',(xx+dx-.248,yy,z+.084),(.019,.126,.024))
 for y in (-.50,.24):
  for x in (xx-.15,xx+.15):B(n,'elm',(x,y,1.525),(.045,.64,.053))
 # Uneven tied paper reams, metal type chase and a perforated flat galley.
 for j in range(3):
  B(n,'stock'if j!=1 else 'kraft',(xx+.006*j,-.49-.012*j,1.57+j*.102),(.345,.524,.096))
  B(n,'mark',(xx+.006*j,-.468-.012*j,1.620+j*.102),(.346,.019,.005))
 for y in (.16,.56):B(n,'iron',(xx,y,1.555),(.333,.025,.038))
 for xx0 in (xx-.157,xx+.157):B(n,'iron',(xx0,.36,1.555),(.022,.400,.038))
 for i in range(7):B(n,'zinc',(xx,.211+i*.049,1.548),(.280,.025,.017))
 return w
def aperture(g,b):
 # Find *only* the original full 3.18 m x 3.02 m east wall cuboid by
 # round-tripping its native xyz vertices. Do not remove any other plaster.
 mesh=next(x for x in g['meshes'] if x['name']=='press_quiet_room')
 p=next(x for x in mesh['primitives'] if g['materials'][x['material']]['name']=='roomlime')
 def get(a):
  v=g['bufferViews'][a['bufferView']];return v.get('byteOffset',0)+a.get('byteOffset',0)
 acc=g['accessors'][p['attributes']['POSITION']];assert acc['componentType']==5126 and acc['type']=='VEC3'
 pos=[struct.unpack_from('<fff',b,get(acc)+12*i) for i in range(acc['count'])]
 ids={i for i,(x,z,ny)in enumerate(pos)if 5.753<x<5.887 and (abs(ny-1.24)<.003 or abs(ny-4.42)<.003)and (abs(z)<.002 or abs(z-3.02)<.002)}
 assert len(ids)==24,'unexpected original booth geometry'
 a=g['accessors'][p['indices']];assert a['componentType']==5123
 ii=list(struct.unpack_from('<'+'H'*a['count'],b,get(a)));kept=[];removed=0
 for i in range(0,len(ii),3):
  tri=ii[i:i+3]
  if all(v in ids for v in tri):removed+=1
  else:assert all(v not in ids for v in tri);kept+=tri
 assert removed==12 and len(kept)==36
 out=bytearray(b);off=len(out);out.extend(align(struct.pack('<'+'H'*len(kept),*kept)))
 view=len(g['bufferViews']);g['bufferViews'].append(dict(buffer=0,byteOffset=off,byteLength=2*len(kept),target=34963))
 g['accessors'].append(dict(bufferView=view,componentType=5123,type='SCALAR',count=len(kept),min=[min(kept)],max=[max(kept)]));p['indices']=len(g['accessors'])-1
 return bytes(out)
def build(root,bind=False):
 root=Path(root);v=root/'assets/visual'
 with tempfile.TemporaryDirectory() as td:
  t=Path(td);extra=t/'props.glb';stock().emit(extra)
  for role in ('d','v'):
   dst=v/f'e09_exit_{role}.glb';g,b=read(dst)
   if any(n['name']==PREFIX+'jamb'for n in g['nodes']):continue
   mid=t/'cut.glb';mid.write_bytes(pack(g,aperture(g,b)))
   merged=t/'out.glb';shutil.copyfile(extra,merged);combine_static(merged,mid)
   # Reuse the already loaded textured booth lime and the existing wood
   # maps locally on the new frame without duplicating role-private images.
   g,b=read(merged);src=next(m for m in g['materials'] if m['name']=='oakwall')['pbrMetallicRoughness']
   mat=next(m for m in g['materials'] if m['name']==PREFIX+'elm')['pbrMetallicRoughness']
   if 'baseColorTexture'in src:mat['baseColorTexture']=dict(src['baseColorTexture']);mat['baseColorFactor']=[.86,.79,.70,1]
   tmp=dst.with_suffix('.pressroom.tmp');tmp.write_bytes(pack(g,b));os.replace(tmp,dst)
 if bind:
  p=root/'art/units/E09.json';d=json.loads(p.read_bytes());rows=d['shots']
  assert {k for k in rows if k.startswith('E09.S05.')}==IDS
  for k in IDS:
   assert rows[k]['model']in(BASE,SHELL);rows[k]['model']=SHELL
  tmp=p.with_suffix('.pressroom.tmp');tmp.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n');os.replace(tmp,p)
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--root',type=Path,required=True);a.add_argument('--bind',action='store_true');q=a.parse_args();build(q.root,q.bind)
