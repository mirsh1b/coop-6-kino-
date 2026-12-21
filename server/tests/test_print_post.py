"""E09 has two possible room assignments inside a single pre-existing shot ID."""
import copy, importlib.util, json, pathlib, sys, unittest
ROOT=pathlib.Path(__file__).resolve().parents[2]; sys.path[:0]=[str(ROOT),str(ROOT/'tools/qa')]
from checkpoint_preflight import _prefix
from server.campaign import Campaign
from server.inside_post import CUT_IDS, paths, requires_own_station
from server.rules import StoryError
p=ROOT/'tools/release/candidate.py';sp=importlib.util.spec_from_file_location('package_candidate',p);pack=importlib.util.module_from_spec(sp);sp.loader.exec_module(pack)

def make_cut(n):return {'clip':f'assets/visual/clips/e09_post_test_{n}.json','dressing':{'model':f'assets/visual/e09_post_test_{n}.glb'}}
class PrintPost(unittest.TestCase):
 def setUp(self):self.c=Campaign.from_disk(ROOT)
 def visit(self,reverse):
  recipe=json.loads((ROOT/'story/tests/routes/a.json').read_bytes())
  if reverse:
   recipe.update({'E09.C01':{'denis':'D2','vera':'V2'},'E09.C02':{'denis':'READ','vera':'S1'},'E09.C03':{'denis':'TWO','vera':'LISTEN'}})
  w,_,_=_prefix(self.c,recipe,'E09.S04');self.assertEqual(w['flags']['inside'],'vera' if reverse else 'denis');self.assertTrue(w['flags']['teams.double']);return w
 def test_both_real_seats_old_save_fallback_and_private_document(self):
  before=[self.visit(False),self.visit(True)]; legacy=copy.deepcopy(before[0]);legacy['flags'].pop('inside');cases=[*before,legacy];old={}
  for n in (5,6):
   sid='E09.S04.P%02d'%n;g=copy.deepcopy(self.c.visual[sid]);old[n]=g['performances']['A']['clip'];g['insideVeraCut']=make_cut(n)
   if n==5:g['portraits']=[{'visibility':'denis','node':'print_source_mount','photo':'assets/visual/portraits/press_record_original.webp','when':{'all':[{'eq':['flag.inside','vera']},{'eq':['flag.pap.release',True]}]}}]
   self.c.visual[sid]=g
  for idx,w in enumerate(cases):
   snapshot=copy.deepcopy(w)
   for n,role in [(5,'denis'),(6,'vera')]:
    requested=[];grant=lambda x:(requested.append(x) or f'/g/{len(requested)}');v=self.c.project('E09.S04',role,w,{},grant);sh=next(q for q in v['shots'] if q['id'].endswith('P%02d'%n));m=sh['visual'];src=lambda url:requested[int(url.rsplit('/',1)[1])-1];rev=idx==1
    self.assertEqual(src(m['clipUrl']),make_cut(n)['clip'] if rev else old[n]);self.assertEqual(src(m['dressing']['modelUrl']),make_cut(n)['dressing']['model'] if rev else self.c.visual[sh['id']]['dressing']['model']);self.assertNotIn(make_cut(11-n)['clip'],requested);self.assertEqual(bool(m.get('portraits')),role==('denis' if rev else 'vera'));self.assertNotIn('insideVeraCut',str(v));self.assertNotIn('e09_post_test_',str(v));self.assertEqual(w,snapshot)
 def test_collector_references_all_and_only_two_local_host_assets(self):
  for k in CUT_IDS:
   c=make_cut(5);row={'model':'assets/visual/e09_printworks.glb','clip':'assets/visual/clips/primary.json','insideVeraCut':c};want={row['model'],row['clip'],*paths(k,c)};self.assertEqual(pack.published_visual_media({'shots':{k:row}},[]),(want,set()));self.assertEqual(pack.published_visual_media({'shots':{}},[{'scenes':{'t':{'shots':[{'id':k,'visual':row}]}}}]),(want,set()))
 def test_unsupported_assignment_or_payload_rejected_by_host_and_package(self):
  good=make_cut(5);bad=[('E10.S01.P05',good),('E09.S04.P03',good),('E09.S04.P05',{**good,'portraits':[]}),('E09.S05.P10',{**good,'clip':'assets/visual/portraits/not-a-clip.webp'}),('E09.S04.P05',{**good,'dressing':{'model':'assets/visual/clips/x.json'}})]
  for k,c in bad:
   row={'model':'assets/visual/set.glb','insideVeraCut':c}
   with self.assertRaises(StoryError):self.c._print_post(row,k,{'flags':{}})
   with self.assertRaises(ValueError):pack.published_visual_media({'shots':{k:row}},[])
  d={'eq':['flag.inside','vera']};self.assertTrue(requires_own_station({'all':[d,{}]}));self.assertFalse(requires_own_station({'any':[d,{}]}));self.assertFalse(requires_own_station({'not':d}))
if __name__=='__main__':unittest.main()
