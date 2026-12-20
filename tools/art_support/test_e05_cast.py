"""Structural and rig checks; separate from actual two-client picture/sound review."""
import json,struct,unittest
from pathlib import Path
from tools.art.test_meshes import unpack
ROOT=Path(__file__).resolve().parents[2]

class ReadingCast(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.roles=json.loads((ROOT/'art/support/e05_cast.json').read_text())['people']
    def test_three_distinct_original_figures(self):
        names={'hall_lev':('binders_apron','bridge','reading_frames_1','reading_temple_-1','apron_pocket','webbing1'),
               'hall_zoya':('tucked_bun','wrapped_cowl','tapered_scarf','hairpin_7','enamel_brooch'),
               'hall_miron':('fisherman_cap','knit_rib_31','work_pocket_1','pocket_flap_-1','pocket_snap_1')}
        self.assertEqual(self.roles.keys(),names.keys())
        self.assertEqual(len({r['source'] for r in self.roles.values()}),3)
        fingerprints=set()
        for role,info in self.roles.items():
            f=ROOT/info['model'];d=unpack(f);nodes={n['name']:n for n in d['nodes']}
            self.assertTrue(all(role+'_'+n in nodes for n in names[role]))
            self.assertFalse(any(n in nodes for n in ('Service_ID','Woven_harness')))
            for stem in ('_face','_hair'):
                a=nodes[f.stem+stem];m=d['meshes'][a['mesh']];acc=d['accessors'][m['primitives'][0]['attributes']['POSITION']]
                orig=unpack(ROOT/info['source']);o=next(n for n in orig['nodes'] if n['name']==Path(info['source']).stem+stem)
                before=orig['accessors'][orig['meshes'][o['mesh']]['primitives'][0]['attributes']['POSITION']]
                def posbytes(doc,path,acc):
                    raw=path.read_bytes();base=28+struct.unpack_from('<I',raw,12)[0];vw=doc['bufferViews'][acc['bufferView']];off=base+vw.get('byteOffset',0)+acc.get('byteOffset',0);step=vw.get('byteStride',12)
                    return tuple(struct.unpack_from('<fff',raw,off+i*step) for i in range(acc['count']))
                newpos=posbytes(d,f,acc);oldpos=posbytes(orig,ROOT/info['source'],before)
                self.assertNotEqual(newpos,oldpos)
                if stem=='_face':fingerprints.add(newpos)
        self.assertEqual(len(fingerprints),3)
    def test_live_skin_and_measurable_facial_morphs(self):
        for role,info in self.roles.items():
            d=unpack(ROOT/info['model']);nodes=d['nodes'];self.assertEqual(len(d['skins'][0]['joints']),53)
            self.assertTrue({'head','hand_l','hand_r','middle_01_l','middle_01_r','neck_01','foot_l','foot_r'}<={nodes[j]['name'] for j in d['skins'][0]['joints']})
            for node in nodes:
                if 'mesh' in node:
                    self.assertIn('skin',node,msg=node['name'])
                    for pri in d['meshes'][node['mesh']]['primitives']:self.assertTrue({'JOINTS_0','WEIGHTS_0'}<=pri['attributes'].keys(),msg=node['name'])
            face=next(m for m in d['meshes'] if 'jawOpen' in m.get('extras',{}).get('targetNames',[]));self.assertEqual(face['extras']['targetNames'],['jawOpen','lipRound','blinkL','blinkR','brow'])
            for tgt in face['primitives'][0]['targets']:
                acc=d['accessors'][tgt['POSITION']];self.assertGreater(max(map(abs,acc['min']+acc['max'])),.001)
    def test_packed_independent_textiles(self):
        for role,info in self.roles.items():
            d=unpack(ROOT/info['model']);self.assertEqual(len(d['images']),10)
            self.assertTrue(all('bufferView' in im for im in d['images']))
            names={m['name']:m for m in d['materials']}
            for suffix in {'hall_lev':['denim','warp'],'hall_zoya':['mulberry'],'hall_miron':['denim','ochre','rib']}[role]:
                m=names[role+'_'+suffix];p=m['pbrMetallicRoughness'];self.assertIn('baseColorTexture',p);self.assertIn('metallicRoughnessTexture',p);self.assertIn('normalTexture',m);self.assertLess(max(p['baseColorFactor'][:3]),.60)
if __name__=='__main__':unittest.main()
