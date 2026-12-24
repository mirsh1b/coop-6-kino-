"""E01.S06 static world addition: exact scope and real, local geometry."""
import json,struct,sys,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from e01_market_lane import ROOT,ASSET,SHOTS,make
sys.path.insert(0,str(ROOT));from server.campaign import Campaign

class MarketLane(unittest.TestCase):
 def test_no_extra_role_lens_cue_or_scene_attachment(self):
  source=json.loads((ROOT/'art/catalog.json').read_bytes())['shots']
  used={name for name,row in source.items() if row.get('dressing',{}).get('model')==ASSET}
  self.assertEqual(used,set(SHOTS));self.assertTrue(all(source[name]['model']=='assets/visual/set03.glb' for name in used))
  c=Campaign.from_disk(ROOT);s=c.scenes['E01.S06'];self.assertEqual({q['id'] for q in s['shots']},used);self.assertEqual(s['durationMs'],34000)
 def test_rebuild_shell_depth_actor_exclusion_and_opaque_horizon(self):
  with TemporaryDirectory() as d:
   path=Path(d)/'scene.glb';make().emit(path);b=path.read_bytes()
  self.assertEqual(b,(ROOT/ASSET).read_bytes());g=json.loads(b[20:20+struct.unpack_from('<I',b,12)[0]])
  self.assertTrue(all('uri' not in x for x in g['images']+g['buffers']));self.assertFalse(g.get('animations'));self.assertFalse(g.get('cameras'))
  prims=[p for m in g['meshes'] for p in m['primitives']];self.assertLessEqual(len(prims),18)
  pos=[g['accessors'][p['attributes']['POSITION']] for p in prims];self.assertLess(max(v['max'][0] for v in pos),-15.5);self.assertGreater(max(v['max'][1] for v in pos),7.8)
  # The rear walls, wares and vertical returns cannot collapse to the same plane.
  bands={g['materials'][p['material']]['name']:g['accessors'][p['attributes']['POSITION']] for p in prims}
  self.assertLess(bands['roughwall']['min'][0],-26.9);self.assertGreater(bands['wares']['max'][0],-21);self.assertGreater(bands['wind']['max'][0],bands['roughwall']['min'][0]+5)

if __name__=='__main__':unittest.main()
