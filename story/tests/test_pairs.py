import os,itertools,unittest,json,re
from route_oracle import *
from make_routes import recipes,DIR
def facts(route):
 marks={}
 def snap(s,w):
  if s['id']=='E09.S03':marks['two']='TWO' in [o['id'] for o in options(s['decision'],w,w.flag['outside'])]
  if s['id']=='E10.S01':
   marks['reserve']=w.flag.get('reserve.verified',False)
   marks['working']=[p['variant'] for p in s['shots'] if p.get('atMs')==26000 and visible(p,w,'denis')]
  if s['id']=='E10.S02':marks['deployment']=[p['variant'] for p in s['shots'] if p['atMs']==0 and visible(p,w,'vera')]
 w,h=play(route,snapshot=snap);return w,marks
class Pairs(unittest.TestCase):
 def setUp(self):self.r=recipes()
 def test_all_recipes_on_disk_match_actual_canonical_choices(self):
  self.assertEqual(len(self.r),17)
  for k,r in self.r.items():
   self.assertEqual(json.loads((DIR/(k+'.json')).read_text()),r)
   w,h=play(r);self.assertEqual(w.choices,r);self.assertEqual(h[-1],'E10.S08')
 def test_each_of_five_single_input_changes_controls_a_late_material_branch(self):
  for key in ('k1','k2','k3','k4','k5'):
   r1,r2=self.r[key+'a'],self.r[key+'b']
   self.assertEqual(set(r1),set(r2));delta=[(k,s) for k in r1 for s in SEATS if r1[k][s]!=r2[k][s]];self.assertEqual(len(delta),1,(key,delta))
   (a,x),(b,y)=facts(r1),facts(r2)
   if key=='k1':self.assertEqual((a.flag['ramp.result'],b.flag['ramp.result']),('safe','loss'))
   if key=='k2':self.assertEqual((x['two'],y['two']),(True,False));self.assertNotEqual(x['working'],y['working'])
   if key=='k3':self.assertEqual((a.flag['dark.nina'],b.flag['dark.nina']),('safe','loss'))
   if key=='k4':self.assertEqual((a.flag['dark.timur'],b.flag['dark.timur']),('wound','loss'))
   if key=='k5':self.assertEqual((x['reserve'],y['reserve']),(True,False));self.assertEqual((x['deployment'],y['deployment']),(['R'],['P']))
 def test_all_three_actual_replacements_have_four_joint_decisions(self):
  for k,acting in [('h1','timur'),('h2','asya'),('h3','lida')]:
   moves=[]
   def snap(s,w):
    if s.get('decision') and w.actor['denis']!= 'denis':
     opts=options(s['decision'],w,'denis');self.assertGreaterEqual(len(opts),2);moves.append(s['decision']['key'])
   w,h=play(self.r[k],snapshot=snap);self.assertEqual(w.actor['denis'],acting);self.assertEqual(moves,[f'E10.C{i:02}' for i in range(1,5)])
 def test_routes_have_no_cycle_or_earlier_jump(self):
  m,sc=load();visiting=set();done=set()
  def visit(k):
   self.assertNotIn(k,visiting)
   if k in done:return
   visiting.add(k)
   for e in sc[k]['outcomes']:
    n=e.get('next')
    if n: self.assertGreaterEqual(sc[n]['chapter'],sc[k]['chapter']);visit(n)
   visiting.remove(k);done.add(k)
  visit(m['start']);self.assertEqual(done,set(sc))
if __name__=='__main__':unittest.main()
