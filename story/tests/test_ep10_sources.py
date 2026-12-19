import unittest,csv
from route_oracle import *
class LastSources(unittest.TestCase):
 def setUp(self):self.m,self.s=load()
 def test_full_ratified_quote_is_always_from_the_actual_speaker(self):
  with (BASE/'production/lines-E02.tsv').open() as f:early={r['id']:r['text'] for r in csv.DictReader(f,delimiter='\t')}
  for v,lid in [('V1','E02.L038'),('V2','E02.L040')]:
   w=World(flag={'pap.release':False,'E02.C04.vera':v})
   cues=[q for q in self.s['E10.S01']['cues'] if q.get('speaker')=='g02' and visible(q,w,'denis')];self.assertEqual(len(cues),1)
   quote=cues[0]['text'].split('«')[1].split('»')[0];self.assertEqual(quote.rstrip('.'),early[lid].rstrip('.'))
 def test_matched_printer_anchor_lines_and_sfx(self):
  o=self.s['E01.S01'];z=self.s['E10.S07'];self.assertEqual(z['durationMs'],20000)
  old=next(q for q in o['cues'] if q.get('fxId')=='FX.01');new=next(q for q in z['cues'] if q.get('fxId')=='FX.01');self.assertEqual((old['atMs'],new['atMs']),(320,320))
  t=next(q for q in o['cues'] if q.get('lineId')=='E01.L001')['atMs']
  for loss in (None,'denis','vera'):
   w=World(flag={'ending':'C','bond.mutual':False});w.status.update({loss:'dead'} if loss else {})
   cues=[q for q in z['cues'] if q.get('text')=='Не мните уголок.' and visible(q,w,'denis')];self.assertEqual(len(cues),1);self.assertEqual(t,cues[0]['atMs'])
   if loss:self.assertNotEqual(cues[0]['speaker'],loss)
  w=World(flag={'ending':'A'},status={'denis':'wounded','vera':'wounded'});self.assertEqual(active_timeline(z,w,'vera')[0][2],'E10.PR.HHA')
 def test_both_final_utterances_fit_before_the_printer(self):
  for key in 'ABCD':
   w=World(flag={'E10.C04.denis':'D1','E10.C04.vera':'V1'})
   s=self.s['E10.S06'+key];cues=[q for q in s['cues'] if q.get('lineId') and visible(q,w,'denis')]
   self.assertEqual([q['speaker'] for q in cues],['denis','vera'])
if __name__=='__main__':unittest.main()
