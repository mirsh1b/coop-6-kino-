import json,sys,struct,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT),str(ROOT/'tools/art_support')]
from e05_intake import produce,CUP
from server.campaign import Campaign
from server.rules import initial_world
from server.media import MediaAccess

class PublicIntake(unittest.TestCase):
 def test_pair_is_authored_and_set_is_real(self):
  rows,clips=produce();unit=json.loads((ROOT/'art/units/E05.json').read_bytes())['shots']
  self.assertTrue(all(unit[k]==v for k,v in rows.items()))
  self.assertTrue(all((ROOT/f).is_file() and json.loads((ROOT/f).read_bytes())==c for f,c in clips.items()))
  one,two=list(clips.values())[:2];self.assertEqual(one['actors'],two['actors']);self.assertEqual(one['props'],two['props']);self.assertNotEqual(one['camera'],two['camera'])
  self.assertEqual(len(one['actors']),3);self.assertEqual(one['duration'],16);self.assertEqual(two['duration'],16)
  self.assertEqual(set(one['actors']),{'denis','vera','archivist'})
  cup=one['props']['intake_cup']['transform'];self.assertEqual(next(k[0] for k in cup if k[1:4]==[0,0,0]),14.35)
  self.assertGreater(next(k[3] for k in cup if k[0]==14.22),0);self.assertTrue(all(k[1:4]==[0,0,0] for k in cup if k[0]>=14.35))
  b=(ROOT/'assets/visual/e05_intake.glb').read_bytes();self.assertEqual(b[:4],b'glTF');j=json.loads(b[20:20+struct.unpack_from('<I',b,12)[0]]);nodes={n['name']:n for n in j['nodes']}
  self.assertTrue({'intake_station','intake_gloves','intake_book','intake_pen','intake_cup'}<=nodes.keys());n=nodes['intake_cup']
  self.assertTrue(n['extras']['stageGrantOnly']);self.assertTrue(all(abs(a-z)<1e-5 for a,z in zip(n['translation'],(CUP[0],CUP[2],-CUP[1]))))
  self.assertTrue(all('uri' not in q for q in j['buffers']));self.assertGreaterEqual(sum(len(m['primitives']) for m in j['meshes']),12)
 def test_middle_continues_the_same_physical_action(self):
  _,clips=produce();ps=list(clips.values());old,new,alt=ps[0],ps[2],ps[3]
  self.assertEqual(new['duration'],18);self.assertEqual(new['actors'],alt['actors']);self.assertEqual(new['props'],alt['props']);self.assertNotEqual(new['camera'],alt['camera'])
  for role in ('denis','vera','archivist'):
   for channel in ('root','neck','spine'):self.assertEqual(old['actors'][role][channel][-1][1:],new['actors'][role][channel][0][1:])
   for foot in ('l','r'):self.assertEqual(old['actors'][role]['feet'][foot][-1][1:],new['actors'][role]['feet'][foot][0][1:])
  for k,o in old['props'].items():
   if 'transform' in o:self.assertEqual(o['transform'][-1][1:],new['props'][k]['transform'][0][1:])
  self.assertEqual(new['props']['intake_cup']['transform'][0][1:4],[0,0,0]);self.assertEqual(len(new['props']['intake_cup']['transform']),1)
  self.assertEqual(new['actors']['vera']['costume'],'everyday');self.assertNotIn('costume',new['actors']['archivist'])
 def test_ordinary_tickets_do_not_cross(self):
  c=Campaign.from_disk(ROOT);media=MediaAccess(ROOT/'assets');other={'denis':'vera','vera':'denis'};tokens={}
  for ix,seat in enumerate(('denis','vera'),1):
   media.begin(seat,29);v=c.project('E05.S01',seat,initial_world(),{},lambda p:media.issue(seat,p),lambda p:media.cache_key(seat,p))
   hit=next(s['visual'] for s in v['shots'] if s['id']==f'E05.S01.P{ix:02}')
   self.assertEqual(hit['role'],seat);self.assertNotIn(f'E05.S01.P{3-ix:02}',[s['id'] for s in v['shots']]);self.assertEqual(len(hit['cast']),3);self.assertTrue(any(x['id']==f'E05.S01.P{ix+2:02}' and 'clipUrl' in x.get('visual',{}) for x in v['shots']))
   for key in ('modelUrl','clipUrl'):
    token=hit[key].split('/')[-1];self.assertTrue(media.resolve(seat,token).is_file());self.assertIsNone(media.resolve(other[seat],token))
   token=hit['dressing']['modelUrl'].split('/')[-1];self.assertEqual(media.resolve(seat,token).name,'e05_intake.glb');tokens[seat]=token
  for s,token in tokens.items():self.assertIsNone(media.resolve(other[s],token))
if __name__=='__main__':unittest.main()
