from pathlib import Path
from io import BytesIO
import sys,unittest
from PIL import Image
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'tools/art_support'))
from test_e02_street_depth import vec,surfaces
from e02_street_surround import unpack
class TransitFinishes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.seats=[unpack(ROOT/f'assets/visual/e02_s03_street_{s}.glb') for s in 'dv']
    def test_cushions_remain_bolted_to_the_same_moving_deck_in_both_roles(self):
        for d,raw in self.seats:
            bench=next(i for i,n in enumerate(d['nodes']) if n['name']=='city_transit_seats')
            owner=next(n for n in d['nodes'] if n['name']=='street_cover')
            self.assertIn(bench,owner['children']);self.assertNotIn(bench,d['scenes'][0]['nodes'])
            prims=surfaces(d,'city_transit_seats')
            cushion=next(p for p in prims if d['materials'][p['material']]['name']=='coach_cushion')
            pts=vec(d,raw,cushion['attributes']['POSITION']);heights=[(.203,.494,-1.013),(-.193,.505,-.967),(.157,-.487,-.948)]
            for cx,cy,height in heights:
                top=[v for v in pts if abs(v[1]-height)<.00001 and abs(v[0]-cx)<.218 and abs(v[2]+cy)<.217]
                self.assertGreaterEqual(len(top),8)
                self.assertGreater(max(p[0] for p in top)-min(p[0] for p in top),.33)
                self.assertGreater(max(p[2] for p in top)-min(p[2] for p in top),.38)
            foot=next(p for p in prims if d['materials'][p['material']]['name']=='shop_shadow')
            pad=vec(d,raw,foot['attributes']['POSITION']);self.assertAlmostEqual(min(v[1] for v in pad),-1.392,places=4)
            self.assertEqual(len(pad),12*24)  # four base plates for each independent pad


    def test_crowns_have_air_gaps_and_four_actual_trunks_at_the_original_positions(self):
        for d,raw in self.seats:
            parts=surfaces(d,'city_e02_s03_yard_crowns');self.assertEqual(len(parts),2)
            wood,=filter(lambda p:d['materials'][p['material']]['name']=='e02_twig_cork',parts)
            v=vec(d,raw,wood['attributes']['POSITION']);self.assertGreaterEqual(len(v),1000)
            for x,y in [(-5.4,6.4),(4.5,6.1),(8.4,4.9),(-7.5,-4.6)]:
                self.assertTrue(any(abs(z-2.035)<.09 and abs(px-x-.04)<.08 and abs(-py-y)<.09 for px,z,py in v))
            im=next(i for i in d['images'] if i['name']=='e02_original_leaf_twigs');vi=d['bufferViews'][im['bufferView']];o=vi['byteOffset'];atlas=Image.open(BytesIO(raw[o:o+vi['byteLength']])).convert('RGBA')
            hist=atlas.getchannel('A').histogram();self.assertEqual(atlas.size,(384,384));self.assertGreater(hist[0],.30*384**2);self.assertGreater(hist[255],.14*384**2)
            mat=next(m for m in d['materials'] if m['name']=='e02_leaf_clusters');self.assertEqual(mat['alphaMode'],'MASK')
            marker=next(n for n in d['nodes'] if n['name']=='city_e02_s03_east_house_locator');self.assertNotIn('mesh',marker)
            self.assertEqual(marker['scale'],[.72]*3);self.assertEqual(marker['translation'],[24.75,0,-1.30])
            self.assertNotIn('ext_courtyard_rear_0',[n['name'] for n in d['nodes']])
if __name__=='__main__':unittest.main()
