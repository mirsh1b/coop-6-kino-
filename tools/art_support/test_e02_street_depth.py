"""Review the shipped E02.S03 neutral street dressing, not its authoring script.
The mesh audit is intentionally not an audio/motion/Windows acceptance test.
"""
from io import BytesIO
from math import dist
import struct
import sys
import unittest
from pathlib import Path
from PIL import Image,ImageStat
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/art_support'))
from e02_street_surround import unpack


def vec(doc,payload,acc):
    a=doc['accessors'][acc];b=doc['bufferViews'][a['bufferView']]
    dim={'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']]
    fmt='<'+{5126:'f',5123:'H',5125:'I',5121:'B'}[a['componentType']]*dim
    return [struct.unpack_from(fmt,payload,b.get('byteOffset',0)+a.get('byteOffset',0)+i*b.get('byteStride',struct.calcsize(fmt))) for i in range(a['count'])]


def surfaces(doc,name):
    n=next(n for n in doc['nodes'] if n['name']==name)
    assert set(n)=={'name','mesh'}  # no hidden transform/scale
    return doc['meshes'][n['mesh']]['primitives']


def along_x(doc,payload,name,front_y,height):
    # +X in Blender while depth Y maps to -Z in glTF. Return real intersected
    # surfaces through a *single* named mesh, including objects inside it.
    hits=[];p=(height,-front_y)
    for prim in surfaces(doc,name):
        points=vec(doc,payload,prim['attributes']['POSITION']);inds=vec(doc,payload,prim['indices']);name_=doc['materials'][prim['material']]['name']
        for k in range(0,len(inds),3):
            a,b,c=(points[i[0]] for i in inds[k:k+3]);u=(b[1]-a[1],b[2]-a[2]);v=(c[1]-a[1],c[2]-a[2]);q=(p[0]-a[1],p[1]-a[2]);den=u[0]*v[1]-u[1]*v[0]
            if abs(den)<1e-10:continue
            i=(q[0]*v[1]-q[1]*v[0])/den;j=(u[0]*q[1]-u[1]*q[0])/den
            if min(i,j)>=-1e-6 and i+j<=1+1e-6:hits.append((a[0]+i*(b[0]-a[0])+j*(c[0]-a[0]),name_))
    return sorted(hits)


class NeutralDepartureDepth(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.seats=[unpack(ROOT/f'assets/visual/e02_s03_street_{s}.glb') for s in 'dv']

    def test_recessed_door_and_lower_glazing_are_not_drawn_on_a_wall(self):
        for d,raw in self.seats:
            wing='city_service_wing'
            jamb=along_x(d,raw,wing,2.0,1.3)[0]
            doorway=along_x(d,raw,wing,1.18,1.28)[0]
            lower_window=along_x(d,raw,wing,4.30,1.35)[0]
            self.assertEqual([jamb[1],doorway[1],lower_window[1]],['shop_plaster','shop_enamel','shop_room'])
            self.assertGreater(doorway[0]-jamb[0],1.2)  # usable vestibule
            self.assertGreater(lower_window[0]-jamb[0],3.65)  # real visible interior
            low=along_x(d,raw,wing,3.10,1.16)[0];high=along_x(d,raw,wing,3.10,1.71)[0]
            self.assertEqual((low[1],high[1]),('shop_window','shop_window'))
            self.assertGreater(high[0]-low[0],.14)  # real inward-tilted sash

    def test_existing_passages_stay_open_and_the_new_deep_room_is_shaded(self):
        for d,raw in self.seats:
            wall=surfaces(d,'city_court_wall_returns')
            aperture=[(-1.85-.49,-1.85+.49),(1.72-.49,1.72+.49)]
            def in_opening(x,z):return any(lo<x<hi and .12<z<2.10 for lo,hi in aperture)
            for p in wall:
                ps=vec(d,raw,p['attributes']['POSITION']);inds=vec(d,raw,p['indices'])
                self.assertFalse(any(in_opening(x,z) for x,z,_ in ps))
                for k in range(0,len(inds),3):
                    a,b,c=(ps[i[0]] for i in inds[k:k+3]);self.assertFalse(in_opening((a[0]+b[0]+c[0])/3,(a[1]+b[1]+c[1])/3))
            wing=surfaces(d,'city_service_wing');back=[];facade=[]
            for p in wing:
                ps=vec(d,raw,p['attributes']['POSITION']);a=d['accessors'][p['attributes']['COLOR_0']]
                self.assertTrue(a['normalized']);self.assertEqual(d['bufferViews'][a['bufferView']]['byteStride']%4,0)
                brightness=vec(d,raw,p['attributes']['COLOR_0'])
                for (x,z,_),(r,g,b) in zip(ps,brightness):
                    self.assertEqual((r,g),(b,b))
                    if x>=17.30 and z>1:back.append(r)
                    if x<=13.52 and z>1:facade.append(r)
            self.assertTrue(back and facade);self.assertLess(max(back),min(facade)-65)

    def test_measured_street_surface_and_existing_3m_tile_pitch(self):
        for d,raw in self.seats:
            road,=surfaces(d,'city_apron_wearing_course')
            ps=vec(d,raw,road['attributes']['POSITION']);uv=vec(d,raw,road['attributes']['TEXCOORD_0'])
            self.assertEqual(len(ps),4)
            self.assertTrue(all(abs(p[1]+.007)<1e-5 for p in ps))
            self.assertTrue(all(tuple(n)==(0,1,0) for n in vec(d,raw,road['attributes']['NORMAL'])))
            for a,b in ((0,1),(1,2)):self.assertAlmostEqual(dist(ps[a],ps[b])/dist(uv[a],uv[b]),3,delta=.003)
            surf=[v for p in surfaces(d,'city_apron_cover') for v in vec(d,raw,p['attributes']['POSITION'])]
            self.assertAlmostEqual(max(v[0] for v in surf)-min(v[0] for v in surf),.475,delta=.001)
            self.assertAlmostEqual(max(v[2] for v in surf)-min(v[2] for v in surf),.288,delta=.001)
            self.assertLess(max(v[1] for v in surf),.007)  # seated, not a floating block

    def test_offline_albedo_normal_roughness_and_private_roles(self):
        image_bytes=[]
        for i,(d,raw) in enumerate(self.seats):
            names={n['name'] for n in d['nodes']};self.assertEqual('street_red_echo' in names,i==1)
            material={m['name']:m for m in d['materials']};road=material['yard_aggregate'];pbr=road['pbrMetallicRoughness'];q=[]
            for h,size in [(pbr['baseColorTexture'],1024),(road['normalTexture'],768),(pbr['metallicRoughnessTexture'],512)]:
                im=d['images'][d['textures'][h['index']]['source']];self.assertNotIn('uri',im);v=d['bufferViews'][im['bufferView']];o=v.get('byteOffset',0);data=raw[o:o+v['byteLength']];q.append(data)
                pic=Image.open(BytesIO(data));self.assertEqual(pic.size,(size,size));self.assertGreater(ImageStat.Stat(pic.convert('RGB')).stddev[1],2)
            self.assertEqual(pbr['metallicFactor'],0);self.assertGreater(road['normalTexture']['scale'],.4)
            # Original shallow pools should not become flat painted blue patches
            # or interrupt the source coordinate system at the water's edge.
            water=material['rain_film'];wp=water['pbrMetallicRoughness']
            self.assertEqual(wp['baseColorTexture'],pbr['baseColorTexture']);self.assertLess(wp['roughnessFactor'],pbr['roughnessFactor'])
            self.assertLess(water['normalTexture']['scale'],road['normalTexture']['scale'])
            pool,=surfaces(d,'city_shallow_water');P=vec(d,raw,pool['attributes']['POSITION']);uv=vec(d,raw,pool['attributes']['TEXCOORD_0'])
            self.assertTrue(all(.0105<v[1]<.011 for v in P))
            for (x,y,z),(u,v) in zip(P,uv):
                self.assertAlmostEqual(u,(x*.9689-z*.2474)/3+.212,places=5);self.assertAlmostEqual(v,(-z*.9689-x*.2474)/3+.351,places=5)
            masonry=surfaces(d,'city_apron_clinker');self.assertEqual({d['materials'][p['material']]['name'] for p in masonry},{'clinker_a','clinker_b','clinker_c'})
            for p in masonry:
                n=vec(d,raw,p['attributes']['NORMAL']);self.assertTrue(any(v[2]>=.999 for v in n))  # real visible fronts, not reversed triangles
            self.assertEqual(material['shop_window']['alphaMode'],'BLEND')
            for n in ('shop_plaster','shop_base','shop_reveal'):
                self.assertIn('normalTexture',material[n]);self.assertIn('metallicRoughnessTexture',material[n]['pbrMetallicRoughness'])
            image_bytes.append(q)
        self.assertEqual(image_bytes[0],image_bytes[1])  # neutral surfaces, never private images


if __name__=='__main__':unittest.main()
