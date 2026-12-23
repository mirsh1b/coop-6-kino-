"""Small deterministic CPU gate for the actual role cuts and attached GLB. Not two-client playback."""
import json,math,os,subprocess,sys,tempfile
from pathlib import Path
from unittest import TestCase,main
ROOT=Path(__file__).resolve().parents[2];SOURCE=Path(os.environ.get('E06_WAIT_SOURCE',ROOT))
def read(p):return json.loads(Path(p).read_text())
class WaitAtRamp(TestCase):
 @classmethod
 def setUpClass(cls):
  cls.rows={};src=read(SOURCE/'art/units/E06.json')['shots'];dst=read(ROOT/'art/units/E06.json')['shots']
  for before,num in [('05','09'),('06','10')]:
   # The two verified input clip IDs are stable even while the parent is integrating the preceding unit.
   start=read(SOURCE/f'assets/visual/clips/ce06s02p{before}.json');g=dst['E06.S02.P'+num];end=read(ROOT/g['clip'])
   if 'E06.S02.P'+before in src:assert g['cast']==src['E06.S02.P'+before]['cast']
   with tempfile.TemporaryDirectory() as t:
    f=Path(t)/'grant.json';f.write_text(json.dumps(g))
    times=','.join(str(i/4) for i in range(65));r=json.loads(subprocess.check_output(['node',str(ROOT/'tools/art_units/e06_wait_pose.mjs'),str(ROOT),str(ROOT/g['clip']),str(f),'anton','porterb'],env={**os.environ,'M5_TIMES':times,'M5_OPTICAL':'1'}))
   cls.rows[num]=(start,end,g,r['optical'])
 def test_cut_and_loaded_platform(self):
  for s,e,g,_ in self.rows.values():
   self.assertEqual(e['duration'],16);self.assertEqual(s['duration'],22)
   self.assertEqual(set(s['actors']),set(e['actors']))
   for x,y in zip(s['camera'][-1][1:],e['camera'][0][1:]):self.assertAlmostEqual(x,y,places=4)
   for i,a in s['actors'].items():
    b=e['actors'][i];self.assertEqual(a['root'][-1][1:],b['root'][0][1:]);self.assertEqual(b['root'][0][1:],b['root'][-1][1:])
    for side,f in a.get('feet',{}).items():self.assertEqual(f[-1][1:],b['feet'][side][-1][1:])
   for node in ['relief_transfer_seat','shelter_folded_platform','board_axle_f','board_axle_r','wash_mark']:
    self.assertEqual(s['props'][node]['transform'][-1][1:],e['props'][node]['transform'][0][1:]);self.assertEqual(e['props'][node]['transform'][0][1:],e['props'][node]['transform'][-1][1:])
 def test_skeleton_meets_loaded_mesh(self):
  for _,e,g,ck in self.rows.values():
   for q in ck:
    # The palm offset is anatomical; test_e06_cart_contact checks the actual rubber and skin.
    self.assertLess(q['heldPalmTarget'],.015)
    if 1.75<=q['t']<=7.25:self.assertLess(q['freePalmWeb'],.018)
    if q['t']>=.5:self.assertLess(q['helperPalmHem'],.018)
 def test_two_camera_focus_and_public_plate(self):
  def visible(p):return max(map(abs,p['ndc']))<.85 and p['occluder'] is None
  d=self.rows['09'];v=self.rows['10'];self.assertNotEqual(d[1]['camera'],v[1]['camera']);self.assertNotEqual(d[2]['dressing'],v[2]['dressing'])
  for row,n,key,lo,hi in [(d,13,'cloth',2.2,6.6),(d,6,'mark',10.25,12.25),(v,8,'farEdge',3.3,6.5),(v,6,'ripple',11.5,15),(d,4,'plate',10,12.6),(v,4,'plate',9,11.8)]:
   self.assertGreaterEqual(sum(visible(q[key]) for q in row[3] if lo<=q['t']<=hi),n,key)
 def test_distinct_primary_roles_same_public_motion(self):
  a,b=(self.rows[n][1] for n in ('09','10'));self.assertEqual(a['actors'],b['actors'])
  for x in ('relief_wet_sling','relief_ripple','relief_transfer_seat','shelter_folded_platform'):self.assertEqual(a['props'][x],b['props'][x])
 def test_single_wet_cue_clear_of_two_radio_tails(self):
  s=read(ROOT/'story/episodes/E06.json')['scenes']['E06.S02'];catalog=read(ROOT/'audio/catalog.json');fx=read(ROOT/'audio/foley.json');hits=[q for q in s['cues'] if q.get('fxId')=='FX.42'];self.assertEqual(len(hits),1);q=hits[0]
  self.assertEqual((q['atMs'],q['visibility'],q['bus']),(54160,'both','ambience'));self.assertTrue((ROOT/fx['FX.42']['url'].lstrip('/')).is_file())
  for n in ('E06.L015','E06.L016'):
   line=next(k for k in s['cues'] if k.get('lineId')==n);self.assertLessEqual(line['atMs']+catalog[n]['durationMs'],q['atMs']);self.assertEqual(line['bus'],'radio')
  self.assertLess(q['atMs']+fx['FX.42']['durationMs'],s['durationMs'])
if __name__=='__main__':main()
