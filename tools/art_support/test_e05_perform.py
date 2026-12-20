"""Directed screens, scopes, physical surfaces, continuity. Not a cutscene playthrough."""
import json,sys,unittest,copy
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'tools/art_support'))
from e05_perform import produce,lookup,ROOT,D,V,L,M,Z,PIV
from server.campaign import Campaign
from server.rules import initial_world
from tools.art_support.test_e05_reading import glb

class FirstHallScene(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows,cls.clips=produce(6);cls.files=json.loads((ROOT/'art/units/E05.json').read_text())['shots'];cls.geom=glb(ROOT/'assets/visual/e05_reading.glb')
    def test_published_bytes_and_all_real_actors_and_controls(self):
        names={n['name'] for n in self.geom['nodes']}
        self.assertEqual(len(self.rows),8)
        for sid,row in self.rows.items():
            self.assertEqual(row,self.files[sid]);clip=self.clips[row['clip']];self.assertEqual(json.loads((ROOT/row['clip']).read_text()),clip)
            self.assertEqual(set(clip['actors']),{p['role'] for p in row['cast']});self.assertTrue(all((ROOT/p['model']).is_file() for p in row['cast']))
            self.assertTrue(set(clip['props'])<=names);self.assertGreaterEqual(len(clip['camera']),4)
            self.assertEqual(clip['duration'],clip['camera'][-1][0]);self.assertEqual(clip['clock'],'shot')
    def test_private_shot_does_not_encode_other_performance(self):
        base=json.loads((ROOT/'shared/example.json').read_text());sid=base['start'];sh=base['scenes'][sid]['shots'];sample=sh[0]
        base['scenes'][sid]['shots']=[dict(sample,id=k,atMs=t,durationMs=ms,visibility=role) for k,(t,ms,role) in zip(self.rows,[(t,ms,r) for t,ms in ((0,12000),(12000,12000),(24000,14000),(38000,22000)) for r in (D,V)])]
        camp=Campaign(base,visual={'schema':1,'shots':self.rows});private={}
        for seat,ok,no in ((D,M,Z),(V,Z,M)):
            scene=camp.project(sid,seat,initial_world(),{},lambda p:p)
            self.assertEqual(len(scene['shots']),4);private[seat]=p=scene['shots'][2];self.assertEqual(p['atMs'],24000);self.assertEqual({q['role'] for q in p['visual']['cast']},{seat,ok})
            clip=self.clips[p['visual']['clipUrl']];self.assertNotIn(no,clip['actors']);self.assertNotIn(no,json.dumps(clip))
            self.assertEqual(clip['props']['wool_coat' if seat==D else 'blue_thread'],{'visible':[[0.0,0],[14.,0]]})
        self.assertNotEqual(private[D]['visual']['clipUrl'],private[V]['visual']['clipUrl'])
    def test_objects_and_people_do_not_jump_across_cuts(self):
        for seat in (1,2):
            cuts=[self.clips[self.rows[f'E05.S06.P{n:02}']['clip']] for n in range(seat,9,2)]
            for a,b in zip(cuts,cuts[1:]):
                for role in a['actors'].keys()&b['actors'].keys():
                    for group in ('root','neck','spine','drop'):
                        if group not in a['actors'][role] or group not in b['actors'][role]:continue
                        at,bt=a['actors'][role][group][-1][1:],b['actors'][role][group][0][1:]
                        self.assertTrue(all(abs(x-y)<1e-4 or group=='root' and abs(abs(x-y)-360)<1e-4 for x,y in zip(at,bt)),msg=(role,group))
                for prop in a['props'].keys()&b['props'].keys():
                    if 'transform' in a['props'][prop] and 'transform' in b['props'][prop]:self.assertEqual(a['props'][prop]['transform'][-1][1:],b['props'][prop]['transform'][0][1:])
        c=self.clips[self.rows['E05.S06.P07']['clip']]
        self.assertEqual(c['props']['tea_cup']['holdChain'][0]['actor'],D)
        end=lookup(c['props']['tea_cup']['transform'],22);self.assertEqual([round(x+y,3) for x,y in zip(PIV['tea_cup'],end[:3])],[4.22,.13,1.063])
        self.assertTrue(all(len(v)<=192 for item in c['actors'].values() for v in item['feet'].values()))
if __name__=='__main__':unittest.main()
