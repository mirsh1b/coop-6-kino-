import hashlib,importlib.util,json,pathlib,tempfile,unittest
P=pathlib.Path(__file__).resolve().parents[2];s=importlib.util.spec_from_file_location('rr',P/'tools/release/readiness.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);R='a'*40
class ActualPerViewEvidence(unittest.TestCase):
 def test_both_perspectives_of_each_discovered_node_required(self):
  with tempfile.TemporaryDirectory() as loc:
   d=pathlib.Path(loc);(d/'ROUTE_COVERAGE.json').write_text(json.dumps(dict(sourceRevision=R,observedUniqueRoleProjections=2,observedSceneCount=1,authoredSceneCount=1)))
   f=d/'ROUTE_VIEWS.tsv';f.write_text('scene\tviewFingerprint\tseat\tmissingReferenceCount\n'+'\n'.join('E01.S02A\t'+'1'*20+'\t'+role+'\t0' for role in ('denis','vera'))+'\n');blocked=set();keys=m.witnessed_rows(d,R,blocked);self.assertEqual(len(keys),2);self.assertEqual(blocked,set())
   self.assertEqual(m.witnessed_rows(d,'b'*40,blocked),set());self.assertIn('current_two_role_witness_inventory_missing',blocked)
 def test_technical_files_cannot_equal_hearing_or_second_reviewer(self):
  with tempfile.TemporaryDirectory() as loc:
   d=pathlib.Path(loc);key=('E01.S01','W'+'1'*20,'vera',R);entry={'row':list(key),'reviewers':['M2','M2'],'normalSpeedMotion':True,'perceptuallyHeardOwnMix':False}
   for field,ext in [('video','mkv'),('gameMix','webm')]:
    p=d/(field+'.'+ext);p.write_bytes(b'unit test only');entry[field]={'file':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
   blocked=set();m.observed_views({'viewChecks':[entry]},R,{key},d,blocked);self.assertEqual(blocked,{'view_missing_two_independent_reviewers','view_not_seen_and_heard'})
   blocked=set();entry['reviewers']=['U','M2'];entry['perceptuallyHeardOwnMix']=True;entry['video']['sha256']='f'*64;m.observed_views({'viewChecks':[entry]},R,{key,('E01.S01','W'+'1'*20,'denis',R)},d,blocked);self.assertEqual(blocked,{'per_view_evidence_incomplete','view_recordings_not_verified'})
 def test_only_the_numerical_diagnostic_is_exempt(self):
  for i,yes in [('Q001',True),('W001',True),('N001',False)]:self.assertEqual(m.blocking_issue({'issue':i,'releaseGate':'diagnostic','state':'открыт'}),yes)
