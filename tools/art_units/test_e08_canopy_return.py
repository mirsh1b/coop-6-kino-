"""Structural check of real packaged mesh, not an A/V signoff."""
import json,struct,sys
from pathlib import Path
from e08_canopy_return import SPECS,NODE

def check(p):
 data=Path(p).read_bytes();k=int.from_bytes(data[12:16],'little');g=json.loads(data[20:20+k]);b=data[28+k:]
 def primitives(node):
  n=next(n for n in g['nodes'] if n['name']==node)
  return {g['materials'][p['material']]['name']:p for p in g['meshes'][n['mesh']]['primitives']}
 def verts(p):
  a=g['accessors'][p['attributes']['POSITION']];v=g['bufferViews'][a['bufferView']];o=v.get('byteOffset',0)+a.get('byteOffset',0)
  return [(x,-z,y) for x,y,z in struct.iter_unpack('<fff',b[o:o+12*a['count']])]
 ps=primitives('night_canopy');counts={}
 for mat,(_,first,last) in SPECS.items():
  key=verts(ps[mat]);right=key[first:last];left=key[:102 if mat=='steel' else 24]
  assert all(abs(x-1.94)<.111 and abs(y-5.52)<.111 for x,y,z in right)
  assert all(abs(x+1.84)<.111 and abs(y-4.15)<.111 for x,y,z in left)
  counts[mat]=len(right)
 rafter=verts(ps['steel'])[288:372];assert max(z for _,_,z in rafter)>2.64 and min(y for _,y,_ in rafter)<4.17
 br=next(iter(primitives(NODE).values()));pts=verts(br);assert min(x for x,_,_ in pts)>1.85
 assert any(z>2.59 and y>5.47 for _,y,z in pts) and any(z>2.47 and y<4.23 for _,y,z in pts)
 print(json.dumps({'movedRear':counts,'unchangedRafterVertices':len(rafter),'returnVertices':len(pts),'lights':len(g['extensions']['KHR_lights_punctual']['lights'])}))
if __name__=='__main__':check(sys.argv[1] if len(sys.argv)>1 else 'assets/visual/e08_night_court.glb')
