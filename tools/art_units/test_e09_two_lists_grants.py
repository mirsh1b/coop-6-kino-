"""Audit actual ordinary E09 choices, both role capabilities, and alternate branch fallback."""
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
class TwoLists(unittest.TestCase):
    def setUp(self):
        self.camp=Campaign.from_disk(HERE);self.ticket=material_grant(HERE)
        w=initial_world();routes=json.loads((HERE/'story/tests/routes/a.json').read_text());q=self.camp.start;clock=0
        while q and q!='E09.S03':
            w['visited'].append(q);sc=self.camp.scenes[q];d=sc.get('decision');ans=routes[d['key']] if d else {};old=dict(w['actors'])
            nxt=self.camp.transition(q,w,ans);clock+=sc['durationMs']
            if d:w['history'][d['key']]=dict(scene=q,answers=ans,actors=old,next=nxt,atMs=clock)
            q=nxt
        self.assertEqual(q,'E09.S03');self.assertEqual(w['flags']['inside'],'denis');self.w=w
    def test_exact_ordinary(self):
        for who,cuts in [('denis',['01','05','09']),('vera',['02','06','10'])]:
            p=self.camp.project('E09.S03',who,self.w,{},self.ticket)['shots'];self.assertEqual([x['id'][-2:] for x in p],cuts)
            self.assertEqual(sum(x['durationMs'] for x in p),50000)
            self.assertTrue(all(x['visual']['dressing']['modelUrl']['path'].endswith('e09_two_lists_'+who[0]+'.glb') for x in p))
            self.assertTrue(all(not x['visual'].get('portraits') for x in p) if who=='denis' else all(x['visual'].get('portraits') for x in p))
    def test_inverted_does_not_get_either_lists_file(self):
        self.w['flags']['inside']='vera'
        for who,cuts in [('denis',['03','07','11']),('vera',['04','08','12'])]:
            p=self.camp.project('E09.S03',who,self.w,{},self.ticket)['shots'];self.assertEqual([x['id'][-2:] for x in p],cuts)
            self.assertNotIn('e09_two_lists_',str(p))
if __name__=='__main__':unittest.main()
