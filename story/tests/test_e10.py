import os,itertools,unittest,re
from route_oracle import *
def both(d,v):return {'denis':d,'vera':v}
A={'E10.C02':both('D2','V1'),'E10.C04':both('D2','V1')}
B={'E03.C03':both('D1','V2'),'E08.C02':both('D3','V2'),'E10.C04':both('D2','V2')}
C={'E01.C04':both('D2','V2'),'E04.C02':both('D2','V2'),'E06.C02':both('D2','V1'),'E08.C03':both('D2','V2')}
D={**B,**C,'E06.C03':both('D2','V2'),'E09.C01':both('D2','V2'),'E09.C03':both('CREW','LISTEN'),'E09.C04':both('MOVE','RETURN'),'E10.C04':both('D3','V3')}
class Final(unittest.TestCase):
 def setUp(self):self.m,self.s=load()
 def test_full_frontier_routes(self):
  for key,r,count in [('A',A,0),('B',B,1),('C',C,2),('D',D,4)]:
   t=[];guests=set();seen=set()
   def view(s,w):
    t.append(s)
    for seat in SEATS:
     active_timeline(s,w,seat)
     for c in s['cues']:
      if 'lineId' not in c or not visible(c,w,seat):continue
      if not c.get('archive'):self.assertNotEqual(w.status.get(c['speaker']),'dead',c['id'])
      elif c['speaker'] in SEATS and c['lineId'].startswith('E01'):self.assertIn((c['lineId'],seat),seen,(s['id'],c['lineId']))
      seen.add((c['lineId'],seat))
      if re.fullmatch(r'g\d{2}',c['speaker']):guests.add(c['speaker'])
   w,h=play(r,snapshot=view)
   self.assertEqual(w.flag['ending'],key);self.assertEqual(w.flag['family']=='home',count==0)
   self.assertEqual(sum(w.status.get(k)=='dead' for k in ('anton','nina','timur','asya')),count)
   self.assertEqual(sum(s['durationMs'] for s in t),2400000)
   self.assertEqual(len([s for s in t if 'decision'in s and not s['decision'].get('parentKey')]),40)
   self.assertEqual(len(guests),15);self.assertEqual(guests,{f'g{i:02}' for i in range(1,16)})
   actual=sum(ranges_ms(s.get('edit',{}).get('participation',{}).get('g02',[])) for s in t);self.assertEqual(actual,840000)
   action=sum(ranges_ms(s['edit']['action']) for s in t)+15000*sum(bool('decision' in s and s['edit']['decisionAction'] and not s['decision'].get('parentKey')) for s in t)
   self.assertTrue(.70<action/3000000<.8,(key,action))
   self.assertEqual(sum(s['durationMs'] for s in t if s['chapter']=='E10'),240000)
   self.assertEqual(h[-1],'E10.S08')
 def test_family_variants_no_posthumous_speech(self):
  for kin in ('home','denis','vera','anton','nina','timur','asya'):
   for selected in (both('D1','V3'),both('D2','V4'),both('D3','V1'),both('D4','V2'),both('D3','V4')):
    w=World(flag={'zolo.clip':'lens','court.heard':True})
    if kin!='home':w.status[kin]='dead'
    if kin in SEATS:w.actor[kin]='lida'
    def snap(s,v):
     if s['id']=='E10.S04':
      for seat in SEATS:
       cues=[c for c in s['cues'] if 'lineId' in c and visible(c,v,seat)]
       self.assertFalse(any(c['speaker']==kin for c in cues));self.assertEqual(sum(c['speaker'].startswith('kin_') for c in cues),2)
       self.assertEqual(len([c for c in cues if 25000<=c['atMs']<33000]),1)
    w,h=play({'E10.C03':selected},'E10.S01',w,snapshot=snap);self.assertEqual(w.flag['family'],kin)
 def test_approval_double_consent_and_no_inverse_archive(self):
  for z,allowed in [('cell','E01.L020'),('lens','E01.L021'),('correction','E01.L022')]:
   for k in (False,True):
    w=World(flag={'zolo.clip':z,'bond.mutual':k,'ending':'A'})
    for seat in SEATS:
     ep=self.s['E10.S02'];arch=[q for q in ep['cues'] if q.get('archive') and visible(q,w,seat)]
     self.assertEqual([q['lineId'] for q in arch],[allowed]);p=active_timeline(self.s['E10.S07'],w,seat)
     self.assertEqual(p,[(0,20000,'E10.PR.'+('M' if k else 'P')+'A')])
 def test_every_early_world_preserves_both_seats(self):
  # Stronger than sampling: the only two state mutation primitives are checked in every authored rule/outcome.
  for s in self.s.values():
   if s['chapter']>='E09':continue
   for op in s.get('rules',[])+s.get('outcomes',[]):
    e=op['effects'];self.assertFalse(any(e.get('status',{}).get(x)=='dead' for x in SEATS));self.assertFalse(set(e.get('assign',{}))&set(SEATS))
 def test_personal_pages_and_current_actor_only(self):
  for seat in SEATS:
   w=World(flag={'private.'+seat+'.job':'done'});w.actor[seat]='lida';w.status[seat]='dead'
   s=self.s['E10.S01'];opts=options(s['decision'],w,seat);self.assertNotIn(seat[0].upper()+'3',[o['id'] for o in opts])
   sh=[x for x in self.s['E10.S08']['shots'] if visible(x,w,seat)]
   self.assertEqual([x['insert']['page'] for x in sh],['personal','team','merit','after'])
   self.assertTrue(all(x['frame']=='credits' for x in sh))
if __name__=='__main__':unittest.main()
