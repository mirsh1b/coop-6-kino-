"""Both shipping roles, exact two isolated instrument grants. No camera/audio sign-off."""
import json,sys,unittest
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R),str(R/'tools/art_support')]
from server.campaign import Campaign
from tools.qa.checkpoint_preflight import _prefix
from tools.release.candidate import published_visual_media
from server.court_surround import city_for,CITY
from e02_street_surround import unpack
N='assets/visual/e02_s03_neutral_yard.glb'
O='assets/visual/set06.glb'
assets={'denis':'assets/visual/e02_s01_intercom_elapsed.glb','vera':'assets/visual/e02_s01_truck_clock.glb'}
class ScopedInstruments(unittest.TestCase):
 def test_camera_read_mark_is_on_the_lit_pixels_of_its_own_physical_surface(self):
  tracks=json.loads((R/'tests/client/authoring/e02_s01_cameras.json').read_bytes())['tracks']
  for role,own in assets.items():
   sid='E02.S01.P0'+('5' if role=='denis' else '6')
   start,end,x,y,z,_=tracks[sid]['reads'][0];self.assertGreaterEqual(end-start,6)
   c=json.loads((R/('assets/visual/clips/'+sid.lower().replace('.','')+'.json').replace('clips/e','clips/ce')).read_bytes())
   self.assertEqual(c['camera'],tracks[sid]['camera'])
   g,_=unpack(R/own)
   stars=[q for m in g['meshes'] for q in m['primitives'] if g['materials'][q['material']]['name']=='emissive_marks']
   self.assertEqual(len(stars),1)
   acc=g['accessors'][stars[0]['attributes']['POSITION']]
   self.assertTrue(all(lo<=v<=hi for lo,v,hi in zip(acc['min'],(x,z,-y),acc['max'])))
   self.assertLess(acc['max'][2]-acc['min'][2],.001)
   self.assertGreater(acc['max'][1]-acc['min'][1],.025)
   self.assertGreater(acc['max'][0]-acc['min'][0],.09)
 def test_both_private_instruments_on_every_visible_track(self):
  c=Campaign.from_disk(R);episodes=[json.loads(p.read_bytes()) for p in (R/'story/episodes').glob('E*.json')]
  public=published_visual_media({'shots':c.visual},episodes)[0];self.assertTrue({N,CITY,*assets.values()}<=public)
  for role,own in assets.items():
   other=next(a for n,a in assets.items() if n!=role);expected='E02.S01.P0'+('5' if role=='denis' else '6')
   g,_=unpack(R/own);self.assertEqual({n['name'] for n in g['nodes']},{'e02_private_'+('elapsed' if role=='denis' else 'clock')})
   for cut in (False,True):
    for recipe in ('a','k2a'):
     route=json.loads((R/f'story/tests/routes/{recipe}.json').read_bytes())
     for sid in ('E02.S01','E02.S02','E02.S03','E02.S04','E02.S05'):
      w,*_=_prefix(c,route,sid,extended_cut=cut);granted=[]
      def grant(p):granted.append(p);return p
      ss=c.project(sid,role,w,{},grant)['shots']
      self.assertNotIn(O,granted);self.assertNotIn('assets/visual/lod/set06.glb',granted);self.assertNotIn(other,granted)
      self.assertEqual(own in granted,sid=='E02.S01')
      for s in ss:
       v=s['visual']
       if sid=='E02.S01':
        self.assertEqual(v['modelUrl'],N)
        if s['id']==expected:self.assertEqual(v['dressing']['modelUrl'],own);self.assertEqual(v['surround']['modelUrl'],CITY)
        else:self.assertEqual(v['dressing']['modelUrl'],CITY)
       if sid=='E02.S02' and s['id'] not in ('E02.S02.P01','E02.S02.P02'):
        self.assertEqual(v['surround']['modelUrl'],CITY);self.assertEqual(v['dressing']['modelUrl'],f'assets/visual/e02_street_{role[0]}.glb')
   self.assertIsNone(city_for(expected,{'model':N,'dressing':{'model':other}}))
if __name__=='__main__':unittest.main()
