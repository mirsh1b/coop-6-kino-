import os,itertools,unittest
from route_oracle import *
class E09(unittest.TestCase):
 def setUp(self):self.m,self.s=load()
 def walk(self,world,route):
  out=[]
  def view(s,w):
   if s['chapter']!='E09':return
   for seat in SEATS:
    active_timeline(s,w,seat)
    live=[c for c in s['cues'] if visible(c,w,seat) and 'lineId'in c and not c.get('archive')]
    self.assertFalse(any(w.status.get(c['speaker'])=='dead' for c in live),(s['id'],seat))
   out.append((s,copy.deepcopy(w)))
  w,h=play(route,'E09.S01',world,snapshot=view)
  self.assertEqual(len(out),6);self.assertEqual(sum(v['durationMs'] for v,_ in out),240000)
  self.assertEqual(sum(ranges_ms(v['edit']['action']) for v,_ in out),210000)
  self.assertEqual(sum(ranges_ms(v['edit']['participation']['g02']) for v,_ in out),195000)
  self.assertEqual(sum(bool(v.get('decision')) for v,_ in out),4)
  return out[-1][1],out
 def start(self,**flags):
  w=World(flag={'take.denis':'denis','take.vera':'vera','dark.nina':'safe','signal':1,'crew17':'betray','pap.release':False,'pap.corrected':False,**flags})
  return w
 def test_both_posts_and_healthy_replacements(self):
  for inside in SEATS:
   out='vera' if inside=='denis' else 'denis'
   route={'E09.C01':dict(denis='D1' if inside=='denis' else 'D2',vera='V1' if inside=='denis' else 'V2'),'E09.C03':{inside:'LISTEN',out:'CREW'},'E09.C04':{inside:'RETURN',out:'MOVE'}}
   for timur,expected in [('healthy','timur'),('dead','lida'),('wounded','lida')]:
    w0=self.start();w0.status['timur']=timur
    w,trail=self.walk(w0,route)
    self.assertEqual(w.actor[inside],expected);self.assertEqual(w.status[inside],'dead')
    self.assertNotEqual(w.status.get(out),'dead');self.assertEqual(w.status['asya'],'dead')
    pre=trail[-2]; self.assertEqual(pre[0]['id'],'E09.S05');self.assertEqual(pre[1].actor[inside],inside)
    self.assertIn(w.flag['last.'+inside],[q['lineId'] for q in pre[0]['cues'] if visible(q,pre[1],out) and 'lineId' in q])
    self.assertIn(w.flag['last.asya'],[q['lineId'] for q in pre[0]['cues'] if visible(q,pre[1],inside) and 'lineId' in q])
 def test_warning_preserves_possible_safe_exit_and_other_adult_is_independent(self):
  for inc,out in [(i,o) for i in ['STAY','RETURN'] for o in ['HOLD','MOVE']]:
   w,h=self.walk(self.start(),{'E09.C03':{'denis':'LISTEN','vera':'CREW'},'E09.C04':{'denis':inc,'vera':out}})
   self.assertEqual(w.status.get('denis')=='dead',inc=='RETURN' and out=='MOVE')
   self.assertEqual(w.status.get('asya')=='dead',out=='MOVE')
   self.assertEqual(w.actor['vera'],'vera')
 def test_old_release_only_adds_authorised_two_site_order(self):
  for release in (False,True):
   w,h=self.walk(self.start(**{'pap.release':release} ),{'E09.C01':{'denis':'D1','vera':'V1'}})
   s,before=h[2];self.assertEqual(s['id'],'E09.S03')
   self.assertEqual('TWO' in [x['id'] for x in options(s['decision'],before,'vera')],release)
   self.assertNotIn('TWO',[x['id'] for x in options(s['decision'],before,'denis')])
  w,h=self.walk(self.start(),{'E09.C03':{'denis':'HELP','vera':'CHECK'},'E09.C04':{'denis':'RETURN','vera':'MOVE'}});self.assertEqual(w.status['denis'],'wounded')
 def test_first_signal_authorisation_is_world_condition_not_menu_hint(self):
  for signal,inside in itertools.product((1,2,3),SEATS):
   out=SEATS[1-SEATS.index(inside)];w=self.start(signal=signal)
   w,h=self.walk(w,{'E09.C01':dict(denis='D1' if inside=='denis' else 'D2',vera='V1' if inside=='denis' else 'V2'),'E09.C02':{inside:'S'+str(signal),out:'READ'}})
   s,before=h[1];self.assertEqual(s['decision']['order'],inside+'First');self.assertEqual({x['id'] for x in options(s['decision'],before,inside)},{'S'+str(signal),'P','W'})
   self.assertTrue(w.flag['signal.recognised']);self.assertFalse(any('сигнал' in x['label'].lower() for x in options(s['decision'],before,out)))
 def test_asya_can_take_over_when_field_partner_unavailable(self):
  w=self.start();w.status['timur']='wounded'
  w,h=self.walk(w,{'E09.C03':{'denis':'HELP','vera':'CREW'},'E09.C04':{'denis':'RETURN','vera':'MOVE'}})
  self.assertEqual((w.flag['pump.asya'],w.status['denis'],w.actor['denis']),('safe','dead','asya'))
 def test_recovering_officer_really_directs_from_outside(self):
  for who in SEATS:
   w=self.start();w.status[who]='wounded';r,h=self.walk(w,{})
   self.assertEqual(r.flag['outside'],who);self.assertEqual(r.actor[who],who)
if __name__=='__main__':unittest.main()
