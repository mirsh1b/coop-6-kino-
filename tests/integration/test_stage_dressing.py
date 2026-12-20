import json,struct,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'tools/qa'))
from stage_contract import Analyzer
class StageLayer(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.r=Path(self.tmp.name);self.dir=self.r/'assets/visual';self.dir.mkdir(parents=True)
  def fixture(name,nodes,scene=None):
   d={'asset':{'version':'2.0'},'nodes':nodes}
   if scene is not None:d.update(scenes=[{'nodes':scene}],scene=0)
   j=json.dumps(d).encode();j+=b' '*(-len(j)%4);(self.dir/name).write_bytes(struct.pack('<4sIIII',b'glTF',2,20+len(j),len(j),0x4e4f534a)+j)
  fixture('floor.glb',[{'name':'floor'},{'name':'unused-foreign'}],[0])
  fixture('good.glb',[{'name':'mark'},{'name':'unused-foreign'}],[0,1]);fixture('unused.glb',[{'name':'else'}]);fixture('bad.glb',[{'name':'floor'},{'name':'mark'}])
  (self.dir/'clip.json').write_text(json.dumps({'clock':'shot','duration':1,'actors':{},'props':{'mark':{'visible':[[0,1]]}}}))
  self.audit=Analyzer(self.r)
 def shot(self,name,clip=True):
  p=lambda s:{'path':'assets/visual/'+s}
  v={'modelUrl':p('floor.glb'),'dressing':{'modelUrl':p(name)},'cast':[]}
  if clip:v['clipUrl']=p('clip.json')
  return dict(kind='stage',id='test',atMs=0,durationMs=1000,visual=v)
 def test_only_the_granted_set_is_combined_and_cache_isolated(self):
  for seat,name in [('denis','good.glb'),('vera','unused.glb')]:self.audit.observe('','part',seat,{'shots':[self.shot(name)]})
  r=self.audit.report();self.assertEqual(r['uniqueGrantedClipConfigurations'],2);self.assertEqual(r['hardFindings'],[('part','vera','test','','full','propMissingOrAmbiguous','mark',0)]);self.assertNotIn('unused-foreign',str(r))
 def test_actual_name_conflict_fails_even_without_a_motion_clip(self):
  self.audit.observe('','part','denis',{'shots':[self.shot('bad.glb',False)]})
  r=self.audit.report();self.assertEqual(r['hardFindings'],[('part','denis','test','','full','dressingNodeConflict',1)]);self.assertNotIn('bad.glb',str(r))
