"""Finite two-cut allow-list, neutral fallback and candidate closure."""
from pathlib import Path
import json
import sys
import unittest

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from server.e08_wrap_exit import wrap_exit
from tools.release.candidate import published_visual_media


class ExitWrap(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.art=json.loads((ROOT/'art/units/E08.json').read_bytes())['shots']

    def test_only_a_finished_reachable_branch_and_exact_base_can_select_a_wrap(self):
        for sid in ('E08.S06.P07','E08.S06.P08'):
            v=self.art[sid]
            for flags in ({},{'med.late':'both'},{'med.late':False},{'med.late':None}):
                self.assertIs(wrap_exit(v,sid,{'flags':flags}),v)
            for bad in (dict(v,clip=v['clip']+'.unexpected'),dict(v,model='elsewhere'),dict(v,dressing={})):
                self.assertIs(wrap_exit(bad,sid,{'flags':{'med.late':'denis'}}),bad)
            for other in ('E08.S06.P01','E08.S07.P07',None):
                self.assertIs(wrap_exit(v,other,{'flags':{'med.late':'vera'}}),v)

    def test_package_collects_actual_tail_grants_without_shipping_blocked_alternatives(self):
        for sid in ('E08.S06.P07','E08.S06.P08'):
            v=self.art[sid]
            refs,_=published_visual_media({'shots':{sid:v}},[])
            grants=[wrap_exit(v,sid,{'flags':{'med.late':p}}) for p in ('denis','vera')]
            clips={g['clip'] for g in grants}
            self.assertEqual({p for p in refs if '/e08_exit_wrap_' in p},clips)
            for g in grants:
                for p in (g['clip'],g['dressing']['model']):
                    self.assertIn(p,refs)
                    self.assertTrue((ROOT/p).is_file())
