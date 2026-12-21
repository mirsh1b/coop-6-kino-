"""E08.S01 role-local projection and independent chronological strips. No runtime edits."""
from pathlib import Path
import json
import sys
import unittest
HERE=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(HERE/'tools/qa'))
sys.path.insert(0,str(HERE))
from reachable_views import material_grant
from server.campaign import Campaign
from server.rules import initial_world
class Court(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.camp=Campaign.from_disk(HERE);cls.grant=staticmethod(material_grant(HERE))
    def test_explicit_cameras(self):
        for who,own in [('denis',['01','03']),('vera',['02','04'])]:
            w=initial_world()
            for condition,n in [('healthy',own+['90']),('wounded',own),('dead',own)]:
                w['status']['asya']=condition
                out=self.camp.project('E08.S01',who,w,{},self.grant)
                p={q['id'][-2:]:q for q in out['shots']}
                self.assertEqual(list(p),n)
                self.assertEqual(sum(p[i]['durationMs'] for i in own),35000)
                for k,v in p.items():
                    d=v['visual']['dressing']['modelUrl']
                    self.assertIn('e08_court_reels_'+('x' if k=='90' else who[0])+'.glb',d['path'])
                    self.assertEqual('asya' in {a['role'] for a in v['visual']['cast']},condition=='healthy')
    def test_supported_character_statuses_at_entry(self):
        # Mature authored routes are witnessed; missing declarations in synthetic
        # prefix-only recipes do not claim a concrete character assignment.
        witnessed=0
        for f in (HERE/'story/tests/routes').glob('*.json'):
            if f.stem.startswith('r'):continue
            route=json.loads(f.read_text());w=initial_world();s=self.camp.start;clock=0
            while s:
                if s=='E08.S01':
                    self.assertEqual([w['status'][v] for v in ('nina','timur','asya')],['healthy']*3);witnessed+=1;break
                w['visited'].append(s);q=self.camp.scenes[s];dec=q.get('decision');d=route.get(dec['key'],{}) if dec else {};old=dict(w['actors'])
                if dec and not d:break
                target=self.camp.transition(s,w,d);clock+=q['durationMs']
                if dec:w['history'][dec['key']]={'scene':s,'answers':d,'actors':old,'next':target,'atMs':clock}
                s=target
        self.assertGreater(witnessed,0)
if __name__=='__main__':unittest.main()
