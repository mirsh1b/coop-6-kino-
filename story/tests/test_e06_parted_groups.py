"""E06.S02 has two authorized role views of one specifically staged alternate path."""
from pathlib import Path
import math,json,unittest,sys
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT),str(ROOT/'tools/art_units')]
from server.campaign import Campaign
from server.media import MediaAccess
from tools.qa.checkpoint_preflight import _prefix
from e04_balance import vector
from e04_reels import at
def load(path):return json.loads((ROOT/path).read_bytes())
class PartedGroups(unittest.TestCase):
 def test_both_earned_variants(self):
  c=Campaign.from_disk(ROOT);sc='E06.S02'
  for vera,meet,start in [('V1',True,1),('V2',False,3)]:
   plan=load('story/tests/routes/a.json');plan['E06.C01']={'denis':'D1','vera':vera};world,_,_=_prefix(c,plan,sc)
   self.assertIs(world['flags']['teams.meet'],meet)
   for idx,role in enumerate(('denis','vera')):
    access=MediaAccess(ROOT/'assets');access.begin(role,(sc,role))
    view=c.project(sc,role,world,{},lambda p:access.issue(role,p),lambda p:access.cache_key(role,p))
    shot=next(q for q in view['shots'] if not q.get('alternate') and q['atMs']==0);v=shot['visual']
    self.assertEqual((shot['id'],shot['durationMs']),('%s.P%02d'%(sc,start+idx),18000))
    token=v['clipUrl'].split('/')[-1];key=access.resolve(role,token)
    self.assertEqual(key.name,'ce06s02p%02d.json'%(start+idx));self.assertIsNone(access.resolve(('vera','denis')[idx],token))
    # No opposite-role paper or call-card models get added by the new angle.
    old=load('assets/visual/clips/ce06s02p%02d.json'%(1+idx));clip=json.loads(key.read_bytes());self.assertEqual(set(old['props']),set(clip['props']))
 def test_motion_cut_and_shared_blocking(self):
  roles=('older','archivist','porterc','porterd');views=[]
  for n in (1,2):
   base=load('assets/visual/clips/ce06s02p%02d.json'%n);c=load('assets/visual/clips/ce06s02p%02d.json'%(n+2));views.append(c);self.assertEqual(c['duration'],18)
   self.assertEqual(c['camera'][0],base['camera'][0]);self.assertEqual(c['camera'][-1],base['camera'][-1])
   for name in roles:
    node=c['actors'][name];old=base['actors'][name]
    for k in ('root','neck'):
     self.assertEqual(node[k][0],old[k][0]);self.assertEqual(node[k][-1],old[k][-1])
    for k in ('l','r'):
     self.assertEqual(node['feet'][k][0],old['feet'][k][0]);self.assertEqual(node['feet'][k][-1],old['feet'][k][-1])
   pt=lambda name,t:vector(c['actors'][name]['root'],t)[:2]
   self.assertGreater(pt('older',6.3)[0]-pt('porterc',6.3)[0],8)
   self.assertLess(pt('older',17)[0]-pt('porterc',17)[0],1)
   for j in range(165):
    t=j/10
    for target in ('adulta','asya','older'):
     self.assertGreater(math.dist(pt('archivist',t),pt(target,t)),.38,(t,target))
   for prop,name in [('wool_bundle_a','older'),('wool_bundle_b','archivist')]:
    for j in range(73):
     t=j/4;item=at(c['props'][prop]['transform'],t);self.assertLess(math.dist(pt(name,t),item[:2]),.31)
  self.assertEqual(views[0]['actors'],views[1]['actors']);self.assertNotEqual(views[0]['camera'],views[1]['camera'])
if __name__=='__main__':unittest.main()
