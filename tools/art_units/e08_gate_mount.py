"""Mount the two existing common gate notices, previously hanging to the side of
a pier with no hardware. The separate story plaque on the door is not touched.
All measurements refer to the unchanged E08 set. This adds only visual solids:
the existing route, performance, character marks and light emitters stay put.
"""
import argparse, io, random, struct
from pathlib import Path
from tempfile import TemporaryDirectory
from PIL import Image, ImageDraw
from e03_court_model import Model, align, js
from e07_key_return import combine_static
from e08_courtyard_backing import info

NODE="p52_e08_gate_mount"
PLATES=((4.41,1.47),(4.07,1.452))
# Original stencil alphabet, no host font dependency or replacement signage.
STENCIL={
 'А':"01110 10001 10001 11111 10001 10001 10001",
 'Б':"11111 10000 10000 11110 10001 10001 11110",
 'В':"11110 10001 10001 11110 10001 10001 11110",
 'Д':"01110 01010 01010 01010 01010 11111 10001",
 'Е':"11111 10000 10000 11110 10000 10000 11111",
 'З':"01110 10001 00001 00110 00001 10001 01110",
 'И':"10001 10001 10011 10101 11001 10001 10001",
 'К':"10001 10010 10100 11000 10100 10010 10001",
 'Л':"00111 01001 01001 01001 01001 01001 10001",
 'М':"10001 11011 10101 10101 10001 10001 10001",
 'Н':"10001 10001 10001 11111 10001 10001 10001",
 'О':"01110 10001 10001 10001 10001 10001 01110",
 'П':"11111 10001 10001 10001 10001 10001 10001",
 'Р':"11110 10001 10001 11110 10000 10000 10000",
 'С':"01111 10000 10000 10000 10000 10000 01111",
 'Т':"11111 00100 00100 00100 00100 00100 00100",
 'У':"10001 10001 10001 01111 00001 00010 01100",
 'Ш':"10101 10101 10101 10101 10101 10101 11111",
 'Ы':"10001 10001 10001 11101 10101 10101 11101",
 'Ь':"10000 10000 10000 11110 10001 10001 11110",
}
def atlas():
 # Two restrained diegetic enamel labels. Chipping follows the flange and
 # fastening points, leaving the central reading area intact.
 rng=random.Random(52318);im=Image.new('RGB',(256,256)); px=im.load()
 for y in range(256):
  for x in range(256):
   cc=(195,178,139) if y<128 else (184,170,137)
   yy=y%128;grain=rng.randrange(-4,5)+round(2*(1-yy/127))
   px[x,y]=tuple(v+grain for v in cc)
 d=ImageDraw.Draw(im)
 def label(msg,top,scale,ink):
  w=(6*len(msg)-1)*scale;x=(256-w)//2
  for i,ch in enumerate(msg):
   if ch==' ':continue
   for yy,line in enumerate(STENCIL[ch].split()):
    for xx,v in enumerate(line):
     if v=='1':
      a=x+i*6*scale+xx*scale;b=top+yy*scale
      d.rectangle((a,b,a+scale-1,b+scale-1),fill=ink)
 for j,(aa,bb) in enumerate((("КАЛИТКУ","ЗАКРЫВАТЬ"),("ПРОСЬБА","НЕ ШУМЕТЬ"))):
  o=j*128;ink=(59,69,62) if j==0 else (73,73,60)
  d.rounded_rectangle((5,o+5,250,o+122),9,outline=ink,width=3)
  label(aa,o+12,3,ink);label(bb,o+92,3,ink)
  for _ in range(90):
   x=rng.randint(0,255);y=rng.choice([rng.randint(0,5),rng.randint(122,127)])
   d.line((x,o+y,min(255,x+rng.randint(1,8)),o+max(0,min(127,y+rng.randint(-1,1)))),fill=(113,103,82),width=1)
 b=io.BytesIO();im.save(b,'JPEG',quality=87,optimize=True,subsampling=0);return b.getvalue()

def hardware():
 m=Model();m.mat('p52_notice_bracket','63675d',.77,.27)
 m.maps['p52_notice_oxide_print']=('image/jpeg',atlas())
 m.mat('p52_notice_enamel','ffffff',.72,.10,'p52_notice_oxide_print')
 bracket='p52_notice_bracket';ename='p52_notice_enamel'
 def box(p,d):m.box(NODE,bracket,p,d)
 def stud(a,b,r,n=6):m.tube(NODE,bracket,a,b,r,n)
 # The side anchor overlaps the 4.575 m face of the existing masonry pier.
 # One offset, continuous folded rail at gate-plate level; no new post in
 # anyone's path. Two staggered wall anchors and a short triangular brace.
 box((4.573,2.553,1.465),(.016,.099,.223))
 box((4.266,2.550,1.468),(.632,.025,.038))
 box((4.267,2.564,1.458),(.63,.024,.016))
 stud((4.574,2.553,1.383),(4.432,2.553,1.453),.011,8)
 for z in (1.378,1.554):stud((4.578,2.554,z),(4.56,2.554,z),.014)
 for j,(x,z) in enumerate(PLATES):
  # Two fitted spacers meet actual original panel rear at 2.5355 m; each
  # connects via the same steel return flange to the original pier.
  for xx in (x-.101,x+.101):
   box((xx,2.5415,z),(.019,.016,.047))
   stud((xx,2.538,z+.061),(xx,2.505,z+.061),.0062,7)
   stud((xx,2.538,z-.060),(xx,2.505,z-.060),.0062,7)
  # Both sides of the common gate can read the simple notice; a smaller
  # enamel frame and tactile screws leave original outer edges visible.
  L,R=x-.140,x+.140;D,U=z-.078,z+.078
  uv=[(.004,(j+1)*.5-.004),(.996,(j+1)*.5-.004),(.996,j*.5+.004),(.004,j*.5+.004)]
  m.quad(NODE,ename,(L,2.5098,D),(R,2.5098,D),(R,2.5098,U),(L,2.5098,U),uv)
  m.quad(NODE,ename,(R,2.5362,D),(L,2.5362,D),(L,2.5362,U),(R,2.5362,U),uv)
 return m

def fit(source,output):
 assert source.resolve()!=output.resolve()
 with TemporaryDirectory(prefix='p52-signs-') as name:
  add=Path(name)/'hardware.glb';hardware().emit(add);combine_static(add,source)
  g,buf=info(add.read_bytes());target=len(g['nodes'])-1
  g['scenes'][g['scene']]['nodes'].remove(target)
  gate=next(x for x in g['nodes'] if x.get('name')=='night_gate');gate.setdefault('children',[]).append(target)
  j=align(js(g),b' ');out=struct.pack('<III',0x46546c67,2,28+len(j)+len(buf))+struct.pack('<II',len(j),0x4e4f534a)+j+struct.pack('<II',len(buf),0x004e4942)+buf
  output.write_bytes(out)
  return verify(source.read_bytes(),out)
def verify(old,new):
 a,x=info(old);b,y=info(new)
 assert x==y[:len(x)]
 for k in ('meshes','materials','accessors','bufferViews','textures','images'):
  assert a[k]==b[k][:len(a[k])],k
 for k in ('extensions','extensionsUsed','animations','cameras','skins','scene'):
  assert a.get(k)==b.get(k),k
 assert b['scenes']==a['scenes']
 for n,m in zip(a['nodes'],b['nodes']):
  if n.get('name')=='night_gate':assert m=={**n,'children':[*n.get('children',[]),len(a['nodes'])]}
  else:assert n==m
 node=b['nodes'][-1];ps=b['meshes'][node['mesh']]['primitives']
 assert node['name']==NODE and len(b['nodes'])==len(a['nodes'])+1 and len(ps)==2
 tri=sum(b['accessors'][p['indices']]['count']//3 for p in ps)
 assert len(b['images'])==len(a['images'])+1 and 200<tri<600 and 0<len(new)-len(old)<57000
 # The actual mesh additions fit in the tight original panel/pier envelope.
 box=b['accessors'][ps[0]['attributes']['POSITION']]
 assert box['min'][0]>3.90 and box['max'][0]<4.59
 return dict(triangles=tri,extraDraws=2,extraBytes=len(new)-len(old),extraAtlasRGBAWithMips=349524,
             originalBinaryBytesPreserved=len(x),attachmentNodesAdded=1,lowerEdgeMetres=box['min'][1])
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
 print(fit(a.source,a.output))
