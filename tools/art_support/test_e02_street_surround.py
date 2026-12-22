"""World-space/role regressions for the fixed E02.S03 street departure."""
import json, subprocess, sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/art_support'))
from e02_street_surround import unpack, SURROUND


class DepartureSurround(unittest.TestCase):
    def test_existing_city_keeps_its_physical_scale_in_both_private_views(self):
        base=ROOT/'assets/visual'; city, tail=unpack(base/'e02_s01_city_context.glb')
        self.assertEqual({q['name'] for q in city['images']},{'road','render','roof','brick'})
        city_names=[n['name'] for n in city['nodes']]
        for suffix in 'dv':
            doc,payload=unpack(base/f'e02_s03_street_{suffix}.glb');n=len(city_names)
            self.assertEqual([x['name'] for x in doc['nodes'][-n:]],city_names)
            for i,(after,before) in enumerate(zip(doc['nodes'][-n:],city['nodes'])):
                self.assertEqual(set(after),{'name','mesh'})  # same origin, no transform or scale
                p=doc['meshes'][after['mesh']]['primitives']; src=city['meshes'][before['mesh']]['primitives']
                self.assertEqual(len(p),len(src))
                for a,b in zip(p,src):
                    for field in ('POSITION','NORMAL','TEXCOORD_0'):
                        if field in b['attributes']:
                            orig=city['accessors'][b['attributes'][field]];now=doc['accessors'][a['attributes'][field]]
                            self.assertEqual([orig.get(k) for k in ('count','min','max')],[now.get(k) for k in ('count','min','max')])
            self.assertTrue(payload.endswith(tail))  # every position, normal, UV, embedded map
            names={q['name'] for q in doc['nodes']};self.assertTrue(SURROUND<=names)
            self.assertEqual('street_red_echo' in names,suffix=='v')
            self.assertNotIn('sq_map',names);self.assertNotIn('sq_arrow',names)

    def test_reported_camera_stamp_is_grounded(self):
        # Do not interpret uncovered positive sky as a missing physical horizon.
        cmd=['node','tools/art/probe_location_coverage.mjs','.', '--id','E02.S03.P02',
             '--dense','--step','.25','--marks','1.313,12.413,18.645','--samples','0']
        res=json.loads(subprocess.check_output(cmd,cwd=ROOT))['results'][0]
        self.assertEqual(res['rays'],6160)
        self.assertEqual([x['horizon'] for x in res['marked']],[0,0,0])
        # One ray currently looks between legitimate buildings at +4.75; do not
        # fill the street with a wall for the sake of a synthetic perfect score.
        self.assertLessEqual(res['horizonDown'],1)


if __name__=='__main__':unittest.main()
