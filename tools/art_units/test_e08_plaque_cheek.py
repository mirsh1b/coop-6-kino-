"""Actual plaque/substrate/JAMB intersection in two shipped meshes, metres."""
from pathlib import Path
import struct,json,sys
def pris(path,name):
 raw=path.read_bytes();s=int.from_bytes(raw[12:16],'little');g=json.loads(raw[20:20+s]);b=raw[28+s:];n=next(n for n in g['nodes'] if n['name']==name);assert not n.get('translation')
 out={}
 for p in g['meshes'][n['mesh']]['primitives']:
  a=g['accessors'][p['attributes']['POSITION']];v=g['bufferViews'][a['bufferView']];o=v.get('byteOffset',0)+a.get('byteOffset',0);xyz=[(x,-z,y) for x,y,z in struct.iter_unpack('<fff',b[o:o+12*a['count']])]
  out[g['materials'][p['material']]['name']]=xyz
 return out
def bounds(q):return [tuple(map(min,zip(*q))),tuple(map(max,zip(*q)))]
if __name__=='__main__':
 root=Path(sys.argv[1] if len(sys.argv)>1 else '.');vis=root/'assets/visual'
 plate=pris(vis/'e08_take_props.glb','take_old_sign');support=pris(vis/'e08_take_props.glb','take_west_plaque_cheek');jamb=pris(vis/'e08_night_court.glb','night_entry_west')
 p=bounds(plate['subframe']);fix=bounds(support['plaque_cheek_iron']);X=-2.622
 assert p[0][1]<5.192 and abs(p[1][1]-5.249)<.00001
 assert fix[0][1]<p[1][1] and fix[1][1]>5.253
 assert abs(p[0][0]+2.7515)<.0001 and abs(p[1][0]+2.4925)<.0001
 # Long rear return passes volumetrically into the rigid doorway trim, not
 # merely towards a parent/node with the same name elsewhere in the scene.
 rear=[q for q in support['plaque_fired_brick'] if q[0]>-2.37 and q[1]>5.57];assert rear
 original=[q for q in jamb['trim'] if abs(q[0]+2.39)<.066];j=bounds(original)
 assert any(all(j[0][i]-1e-5<=q[i]<=j[1][i]+1e-5 for i in range(3)) for q in rear)
 print(json.dumps({'unchangedPlateBackM':p[1][1],'meshAnchorsSpanM':[fix[0][1],fix[1][1]],'mortarFrontM':5.253,'masonryConnectedToOriginalJamb':True}))
