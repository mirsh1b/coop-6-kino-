"""Replays real legal branch, checks actual posed production meshes, not a QA pass on art."""
import json,shutil,subprocess,tempfile,unittest
from pathlib import Path
from tools.qa.hand_pose_inputs import ROOT,collect
class HandScreenTest(unittest.TestCase):
 def test_alternate_openings_are_independently_reachable(self):
    r=collect(ROOT,['a','opening-b','opening-c','opening-d'])
    self.assertTrue({'E01.S02A','E01.S02B','E01.S02C','E01.S02D'}.issubset(r['scenes']))
    for sid in ('E01.S02A','E01.S02B','E01.S02C','E01.S02D'):
        self.assertEqual({'denis','vera'},{x['seat']for x in r['rows']if x['scene']==sid})
 @unittest.skipUnless(shutil.which('node'),'Node needed to load production Three.js')
 def test_real_both_poses_and_camera_clocks(self):
    r=collect(ROOT,['b']);r['rows']=[s for s in r['rows']if s['scene']=='E10.S07'];self.assertEqual(len(r['rows']),2)
    with tempfile.TemporaryDirectory()as d:
        i,o=Path(d)/'in.json',Path(d)/'out.json';i.write_text(json.dumps(r))
        subprocess.run(['node',str(ROOT/'tools/qa/hand_pose_scan.mjs'),str(i),str(o),'--step=3'],capture_output=True,check=True)
        a=json.loads(o.read_text());self.assertEqual(a['errors'],[]);self.assertEqual(a['sceneIds'],['E10.S07']);self.assertEqual(a['seatShots'],2)
        for h in a['shots']:
            self.assertGreater(h['visibleActorFrames'],10);self.assertGreater(h['peaks']['elbowFlexDeg']['value'],15)
            self.assertTrue(all(0<=v['localMs']<20000 for v in h['peaks'].values()))
        self.assertIn('assets/visual/actor01.glb',a['sourceHashes'])
if __name__=='__main__':unittest.main()
