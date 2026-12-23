"""Both lawful entries: the enamel appears on Vera's own shot, never on Denis's.
The test exercises the film projection (not a mock asset catalogue)."""
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT / 'tools' / 'qa'))
from checkpoint_preflight import _prefix
from server.campaign import Campaign

class PavementReveal(unittest.TestCase):
    def test_scoped_tile_on_both_ordinary_outcomes(self):
        campaign = Campaign.from_disk(ROOT)
        route = json.loads((ROOT / 'story/tests/routes/a.json').read_bytes())
        tile = 'assets/visual/e04_way_tile.glb'
        self.assertTrue((ROOT / tile).is_file())
        for match, expected in ((True, 'E04.S02.P06'), (False, 'E04.S02.P10')):
            route['E04.C01'] = {'denis':'D1' if match else 'D2','vera':'V1' if match else 'V2'}
            world, _, _ = _prefix(campaign, route, 'E04.S02', extended_cut=True)
            self.assertIs(world['flags']['stop.match'], match)
            for role in ('denis','vera'):
                with self.subTest(role=role, match=match):
                    paths=[]
                    def grant(path):
                        paths.append(path)
                        return 'media-'+str(len(paths)-1)
                    scene=campaign.project('E04.S02', role, world, {}, grant)
                    seen=[
                        s['id'] for s in scene['shots'] if s.get('visual',{}).get('dressing')
                        and paths[int(s['visual']['dressing']['modelUrl'][6:])]==tile]
                    self.assertEqual(seen, [expected] if role=='vera' else [])
                    self.assertEqual(paths.count(tile), int(role=='vera'))
                    self.assertNotIn(tile,json.dumps(scene))
if __name__=='__main__':unittest.main()
