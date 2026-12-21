"""Private High staging, not artistic acceptance. No synthetic displayed frames."""
import json,sys,unittest,struct,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT),str(ROOT/'tools/art_units')]
from server.campaign import Campaign
from server.rules import initial_world
from e04_final_shelter_route import produce,POSITIONS,CAMS
from e04_final_sightlines import screen_hits
from e04_reels import at
class ShelterCut(unittest.TestCase):
 def setUp(self):self.u,self.r=produce(ROOT)
 def test_immutable_role_grants_and_same_physical_chairs(self):
  host=Campaign.from_disk(ROOT);a=[]
  for i,s in [(3,'denis'),(4,'vera')]:
   k=f'E04.S05.P0{i}';p=host.project('E04.S05',s,initial_world(),{},lambda p:p)
   shots={q['id']:q for q in p['shots']};x=shots[k];self.assertEqual((x['atMs'],x['durationMs']),(15000,14000));self.assertNotIn(f'E04.S05.P0{7-i}',shots)
   unit=self.u['shots'][k];m=self.r[unit['clip']];self.assertEqual(x['visual']['clipUrl'],unit['clip']);self.assertEqual(x['visual']['modelUrl'],'assets/visual/e04_road.glb');self.assertEqual(m,json.loads((ROOT/unit['clip']).read_text()));a.append(m)
  self.assertEqual(a[0]['actors'],a[1]['actors']);self.assertNotEqual(a[0]['camera'],a[1]['camera']);self.assertEqual(set(a[0]['props'])-set(a[1]['props']),{'e04_letter','e04_letter_sleeve'})
  for name,*_ in POSITIONS.values():self.assertEqual(a[0]['props'][name],a[1]['props'][name])
 def test_actual_morphs_cover_open_closed_and_dry_physical_footprints(self):
  path=ROOT/'assets/visual/e04_road.glb'
  with path.open('rb') as f:f.seek(12);size=struct.unpack('<I',f.read(4))[0];f.seek(20);g=json.loads(f.read(size))
  nodes={n.get('name'):n for n in g['nodes']};clip=next(iter(self.r.values()));tracks=[]
  for role,(name,start,end,side) in POSITIONS.items():
   node=nodes[name];mesh=g['meshes'][node['mesh']];self.assertIn('fold',mesh.get('extras',{}).get('targetNames',[]));self.assertTrue(all('targets'in p for p in mesh['primitives']));tr=clip['props'][name];self.assertEqual(at(tr['morph']['fold'],0),[0]);self.assertEqual(at(tr['morph']['fold'],14),[0]);self.assertGreater(max(k[1] for k in tr['morph']['fold']),.9);tracks.append(tr)
   physical=[start[i]+tr['transform'][-1][i+1] for i in range(3)];self.assertLess(math.dist(physical,end),1e-5)
   # Complete seat width stays under roof and outside the fixed slatted bench.
   self.assertGreater(end[0]-.2305,4.53);self.assertLess(end[0]+.2305,7.63);self.assertTrue(end[0]+.2305<5.02 or end[0]-.2305>7.14)
   for side,h in clip['actors'][role]['hands'].items():self.assertEqual(h['pad'],'palm_locked');self.assertLessEqual(len(h['keys']),192)
  self.assertGreater(at(tracks[0]['morph']['fold'],3.46)[0],.92);self.assertEqual(at(tracks[1]['morph']['fold'],3.46),[0])
 def test_every_static_camera_axis_in_actual_high_world(self):
  for cam in CAMS.values():self.assertFalse(screen_hits(ROOT/'assets/visual/e04_road.glb',cam,rate=.1))
if __name__=='__main__':unittest.main()
