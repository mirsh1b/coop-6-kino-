import json,sys,struct,math,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT),str(ROOT/'tools/art_support')]
from e05_ledger_screen import produce,joints,RAIL,L,water_height
from e05_ledger import previous
from server.campaign import Campaign
from server.rules import initial_world
from server.media import MediaAccess
class WetBackdrop(unittest.TestCase):
 def test_only_12_uses_this_mesh_and_these_two_current_seat_clips(self):
  c=Campaign.from_disk(ROOT);m=MediaAccess(ROOT/'assets')
  for i,key in enumerate(('11','12','13','21','22','23','31','32','33')):
   w=initial_world();w['flags']['cover.pair']=key
   for j,seat in enumerate(['denis','vera']):
    m.begin(seat,int(key));v=c.project('E05.S02',seat,w,{},lambda p:m.issue(seat,p),lambda p:m.cache_key(seat,p));s=next(s for s in v['shots'] if s['atMs']==0);self.assertEqual(s['id'],f'E05.S02.P{2*i+1+j:02}')
    d=s.get('visual',{}).get('dressing',{}).get('modelUrl');o=(['vera','denis'][j])
    if key=='12':
     for url,name in [(d,'e05_ledger_12.glb'),(s['visual']['clipUrl'],f'e05_ledger_p{3+j:02}.json')]:
      tok=url.split('/')[-1];self.assertEqual(m.resolve(seat,tok).name,name);self.assertIsNone(m.resolve(o,tok))
    elif d:self.assertNotEqual(m.resolve(seat,d.split('/')[-1]).name,'e05_ledger_12.glb')
 def test_there_is_a_real_change_of_outline_and_drops_stop_on_the_open_sheet(self):
  rr,files=produce();unit=json.loads((ROOT/'art/units/E05.json').read_text())['shots'];self.assertTrue(all(unit[k]==v for k,v in rr.items()))
  for f,c in files.items():self.assertEqual(c,json.loads((ROOT/f).read_bytes()))
  one,two=list(files.values());self.assertNotEqual(one['camera'],two['camera']);self.assertEqual(one['props'],two['props']);self.assertEqual(one['actors'],two['actors'])
  p=one['props'];self.assertNotIn('ledger_basket',p);self.assertTrue({'screen_batten',*(f'screen_fold_{i}' for i in range(4))}<=p.keys())
  span=lambda t:abs(joints(t)[0][-1][1]-joints(t)[0][0][1]);self.assertLess(span(0),.005);self.assertGreater(span(20),.25)
  self.assertGreater(RAIL[-1][3]-RAIL[0][3],.6)
  for i,end in enumerate([21.23,22.58]):
   q=next(l for l in p[f'screen_drop_{i}']['transform'] if abs(l[0]-end)<.00001)
   surface=water_height(end,1.84+.004*i,2.338+.002*i);self.assertIsNotNone(surface);self.assertAlmostEqual(2.66+q[3]-.004,surface,places=5)
 def test_opening_cut_continuity_and_no_foreign_prop_geometry(self):
  rr,files=produce();a,p=previous();c=next(iter(files.values()))
  for r in ['denis','vera','archivist']:
   for ch in ['root','neck','spine']:self.assertEqual(a[r][ch][-1][1:],c['actors'][r][ch][0][1:])
   for f in ['l','r']:self.assertEqual(a[r]['feet'][f][-1][1:],c['actors'][r]['feet'][f][0][1:])
  b=(ROOT/'assets/visual/e05_ledger_12.glb').read_bytes();j=json.loads(b[20:20+struct.unpack_from('<I',b,12)[0]]);nodes={n['name']:n for n in j['nodes']}
  self.assertNotIn('ledger_basket',nodes);self.assertFalse(any('uri'in q for q in j['buffers']))
  for i in range(4):
   o=nodes['screen_fold_'+str(i)];self.assertTrue(o['extras']['stageGrantOnly']);self.assertGreaterEqual(len(j['meshes'][o['mesh']]['primitives']),2)
if __name__=='__main__':unittest.main()
