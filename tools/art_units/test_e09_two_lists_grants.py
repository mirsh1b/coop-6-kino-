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
        self.w=self.history('a');self.assertEqual(self.w['flags']['inside'],'denis')
    def history(self,recipe):
        w=initial_world();routes=json.loads((HERE/f'story/tests/routes/{recipe}.json').read_text());q=self.camp.start;clock=0
        while q and q!='E09.S03':
            w['visited'].append(q);sc=self.camp.scenes[q];d=sc.get('decision');ans=routes[d['key']] if d else {};old=dict(w['actors'])
            nxt=self.camp.transition(q,w,ans);clock+=sc['durationMs']
            if d:w['history'][d['key']]=dict(scene=q,answers=ans,actors=old,next=nxt,atMs=clock)
            q=nxt
        self.assertEqual(q,'E09.S03');return w
    def test_exact_ordinary(self):
        for who,cuts in [('denis',['01','05','09']),('vera',['02','06','10'])]:
            p=self.camp.project('E09.S03',who,self.w,{},self.ticket)['shots'];self.assertEqual([x['id'][-2:] for x in p],cuts)
            self.assertEqual(sum(x['durationMs'] for x in p),50000)
            self.assertTrue(all(x['visual']['dressing']['modelUrl']['path'].endswith('e09_two_lists_'+who[0]+'.glb') for x in p))
            self.assertTrue(all(not x['visual'].get('portraits') for x in p) if who=='denis' else all(x['visual'].get('portraits') for x in p))
    def test_inverted_real_history_owns_exchanged_post_not_the_other_picture(self):
        w=self.history('d');self.assertEqual((w['flags']['inside'],w['flags']['outside']),('vera','denis'));self.assertNotEqual(w['flags']['crew17'],'ally')
        for who,cuts,zone in [('denis',['03','07','11'],'v'),('vera',['04','08','12'],'d')]:
            shots=self.camp.project('E09.S03',who,w,{},self.ticket)['shots'];self.assertEqual([x['id'][-2:] for x in shots],cuts);self.assertEqual(sum(x['durationMs'] for x in shots),50000)
            for x in shots:
                v=x['visual'];self.assertEqual(v['variant'],'IV');self.assertTrue(v['dressing']['modelUrl']['path'].endswith('e09_two_lists_'+zone+'.glb'));self.assertEqual(v['clipUrl']['path'],f"assets/visual/clips/e09_relay_iv_{x['id'][-2:]}.json")
                self.assertEqual(bool(v.get('portraits')),who=='denis')
                if who=='denis':self.assertEqual(len(v['portraits']),1)
                actor={a['role']:a for a in v['cast']};self.assertNotIn('marina',actor);self.assertNotIn('gleb',actor)
                self.assertTrue(actor['vera']['modelUrl']['path'].endswith('/actor02.glb'));self.assertTrue(actor['denis']['modelUrl']['path'].endswith('/actor01.glb'))
    def test_inner_holds_and_outer_pages_do_not_exchange_during_audio_cue(self):
        w=self.history('d');w['status']['asya']='wounded'
        for who,opposite in [('denis','p09_inner_device'),('vera','p09_outside_sheet')]:
            shots=self.camp.project('E09.S03',who,w,{},self.ticket)['shots']
            for shot in shots:
                v=shot['visual'];self.assertNotIn('asya',[r['role'] for r in v['cast']]);clip=json.loads((HERE/v['clipUrl']['path']).read_bytes());self.assertNotIn(opposite,clip['props'])
                if who=='denis':
                    lane=clip['props']['p09_outside_sheet']['transform'];self.assertEqual(lane[0][1:],lane[-1][1:]);self.assertEqual(lane[0][1:4],[4.65,-.335,.9848])
    def test_injured_field_seat_keeps_camera_and_radio_without_a_phantom_body(self):
        w=self.history('d');w['status']['denis']='wounded'
        for who in ('denis','vera'):
            q=self.camp.project('E09.S03',who,w,{},self.ticket)
            for shot in q['shots']:
                v=shot['visual'];self.assertNotIn('denis',[a['role'] for a in v['cast']]);self.assertIn('archivist',[a['role'] for a in v['cast']])
                if who=='denis':
                    c=json.loads((HERE/v['clipUrl']['path']).read_bytes());self.assertNotIn('r',c['actors']['denis'].get('hands',{}));self.assertIn('l',c['actors']['archivist']['hands'])
            self.assertTrue(any(x.get('speaker')=='denis' and x['bus']=='radio' for x in q['cues']))
if __name__=='__main__':unittest.main()
