"""QA of final E05.S01 → each newly authored S02 entrance. Still not a media watch."""
import json,sys,struct,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT),str(ROOT/'tools/art_support')]
from e05_ledger import produce,previous,BASKET,REQ,INV
from server.campaign import Campaign
from server.rules import initial_world
from server.media import MediaAccess
class TwoEdges(unittest.TestCase):
 def test_branch11_scene_marks_and_isolated_opaque_tickets(self):
  c=Campaign.from_disk(ROOT);media=MediaAccess(ROOT/'assets')
  for i,key in enumerate(('11','12','13','21','22','23','31','32','33')):
   w=initial_world();w['flags'].update({'cover.pair':key,'E05.C01.denis':'D'+key[0],'E05.C01.vera':'V'+key[1]})
   for j,seat in enumerate(('denis','vera')):
    other=['vera','denis'][j];media.begin(seat,100+i);v=c.project('E05.S02',seat,w,{},lambda p:media.issue(seat,p),lambda p:media.cache_key(seat,p));first=[s for s in v['shots'] if s['atMs']==0];self.assertEqual(len(first),1);s=first[0];self.assertEqual(s['id'],f'E05.S02.P{2*i+1+j:02}');self.assertEqual(s['durationMs'],23000)
    if i==0:
     self.assertEqual(s['visual']['role'],seat)
     for url,expected in [(s['visual']['dressing']['modelUrl'],'e05_ledger_11.glb'),(s['visual']['clipUrl'],f'e05_ledger_p{1+j:02}.json')]:
      token=url.split('/')[-1];self.assertEqual(media.resolve(seat,token).name,expected);self.assertIsNone(media.resolve(other,token))
    else:
     path=s.get('visual',{}).get('dressing',{}).get('modelUrl');self.assertTrue(not path or media.resolve(seat,path.split('/')[-1]).name!='e05_ledger_11.glb')
 def test_two_views_one_real_physical_history(self):
  rows,clips=produce();unit=json.loads((ROOT/'art/units/E05.json').read_text())['shots'];self.assertTrue(all(unit[k]==v for k,v in rows.items()))
  for f,c in clips.items():self.assertEqual(c,json.loads((ROOT/f).read_bytes()))
  p,q=list(clips.values())[:2];self.assertEqual(p['actors'],q['actors']);self.assertEqual(p['props'],q['props']);self.assertNotEqual(p['camera'],q['camera']);self.assertEqual(set(p['actors']),{'denis','vera','archivist'})
  old,props=previous()
  for role,a in p['actors'].items():
   for chan in ['root','neck','spine']:self.assertEqual(a[chan][0][1:],old[role][chan][-1][1:])
   for foot in ['l','r']:self.assertEqual(a['feet'][foot][0][1:],old[role]['feet'][foot][-1][1:])
   for side,h in a['hands'].items():
    for chan in ['keys','grip']:self.assertEqual(h[chan][0][1:],old[role]['hands'][side][chan][-1][1:])
  for k,o in props.items():
   if 'transform' in o:
    for x,y in zip(o['transform'][-1][1:],p['props'][k]['transform'][0][1:]):self.assertAlmostEqual(x,y,places=5)
  b=p['props']['ledger_basket']['transform'];self.assertEqual(b[1][:4],[13.8,0,0,0]);self.assertEqual(b[5][1:],b[6][1:]);self.assertEqual((b[5][0],b[6][0]),(17.02,17.79))
  v=p['props']['intake_box_v']['transform'];g=p['props']['intake_gloves']['transform'];drifts=[tuple(round(y-x,5) for x,y in zip(a[1:4],b[1:4])) for a,b in zip(v,g)];self.assertEqual(len(set(drifts)),1)
 def test_stiff_sheets_do_not_slide_through_existing_open_book(self):
  from e05_perform import lookup
  _,clips=produce();p=next(iter(clips.values()))['props'];bk=p['intake_book']['transform'][0];cx,cy,cz=[a+b for a,b in zip((1.77,1.95,.914),bk[1:4])]
  for key,base in [('ledger_request',REQ),('ledger_inventory',INV)]:
   for i in range(231):
    q=lookup(p[key]['transform'],i/10);x,y,z=[a+b for a,b in zip(base,q)]
    overlaps=abs(x-cx)<(.137+.275)/2 and abs(y-cy)<(.188+.195)/2
    self.assertFalse(overlaps and z<cz+.019, (key,i/10,z,cz))
 def test_open_real_mesh_and_public_anchors(self):
  b=(ROOT/'assets/visual/e05_ledger_11.glb').read_bytes();j=json.loads(b[20:20+struct.unpack_from('<I',b,12)[0]]);nodes={n['name']:n for n in j['nodes']}
  for k,q in {'ledger_basket':BASKET,'ledger_inventory':INV,'ledger_request':REQ}.items():
   o=nodes[k];self.assertTrue(o['extras']['stageGrantOnly']);self.assertTrue(all(abs(i-v)<1e-5 for i,v in zip(o['translation'],(q[0],q[2],-q[1]))))
  self.assertGreaterEqual(len(j['meshes'][nodes['ledger_basket']['mesh']]['primitives']),4);self.assertFalse(any('uri' in q for q in j['buffers']))
if __name__=='__main__':unittest.main()
