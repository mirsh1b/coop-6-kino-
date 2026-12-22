import json,unittest
from pathlib import Path
from server.campaign import Campaign
from server.rules import initial_world
ROOT=Path(__file__).resolve().parents[2]
class PrinterReturn(unittest.TestCase):
 def setUp(self):self.c=Campaign.from_disk(ROOT)
 def run_to_printer(self,recipe,*,standard=False,vote=None):
  c=self.c;w=initial_world();route=json.loads((ROOT/'story/tests/routes'/(recipe+'.json')).read_bytes());sid=c.start;seen=set();clock=0
  if standard:w['flags']['edition.standard50']=True
  if vote:route['E10.C04']=dict(zip(('denis','vera'),vote))
  while sid and sid!='E10.S07':
   self.assertNotIn(sid,seen);seen.add(sid);w['visited'].append(sid);s=c.scenes[sid];decision=s.get('decision');old=dict(w['actors']);pair=route[decision['key']] if decision else {};clock+=s['durationMs'];target=c.transition(sid,w,pair)
   if decision:w['history'][decision['key']]={'scene':sid,'answers':dict(pair),'actors':old,'next':target,'atMs':clock}
   sid=target
  self.assertEqual(sid,'E10.S07');return w
 def test_routing(self):
  specific='assets/visual/e10_return_printer_ink.glb'
  for recipe in ['a','b','c','d','h1','h2','h3']:
   w=self.run_to_printer(recipe)
   for r in ['denis','vera']:
    grants=[];grant=lambda p:grants.append(p)or p
    x=self.c.project('E10.S07',r,w,{},grant);shots=x['shots'];self.assertEqual(len(shots),1)
    if shots[0]['id']=='E10.PR.MA':
     self.assertIn(specific,grants);self.assertEqual(w['flags']['ending'],'A');self.assertTrue(w['flags']['bond.mutual']);self.assertEqual([a['uniformTier'] for a in shots[0]['visual']['cast']],['elite','elite']);self.assertEqual([s['atMs'] for s in x['cues']],[320,1400,7400]);self.assertEqual(shots[0]['durationMs'],20000);self.assertEqual(shots[0]['visual']['modelUrl'],'assets/visual/e10_return_office.glb')
    else:
     self.assertNotIn(specific,grants)
     if not shots[0]['id'].startswith('E10.PR.M'):self.assertNotIn('assets/visual/clips/e10_final_printer_ma.json',grants)
    if recipe=='a':self.assertEqual(shots[0]['id'],'E10.PR.MA')
 def test_one_shared_observable_leaf(self):
  w=self.run_to_printer('a');data=[]
  for r in ['denis','vera']:
   v=self.c.project('E10.S07',r,w,{},lambda p:p)['shots'][0]['visual'];data.append((v['modelUrl'],v['dressing'],v['clipUrl']));self.assertNotIn('portraits',v);self.assertNotIn('cardUrl',v)
  self.assertEqual(*data)
 def test_all_four_resolved_forms_only_expose_their_ink(self):
  ending_assets={'A':'assets/visual/e10_return_printer_ink.glb',
                 **{e:f'assets/visual/e10_return_printer_ink_{e.lower()}.glb' for e in 'BCD'}}
  witnesses={}
  for d in ('D1','D2','D3'):
   for v in ('V1','V2','V3'):
    w=self.run_to_printer('a',standard=True,vote=(d,v));witnesses.setdefault(w['flags']['ending'],(d,v))
  self.assertEqual(set(witnesses),set('ABCD'))
  for standard in (False,True):
   for expected,vote in witnesses.items():
    with self.subTest(standard=standard,outcome=expected):
     w=self.run_to_printer('a',standard=standard,vote=vote)
     w=json.loads(json.dumps(w))
     for r in ('denis','vera'):
      grants=[];result=self.c.project('E10.S07',r,w,{},lambda p:grants.append(p)or p)
      shot,=result['shots'];self.assertEqual((shot['id'],shot['durationMs']),('E10.PR.M'+expected,20000))
      self.assertEqual(shot['visual']['dressing']['modelUrl'],ending_assets[expected])
      self.assertEqual(set(grants)&set(ending_assets.values()),{ending_assets[expected]})
      self.assertTrue((ROOT/ending_assets[expected]).is_file())
      self.assertEqual([x['atMs'] for x in result['cues']],[320,1400,7400])
     self.assertEqual(self.c.transition('E10.S07',w,{}),'E10.S08')
  self.assertEqual(len({(ROOT/p).read_bytes() for p in ending_assets.values()}),4)
 def test_solo_outcomes_keep_empty_seat_both_views_and_credits(self):
  seen=set()
  for standard in (False,True):
   for sample,survivor,missed in [('d','denis','vera'),('h1','vera','denis'),('h2','vera','denis'),('h3','vera','denis')]:
    for vote in ((d,v) for d in ('D1','D2','D3') for v in ('V1','V2','V3')):
     w=self.run_to_printer(sample,standard=standard,vote=vote)
     w=json.loads(json.dumps(w))
     projected=[]
     for r in ('denis','vera'):
      grants=[];out=self.c.project('E10.S07',r,w,{},lambda p:grants.append(p)or p)
      shot,=out['shots'];key=shot['variant'];seen.add(key)
      self.assertEqual(key,missed[0].upper()+w['flags']['ending'])
      self.assertEqual((shot['durationMs'],shot['atMs']),(20000,0))
      a,=shot['visual']['cast'];self.assertEqual(a['role'],survivor)
      self.assertNotEqual(w['actors'][missed],missed);self.assertNotEqual(a['role'],w['actors'][missed])
      self.assertEqual(shot['visual']['modelUrl'],'assets/visual/e10_return_office.glb')
      self.assertEqual(shot['visual']['dressing']['modelUrl'],f'assets/visual/e10_return_printer_{key.lower()}.glb')
      self.assertEqual(set(p for p in grants if 'e10_return_printer_' in p),{shot['visual']['dressing']['modelUrl']})
      self.assertEqual([x.get('speaker') for x in out['cues']],[None,survivor])
      self.assertEqual(shot['visual']['role'],r)
      projected.append({**shot,'visual':{k:v for k,v in shot['visual'].items() if k!='role'}})
     self.assertEqual(*projected)
     self.assertEqual(self.c.transition('E10.S07',w,{}),'E10.S08')
  self.assertEqual(seen,{'DB','DC','DD','VB','VC','VD'})
 def test_hospital_variants_are_reachable_in_both_editions(self):
  from tools.qa.checkpoint_preflight import _prefix
  pair=lambda d,v:{'denis':d,'vera':v}
  base=json.loads((ROOT/'story/tests/routes/a.json').read_bytes())
  final={'A':(('D2','V1'),('D2','V1')),'B':(('D1','V1'),('D2','V2')),
         'C':(('D1','V1'),('D1','V1')),'D':(('D1','V1'),('D1','V3'))}
  for kind,mods,status,cast,remote in [
    ('HH',{'E08.C04':pair('D1','V2'),'E09.C04':pair('RETURN','MOVE')},('wounded','wounded'),[],'denis'),
    ('HD',{'E09.C04':pair('RETURN','MOVE')},('wounded','healthy'),['vera'],'denis'),
    ('HV',{'E08.C04':pair('D1','V2')},('healthy','wounded'),['denis'],'vera')]:
   for ending,(record,vote) in final.items():
    route={**base,**mods,'E10.C02':pair(*record),'E10.C04':pair(*vote)}
    for old in (False,True):
     w,_,_=_prefix(self.c,route,'E10.S07',extended_cut=old)
     w=json.loads(json.dumps(w))
     self.assertEqual(tuple(w['status'][r]for r in ('denis','vera')),status)
     for r in ('denis','vera'):
      grants=[];out=self.c.project('E10.S07',r,w,{},lambda p:grants.append(p)or p)
      shot,=out['shots'];key=kind+ending
      self.assertEqual((shot['variant'],shot['durationMs']),(key,20000))
      self.assertEqual([x['role']for x in shot['visual']['cast']],cast)
      self.assertEqual([x.get('speaker')for x in out['cues']],[None,remote])
      self.assertEqual(out['cues'][-1]['bus'],'radio')
      self.assertEqual(set(p for p in grants if 'e10_return_printer_'in p),{f'assets/visual/e10_return_printer_{key.lower()}.glb'})
     self.assertEqual(self.c.transition('E10.S07',w,{}),'E10.S08')
 def test_other_healthy_outcomes_are_naturally_reachable(self):
  from tools.qa.checkpoint_preflight import _prefix
  pair=lambda d,v:{'denis':d,'vera':v}
  base=json.loads((ROOT/'story/tests/routes/a.json').read_bytes())
  finals={'A':(('D2','V1'),('D2','V1')),'B':(('D1','V1'),('D2','V2')),
          'C':(('D1','V1'),('D1','V1')),'D':(('D1','V1'),('D1','V3'))}
  for label,friend in [('F',('D1','V1')),('X',('D2','V2')),('P',('D1','V2'))]:
   for ending,(record,vote)in finals.items():
    route={**base,'E03.C04':pair('D2','V1'),'E07.C04':pair(*friend),'E10.C02':pair(*record),'E10.C04':pair(*vote)}
    for old in (False,True):
     w,_,elapsed=_prefix(self.c,route,'E10.S07',extended_cut=old)
     self.assertEqual(elapsed,2652000 if old else 2352000)
     w=json.loads(json.dumps(w))
     for r in ('denis','vera'):
      grants=[];out=self.c.project('E10.S07',r,w,{},lambda p:grants.append(p)or p)
      shot,=out['shots'];key=label+ending
      self.assertEqual((shot['variant'],shot['durationMs'],shot['visual']['role']),(key,20000,r))
      self.assertEqual([x['role'] for x in shot['visual']['cast']],['denis','vera'])
      self.assertEqual(set(p for p in grants if 'e10_return_printer_'in p),{f'assets/visual/e10_return_printer_{key.lower()}.glb'})
      self.assertEqual([x.get('speaker')for x in out['cues']],([None,'denis']if label=='X'else[None,'denis','vera']))
     self.assertEqual(self.c.transition('E10.S07',w,{}),'E10.S08')
if __name__=='__main__':unittest.main()
