"""Interior rays through every shipped copy of the E07 wagon: real mesh indices."""
from pathlib import Path
import struct,json,unittest,sys
ROOT=Path(__file__).resolve().parents[2]
FILES=('e07_civic_auto.glb','e07_civic_auto_r2.glb','e07_monitor_transfer.glb','e07_link_ledger.glb')
def body(path):
 raw=path.read_bytes();n=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+n]);b=28+n
 node=next(p for p in g['nodes']if p['name']=='civic_wagon');mesh=g['meshes'][node['mesh']]
 def values(idx):
  a=g['accessors'][idx];view=g['bufferViews'][a['bufferView']];ct=a['componentType'];fm={5126:'f',5123:'H',5125:'I'}[ct];ln={'VEC3':3,'SCALAR':1}[a['type']];s=struct.Struct('<'+fm*ln);off=b+view.get('byteOffset',0)+a.get('byteOffset',0);step=view.get('byteStride',s.size)
  return [s.unpack_from(raw,off+k*step) for k in range(a['count'])]
 ts=[]
 for primitive in mesh['primitives']:
  material=g['materials'][primitive['material']]['name']
  if material not in ('body','bodytop','interior'):continue
  p=[(x,-z,y) for x,y,z in values(primitive['attributes']['POSITION'])];ii=[i for (i,)in values(primitive['indices'])]
  for i in range(0,len(ii),3):ts.append((material,[p[j]for j in ii[i:i+3]]))
 return ts
def ray(tri,x,y):
 out=[]
 for material,((ax,ay,az),(bx,by,bz),(cx,cy,cz))in tri:
  det=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
  if abs(det)<1e-10:continue
  a=((by-cy)*(x-cx)+(cx-bx)*(y-cy))/det;b=((cy-ay)*(x-cx)+(ax-cx)*(y-cy))/det;c=1-a-b
  if min(a,b,c)>-1e-6:out.append((a*az+b*bz+c*cz,material))
 return out
class Cabin(unittest.TestCase):
 def test_each_copy_has_open_shoulders_closed_footwell_and_bonnet(self):
  for filename in FILES:
   with self.subTest(filename=filename):
    ts=body(ROOT/'assets/visual'/filename)
    for x in (-.46,-.36,.34,.45):
     for y in (-.9,-.5,-.05,.26,.45):
      hits=ray(ts,x,y)
      self.assertFalse(any(.92<h<1.10 and m in ('body','bodytop') for h,m in hits),(filename,x,y,'shell through passenger'))
      self.assertTrue(any(.31<h<.45 and m=='interior' for h,m in hits),(filename,x,y,'no opaque footwell'))
    for y in (-1.6,1.22):
     self.assertTrue(any(.8<h<1.07 and m=='bodytop' for h,m in ray(ts,0,y)),(filename,y,'unclosed boot/bonnet'))
if __name__=='__main__':unittest.main()
