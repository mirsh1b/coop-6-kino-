import sys,json,unittest,struct
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT),str(ROOT/'tools/art_units')]
from server.campaign import Campaign
from server.rules import initial_world
from transit_reels import generate
def glb(path):
 b=path.read_bytes();assert b[:4]==b'glTF';return json.loads(b[20:20+struct.unpack_from('<I',b,12)[0]])
class DirectedTransport(unittest.TestCase):
 def setUp(self):self.units,self.clips=generate(ROOT,False)
 def test_immutable_camera_score_and_role_selection(self):
  c=Campaign.from_disk(ROOT)
  for ep,dur in [('E06',6),('E07',8)]:
   unit=self.units['art/units/'+ep+'.json'];mounted=json.loads((ROOT/'art/units'/f'{ep}.json').read_text());self.assertEqual(unit['schema'],mounted['schema']);self.assertTrue(all(mounted['shots'].get(k)==v for k,v in unit['shots'].items()));score=[]
   for i,role in [(9,'denis'),(10,'vera')]:
    sid=f'{ep}.S05.P{i:02}';row=unit['shots'][sid];clip=self.clips[row['clip']];self.assertEqual(clip,json.loads((ROOT/row['clip']).read_text()));self.assertEqual(clip['duration'],dur);self.assertEqual(clip['camera'][0][0],0);self.assertEqual(clip['camera'][-1][0],dur);self.assertEqual(set(clip['actors']),{a['role'] for a in row['cast']});self.assertNotIn('denis',clip['actors']);self.assertNotIn('vera',clip['actors'])
    projection=c.project(ep+'.S05',role,initial_world(),{},lambda p:'checked:'+p);seen={s['id']:s for s in projection['shots']};self.assertIn(sid,seen);self.assertNotIn(f"{ep}.S05.P{19-i:02}",seen);self.assertEqual(seen[sid]['visual']['clipUrl'],'checked:'+row['clip']);self.assertEqual(seen[sid]['visual']['modelUrl'],'checked:'+row['model']);score.append(clip)
   self.assertEqual(score[0]['actors'],score[1]['actors']);self.assertEqual(score[0]['props'],score[1]['props']);self.assertNotEqual(score[0]['camera'],score[1]['camera'])
 def test_embedded_real_vehicle_and_named_contact_nodes(self):
  for ep,model,root,child,mins in [('E06','e06_launch','municipal_launch','folded_blanket',8),('E07','e07_airview','far_airliner','rolling_lamp',38)]:
   g=glb(ROOT/'assets/visual'/f'{model}.glb');names={n.get('name'):i for i,n in enumerate(g['nodes'])};self.assertIn(root,names);self.assertIn(child,names);self.assertGreaterEqual(len(g['images']),9);self.assertTrue(all('bufferView' in i and 'uri' not in i for i in g['images']));self.assertTrue(all('uri' not in b for b in g['buffers']));self.assertFalse(set(g.get('extensionsRequired',[]))&{'KHR_texture_basisu','EXT_meshopt_compression'})
   def walk(i):
    n=g['nodes'][i];return int('mesh' in n)+sum(walk(j) for j in n.get('children',[]))
   self.assertGreaterEqual(walk(names[root+'_source']),mins)
   clip=next(v for k,v in self.clips.items() if k.startswith('assets/visual/clips/'+ep.lower()));permitted=set(names)
   if ep=='E07':
    # The only movable channel not authoritatively in the pinned vehicle file
    # must exist in the exact separately granted ambient dressing on BOTH seats.
    for n in ('09','10'):
     unit=self.units['art/units/E07.json']['shots'][f'E07.S05.P{n}']
     self.assertEqual(unit['dressing'],{'model':'assets/visual/e07_airfield_atmosphere.glb'})
     sky=glb(ROOT/unit['dressing']['model']);self.assertIn('air_wind_fabric',{i.get('name') for i in sky['nodes']})
    self.assertEqual(set(clip['props'])-set(names),{'air_wind_fabric'});permitted.add('air_wind_fabric')
   self.assertTrue(set(clip['props'])<=permitted);self.assertTrue(all(name not in ('denis','vera') for name in clip['actors']))
 def test_handoff_before_one_metre_departure(self):
  c=next(v for k,v in self.clips.items() if 'e06_' in k);movement=c['props']['municipal_launch']['transform'];chain=c['props']['folded_blanket']['holdChain'];self.assertEqual([s['actor'] for s in chain],['adulta','adultb'])
  self.assertLess(chain[-1]['weight'][-2][0],movement[1][0]);self.assertEqual(chain[-1]['weight'][-2][1],1);self.assertAlmostEqual(movement[-1][1],.96);self.assertAlmostEqual(movement[-1][2],.095);passenger=c['actors']['adultb']
  for k,key in enumerate(movement):
   self.assertAlmostEqual(passenger['root'][k][1]-.65,key[1]);self.assertAlmostEqual(passenger['root'][k][2]-1.83,key[2]);
   for side in ('l','r'):
    self.assertAlmostEqual(passenger['feet'][side][k][1]-passenger['feet'][side][0][1],key[1]);self.assertAlmostEqual(passenger['feet'][side][k][3]-.327,key[3])
 def test_aircraft_crosses_window_openings_instead_of_sliding_the_camera(self):
  c=next(v for k,v in self.clips.items() if 'e07_' in k);flight=c['props']['far_airliner'];self.assertEqual([k[0] for k in flight['visible'] if k[1]==1],[.6,7.395]);travel=flight['transform'];self.assertGreater(travel[-1][1]-travel[0][1],64);self.assertTrue(all(a[1]<=b[1] for a,b in zip(travel,travel[1:])))
  for name,k in self.clips.items():
   if 'e07_' not in name:continue
   self.assertTrue(all(row[2]<3.50 for row in k['camera']));self.assertLess(max(v[1] for v in k['camera'])-min(v[1] for v in k['camera']),.3)
   cam=k['camera'][2];x,y,z=cam[1:4];samples=[x+(-34.5+row[1]-x)*(4.22-y)/(45.5+row[2]-y) for row in travel];self.assertTrue(all(any(abs(a-mid)<.65 for a in samples) for mid in (-2.80,0,2.80)))
if __name__=='__main__':unittest.main()
