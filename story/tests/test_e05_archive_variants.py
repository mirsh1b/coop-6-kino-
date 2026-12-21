"""Existing R2/R3 legal grant paths, closed drawer and matching P07/P08 cut."""
from pathlib import Path
import math,json,sys,unittest
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT),str(ROOT/'tools/art_units')]
from server.campaign import Campaign
from server.media import MediaAccess
from story.tests.test_e05_witness_release import route
from e05_archive_variants import DR,R2,R3SP,folio
from e04_reels import at
class Variants(unittest.TestCase):
 def test_legal_production_and_role(self):
  c=Campaign.from_disk(ROOT);s='E05.S03';pairs=[{'denis':d,'vera':v}for d in ('D1','D2')for v in ('V1','V2')];total={'witness':0,'official':0,'duplicate':0}
  for first in pairs:
   for second in pairs:
    w,t=route(c,'a',{'E05.C01':first,'E05.C02':second});key=w['flags']['archive.source'];total[key]+=1;self.assertEqual(t,1064000);m=MediaAccess(ROOT/'assets')
    for who,n in [('denis',0),('vera',1)]:
     m.begin(who,(s,who,str(first),str(second)));q=c.project(s,who,w,{},lambda p:m.issue(who,p),lambda p:m.cache_key(who,p))['shots']
     self.assertEqual([(x['atMs'],x['durationMs'])for x in q],[(0,17000),(17000,16000),(33000,13000)])
     id,variant={'witness':(1,'R1'),'official':(3,'R2'),'duplicate':(5,'R3')}[key];ident=id+n;self.assertEqual(q[0]['id'],f'E05.S03.P{ident:02}');self.assertEqual(q[0]['variant'],variant)
     a=q[0]['visual'];url=a['clipUrl'];rel=url.rsplit('/',1)[1]
     self.assertIsNone(m.resolve('denis'if n else 'vera',rel))
     if id!=1:
      self.assertEqual(m.resolve(who,rel).name,f'e05_archive_p{ident:02}_{variant.lower()}.json')
      self.assertEqual(m.resolve(who,a['dressing']['modelUrl'].rsplit('/',1)[1]).name,f'e05_{variant.lower()}_{who[0]}.glb')
      self.assertFalse(a.get('portraits'))
  self.assertEqual(total,{'witness':8,'official':3,'duplicate':5})
 def test_exact_input_output_and_closed_picture(self):
  def read(p):return json.loads((ROOT/'assets/visual/clips'/p).read_bytes())
  ref=read('e05_review_p07.json')
  for ids,version,items in [((3,4),'r2',('act_cover','act_clasp')),((5,6),'r3',('copy_spacer','copy_leaf_l','copy_leaf_r'))]:
   for i in ids:
    a=read(f'e05_archive_p{i:02}_{version}.json')
    for tone in ('neutral','clean','improv','suspect'):
     prev=read('e05_ledger_end_'+tone+'_21.json')
     for who,k in a['actors'].items():
      for f in ('root','neck','spine','drop'):
       if f in prev['actors'][who]:self.assertEqual(k[f][0][1:],prev['actors'][who][f][-1][1:])
       self.assertEqual(k[f][-1][1:],ref['actors'][who][f][0][1:])
      for side,q in k['feet'].items():
       self.assertEqual(q[0][1:],prev['actors'][who]['feet'][side][-1][1:]);self.assertEqual(q[-1][1:],ref['actors'][who]['feet'][side][0][1:])
      for side,h in k['hands'].items():
       scheduled=ref['actors'][who]['hands'][side]
       for field in ('keys','grip'):self.assertEqual(h[field][-1][1:],scheduled[field][0][1:])
    for name in ('witness_drawer','witness_pen','witness_radio','witness_wet'):
     self.assertEqual(a['props'][name]['transform'][-1][1:],ref['props'][name]['transform'][0][1:])
    self.assertFalse(any(k.startswith('witness_ink_')or k=='witness_original'for k in a['props']))
    for k in items:self.assertEqual(a['props'][k]['visible'][-1],[17,0])
   x,y=[read(f'e05_archive_p{k:02}_{version}.json')for k in ids]
   self.assertEqual(x['actors'],y['actors']);self.assertEqual(x['props'],y['props']);self.assertNotEqual(x['camera'],y['camera'])
  for version,extra in [('R2',[R2]),('R3',[R3SP,folio(0),folio(1)])]:
   for t in [0,.5,2.4,15.10,16.0,17]:
    dy=at(DR[version],t)[1]
    for q in extra:self.assertLess(abs(at(q,t)[1]-dy),.014)
if __name__=='__main__':unittest.main()
