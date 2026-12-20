import json,sys,struct,unittest,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT),str(ROOT/'tools/art_support')]
from e05_ledger_relay import produce,score,SLOTS,DEST,KIND,BEATS
from e05_perform import lookup
from server.campaign import Campaign
from server.rules import initial_world
from server.media import MediaAccess
class ThreeTransfers(unittest.TestCase):
 def test_both_shared_public_scenes_but_separate_seat_meshes(self):
  c=Campaign.from_disk(ROOT);media=MediaAccess(ROOT/'assets');rr,files=produce();unit=json.loads((ROOT/'art/units/E05.json').read_text())['shots'];self.assertTrue(all(unit[k]==v for k,v in rr.items()))
  for f,v in files.items():self.assertEqual(json.loads((ROOT/f).read_bytes()),v)
  for variant in ('11','12','13','21','22','23','31','32','33'):
   w=initial_world();w['flags']['cover.pair']=variant
   for k,(seat,other,suff) in enumerate([('denis','vera','d'),('vera','denis','v')]):
    media.begin(seat,int(variant));view=c.project('E05.S02',seat,w,{},lambda p:media.issue(seat,p),lambda p:media.cache_key(seat,p))
    shots=[s for s in view['shots'] if s['atMs']==23000];self.assertEqual(len(shots),1);s=shots[0];self.assertEqual(s['id'],f'E05.S02.P{19+k}');self.assertEqual(s['durationMs'],18000)
    for token,target in ((s['visual']['clipUrl'],f'e05_ledger_p{19+k}.json'),(s['visual']['dressing']['modelUrl'],f'e05_ledger_rack_{suff}.glb')):
     t=token.split('/')[-1];self.assertEqual(media.resolve(seat,t).name,target);self.assertIsNone(media.resolve(other,t))
 def test_actual_per_seat_geometry_does_not_contain_other_clue(self):
  for role in ['d','v']:
   data=(ROOT/f'assets/visual/e05_ledger_rack_{role}.glb').read_bytes();j=json.loads(data[20:20+struct.unpack_from('<I',data,12)[0]]);nodes={n['name']:n for n in j['nodes']}
   self.assertTrue({'ledger_source','ledger_trolley',*KIND}<=nodes.keys());self.assertNotIn('ledger_basket',nodes)
   for i,item in enumerate(KIND):
    node=nodes[item];q=SLOTS[i];self.assertTrue(all(abs(v-w)<.00001 for v,w in zip(node['translation'],(q[0],q[2],-q[1]))))
    names=[j['materials'][a['material']]['name'] for a in j['meshes'][node['mesh']]['primitives']];self.assertEqual(any(n.startswith('ledger_charcoal') for n in names),role=='d')
 def test_vacates_three_supports_in_sequence_with_two_people(self):
  a,p=score()
  for i,key in enumerate(KIND):
   curve=p[key]['transform'];base=SLOTS[i];dest=DEST[i];pick,take,release,land=BEATS[i]
   self.assertEqual(curve[1][:4],[pick,0,0,0]);self.assertEqual(curve[4][1:],curve[5][1:]);self.assertEqual((curve[4][0],curve[5][0]),(take,release));self.assertGreater(release-take,.5)
   for x,y,z in zip(base,curve[9][1:4],dest):self.assertAlmostEqual(x+y,z,places=5)
   self.assertEqual(curve[9][0],land);self.assertEqual(curve[9][1:],curve[-1][1:])
   self.assertGreaterEqual(curve[2][3],.025);self.assertTrue(all(q[3]>=0 for q in curve))
   if i:self.assertGreater(pick,BEATS[i-1][3])
  # Actors really occupy separate places when they pass in the same aisle;
  # no two waist centres are ever only 15cm apart in this relay.
  for q in range(361):
   roots=[lookup(a[k]['root'],q/20,True)[:2] for k in ('denis','vera','archivist')]
   for i,j in ((0,1),(1,2),(0,2)):self.assertGreater(math.dist(roots[i],roots[j]),.40)
  rr,files=produce();x,y=files.values();self.assertEqual(x['actors'],y['actors']);self.assertEqual(x['props'],y['props']);self.assertNotEqual(x['camera'],y['camera'])
if __name__=='__main__':unittest.main()
