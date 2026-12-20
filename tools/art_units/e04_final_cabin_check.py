"""Optional actual asset ray tests plus portable reproducibility/contact checks."""
import argparse,sys,unittest,math,json,struct
from pathlib import Path
from e04_reels import at
import e04_final_cabin as cb
from e04_final_pharmacy_check import header
ROOT=Path(__file__).resolve().parents[2]
class Cabin(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.ch,cls.reels=cb.produce(ROOT);cls.before,cls.after=cb.S04();cls.next,cls.props=cb.S05(cls.before,cls.after)
 def v(self,a,b,tol=1e-4):self.assertLessEqual(math.dist(a,b),tol,(a,b))
 def test_actual_mount_clock_identity_and_never_moves_parked_car(self):
  raw=json.loads((ROOT/'story/episodes/E04.json').read_bytes())['scenes']
  for key,meta in self.ch['shots'].items():
   sid=key[:7];shot=next(x for x in raw[sid]['shots'] if x['id']==key);c=self.reels[meta['clip']]
   self.assertEqual('rain_cabin',meta['set']);self.assertEqual(meta['model'],'assets/visual/e04_cabin.glb');self.assertEqual(c['duration']*1000,shot['durationMs']);self.assertEqual(c,json.loads((ROOT/meta['clip']).read_bytes()))
   self.assertNotIn('e04_car',c['props']);self.assertEqual({'denis','vera'},set(c['actors']))
   for name,want in [('denis',cb.DRO),('vera',cb.VRO)]:
    self.v(c['actors'][name]['root'][0][1:],want)
    self.assertTrue(all(k[1:]==list(want) for k in c['actors'][name]['root']))
   # This script does not use a mystifying third generic paper or another radio.
   self.assertEqual(set(c['props']),{'e04_cab_ticket','e04_cab_radio','e04_cab_folder','e04_cab_towel'})
 def test_actual_cut_has_same_bodies_mounted_items_lens_per_role_and_feet(self):
  r=list(self.reels.values());a,b=r[0],r[2]
  for i in (0,1):self.assertEqual(r[i]['camera'][-1][1:],r[i+2]['camera'][0][1:])
  for v in (r[:2],r[2:]):
   self.assertNotEqual(v[0]['camera'],v[1]['camera']);self.assertEqual(v[0]['actors'],v[1]['actors']);self.assertEqual(v[0]['props'],v[1]['props'])
  for role,actor in a['actors'].items():
   k=b['actors'][role]
   for tag in ('root','neck','spine','drop'):self.v(actor[tag][-1][1:],k[tag][0][1:])
   self.assertEqual(actor['feet'],k['feet'])
   for side,h in actor['hands'].items():
    for tag in ('grip','keys'):self.v(h[tag][-1][1:],k['hands'][side][tag][0][1:])
  for name,prop in a['props'].items():
   q=b['props'][name];self.v(at(prop['transform'],15),at(q['transform'],0))
   for k,v in prop.get('morph',{}).items():self.v(at(v,15),at(q['morph'][k],0))
 def test_device_contact_from_shoulder_to_center_soft_wrap_held_then_released(self):
  p=self.after['e04_cab_radio'];h=self.before['vera']['hands']['r']['keys']
  for t in (5.88,6.19,6.49,7.04,7.75,8.37,8.68):
   self.v([x+y for x,y in zip(cb.RADIO,at(p['transform'],t)[:3])],at(h,t)[:3],.007)
  self.v([x+y for x,y in zip(cb.RADIO,at(p['transform'],15)[:3])],cb.CONSOLE)
  lifted=self.after['e04_cab_towel'];rest=self.props['e04_cab_towel'];self.assertGreater(at(lifted['morph']['wrap'],5.54)[0],.99)
  self.assertLess(at(rest['morph']['wrap'],4.1)[0],.1)
  self.v([x+y for x,y in zip(cb.TOWEL,at(rest['transform'],15)[:3])],cb.LOOSE)
 def test_her_hand_reaches_for_folder_independently_and_fingers_meet_correct_corners(self):
  p=self.props['e04_cab_folder'];a=self.next['denis']['hands']['l'];b=self.next['vera']['hands']['l']
  self.assertEqual(at(p['transform'],0),at(p['transform'],11.22))
  # Both have distinct contact patches while the book genuinely changes hands.
  for t in (12.65,13.16):
   center=cb.origin(at(p['transform'],t),cb.FOLDER)
   da=at(a['keys'],t)[:3];va=at(b['keys'],t)[:3]
   self.assertGreater(math.dist(da,va),.09)
   for palm,x,y in [(da,.034,.084),(va,-.07,.105)]:
    self.v(palm,[center[0]+x,center[1]+y,center[2]+.015],.014)
  self.assertGreater(at(b['grip'],13.17)[0],.5);self.assertLess(at(a['grip'],13.17)[0],.15)
  # At the visual climax the route is unfolded under the actual lampshade, not floating above it.
  ticket=self.props['e04_cab_ticket'];xyz=cb.origin(at(ticket['transform'],8.85),cb.TICKET)
  self.v(xyz,[-4.3,-3.02,1.062]);self.assertEqual(1,at(ticket['morph']['open'],8.85)[0]);self.assertLess(xyz[2],1.327)
def models(srcs,ray):
 ch,rs=cb.produce(ROOT)
 for src in srcs:
  j=header(Path(src));nodes={x.get('name'):x for x in j['nodes']}
  for name,xyz in [('e04_cab_radio',cb.RADIO),('e04_cab_towel',cb.TOWEL),('e04_cab_folder',cb.FOLDER),('e04_cab_ticket',cb.TICKET)]:
   nd=nodes[name];x,y,z=xyz;assert math.dist(nd['translation'],[x,z,-y])<.00002
   if name in ('e04_cab_towel','e04_cab_ticket'):
    mesh=j['meshes'][nd['mesh']];assert ('wrap' if name.endswith('towel') else 'open') in mesh['extras']['targetNames']
  if ray:
   from e04_final_sightlines import screen_hits
   for name,c in rs.items():
    blocked=screen_hits(src,c['camera'],.1)
    if blocked:raise AssertionError((name,blocked[:10]))
  print(src,'4 model pivots; 2 working shapes; axis samples' if ray else '4 pivots; 2 shapes',len(rs)*151 if ray else '')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--glb',action='append',default=[]);p.add_argument('--ray',action='store_true');o=p.parse_args();models(o.glb,o.ray);unittest.main(argv=[sys.argv[0]])

