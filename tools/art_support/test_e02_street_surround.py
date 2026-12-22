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
            names=[x['name'] for x in doc['nodes']];start=names.index(city_names[0])
            self.assertTrue(all(names.count(k)==1 for k in city_names))
            self.assertEqual(names[start:start+n],city_names)
            for i,(after,before) in enumerate(zip(doc['nodes'][start:start+n],city['nodes'])):
                self.assertEqual(set(after),{'name','mesh'})  # same origin, no transform or scale
                p=doc['meshes'][after['mesh']]['primitives']; src=city['meshes'][before['mesh']]['primitives']
                self.assertEqual(len(p),len(src))
                for a,b in zip(p,src):
                    for field in ('POSITION','NORMAL','TEXCOORD_0'):
                        if field in b['attributes']:
                            orig=city['accessors'][b['attributes'][field]];now=doc['accessors'][a['attributes'][field]]
                            self.assertEqual([orig.get(k) for k in ('count','min','max')],[now.get(k) for k in ('count','min','max')])
            # This verified block may be followed by local geometry. Locate it by an
            # actual matched accessor and verify the whole original city byte for byte.
            p=city['meshes'][city['nodes'][0]['mesh']]['primitives'][0]['indices'];q=doc['meshes'][doc['nodes'][start]['mesh']]['primitives'][0]['indices']
            ref=city['bufferViews'][city['accessors'][p]['bufferView']];now=doc['bufferViews'][doc['accessors'][q]['bufferView']]
            off=now.get('byteOffset',0)-ref.get('byteOffset',0)
            self.assertGreaterEqual(off,0);self.assertEqual(payload[off:off+len(tail)],tail)
            copies=[i for i in doc['images'] if i['name'] in {x['name'] for x in city['images']}]
            self.assertEqual(len(copies),len(city['images']))
            for original,copy in zip(city['images'],copies):
                self.assertEqual(original['name'],copy['name'])
                a=city['bufferViews'][original['bufferView']];b=doc['bufferViews'][copy['bufferView']]
                self.assertEqual((b.get('byteOffset',0)-off,b['byteLength']),(a.get('byteOffset',0),a['byteLength']))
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
