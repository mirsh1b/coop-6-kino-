"""Both actual Campaign projections issue the new act without changing a route, cue or clock."""
import json,sys,math,struct,itertools,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT),str(ROOT/'tools/art_units')]
from server.campaign import Campaign
from server.rules import initial_world
from e04_shelter_passage import IDS,driveway,generate,PP
from e04_balance import vector
from e04_reels import at
class StreetPassage(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.c=Campaign.from_disk(ROOT);cls.g=json.loads((ROOT/'art/units/E04.json').read_text())['shots'];cls.a,cls.pr,cls.folder=driveway()
 def test_full_same_52_seconds_for_both_previous_decisions_and_roles(self):
  for earlier in ('denis','asya'):
   w=initial_world();w['flags']['elder.with']=earlier
   for idx,role in enumerate(('denis','vera')):
    p=self.c.project('E04.S04',role,w,{},lambda x:x);s=p['shots'];self.assertEqual([x['atMs'] for x in s],[0,19000,37000]);self.assertEqual([x['durationMs'] for x in s],[19000,18000,15000]);self.assertEqual(sum(x['durationMs'] for x in s),52000)
    self.assertTrue(all('clipUrl' in x['visual'] for x in s));mid=s[1];self.assertEqual(mid['id'],IDS[idx]);self.assertEqual(mid['visual']['role'],role);self.assertEqual(set(x['role'] for x in mid['visual']['cast']),set(self.a))
    self.assertEqual('dressing' in mid['visual'],idx==1);self.assertTrue((ROOT/mid['visual']['clipUrl'].lstrip('/')).is_file())
 def test_correct_street_cast_and_physical_witness_are_isolated(self):
  a,b=[self.g[k] for k in IDS];self.assertEqual(a['model'],b['model']);self.assertEqual(a['cast'],b['cast']);self.assertNotEqual(a['clip'],b['clip']);self.assertNotIn('dressing',a)
  x,y=[json.loads((ROOT/q['clip']).read_text()) for q in (a,b)];self.assertEqual(x['actors'],y['actors']);self.assertNotEqual(x['camera'],y['camera'])
  self.assertNotIn('shelter_copy_insert',x['props']);yp=dict(y['props']);leaf=yp.pop('shelter_copy_insert');self.assertEqual(x['props'],yp);self.assertTrue((ROOT/b['dressing']['model']).is_file())
  self.assertEqual(0,len([k for k in x['props'] if k in ('e04_older_phone','e04_ticket','e04_receiver')]))
  self.assertEqual(leaf['transform'][-1][1:4],list(self.folder[-1][1:4]))
 def test_scene_starts_with_both_authored_older_and_vera_holding_positions(self):
  for n,s in ((1,'r1'),(4,'r2')):
   before=json.loads((ROOT/f'assets/visual/clips/e04_e04_s04_p0{n}_{s}.json').read_text())
   for r in ('older','vera'):self.assertEqual(before['actors'][r]['root'][-1][1:],self.a[r]['root'][0][1:])
   self.assertEqual(before['actors']['older']['hands']['r']['keys'][-1][1:4],self.a['older']['hands']['r']['keys'][0][1:4])
 def test_do_not_crowd_the_threshold_or_follow_the_passenger(self):
  roles=list(self.a)
  for n,m in itertools.combinations(roles,2):
   for j in range(361):
    t=j/20;x,y,_=vector(self.a[n]['root'],t);u,v,_=vector(self.a[m]['root'],t)
    self.assertGreater(math.hypot(u-x,v-y),.44,(n,m,t))
  for r in ('denis','vera'):self.assertGreater(self.a[r]['root'][-1][2],1.46)
 def test_van_step_door_and_canopy(self):
  v=self.pr['e04_van']['transform'];sl=self.pr['e04_van_door']['transform']
  for t in (0,.5,1.1,2.1,3.3,3.5,9):self.assertAlmostEqual(at(sl,t)[0],at(v,t)[0],places=5)
  for t in (13.78,14.4,15,16.65):self.assertAlmostEqual(at(sl,t)[0]-.79,0,places=5);self.assertEqual(at(v,t)[:3],[0,0,0])
  self.assertEqual(at(sl,18)[:3],[0,0,0]);f=self.a['older']['feet'];self.assertAlmostEqual(at(f['r'],15.49)[2],.417,places=3);self.assertAlmostEqual(at(f['r'],16.35)[2],.657,places=3);self.assertEqual(at(self.pr['e04_umbrella']['morph']['fold'],14.8),[1])
 def test_local_meshes_and_embedded_printed_leaf(self):
  r=self.g[IDS[1]]
  for n in (r['dressing'],*r['cast'],r):self.assertTrue((ROOT/n['model']).is_file(),n['model'])
  b=(ROOT/r['dressing']['model']).read_bytes();g=json.loads(b[20:20+struct.unpack_from('<I',b,12)[0]]);self.assertTrue(all('uri' not in im for im in g['images']));self.assertEqual([n['name'] for n in g['nodes']],['shelter_copy_insert'])
 def test_geometry_source_matches_checkedin_output_without_changing_canonical_tree(self):
  from tempfile import TemporaryDirectory
  with TemporaryDirectory() as tmp:
   root=Path(tmp);(root/'assets/visual/clips').mkdir(parents=True)
   gr,clips=generate(root)
   for k,v in gr.items():self.assertEqual(v,self.g[k])
   for fp in [*clips,gr[IDS[1]]['dressing']['model']]:self.assertEqual((root/fp).read_bytes(),(ROOT/fp).read_bytes())
if __name__=='__main__':unittest.main()
