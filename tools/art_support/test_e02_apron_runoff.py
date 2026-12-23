"""Prove the shipped role-local highlights actually sit on shared wet ground."""
from io import BytesIO
from pathlib import Path
import hashlib,json,sys,unittest
from PIL import Image
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'tools/art_support'))
from test_e02_street_depth import vec
from e02_street_surround import unpack

def img(d,b,ref):
    z=d['bufferViews'][d['images'][d['textures'][ref]['source']]['bufferView']];a=z.get('byteOffset',0);return b[a:a+z['byteLength']]

def glb(s):return unpack(ROOT/f'assets/visual/e02_s03_street_{s}.glb')
def rec(d,n):return next(x for x in d['nodes'] if x['name']==n)
def prim(d,n):return d['meshes'][rec(d,n)['mesh']]['primitives'][0]
def uv(x,z):return ((x+1.52)/1.22,(-z+1.34)/1.53)
def ground_y(P,I,x,z):
    for i in range(0,len(I),3):
        a,b,c=(P[k[0]] for k in I[i:i+3]);u=(b[0]-a[0],b[2]-a[2]);v=(c[0]-a[0],c[2]-a[2]);q=(x-a[0],z-a[2]);den=u[0]*v[1]-u[1]*v[0]
        if abs(den)<1e-12:continue
        f=(q[0]*v[1]-q[1]*v[0])/den;g=(u[0]*q[1]-u[1]*q[0])/den
        if min(f,g)>=-1e-6 and f+g<=1.000001:return a[1]+f*(b[1]-a[1])+g*(c[1]-a[1])
    return None
class ApronRunoff(unittest.TestCase):
    def test_role_sightlines_share_an_identical_three_map_mineral_bed(self):
        fingerprints=[]
        for s in 'dv':
            d,b=glb(s);p=prim(d,'city_e02_apron_runoff');m=d['materials'][p['material']];P=vec(d,b,p['attributes']['POSITION']);U=vec(d,b,p['attributes']['TEXCOORD_0']);q=m['pbrMetallicRoughness'];maps=[img(d,b,r['index']) for r in (q['baseColorTexture'],q['metallicRoughnessTexture'],m['normalTexture'])];self.assertEqual({Image.open(BytesIO(x)).size for x in maps},{(384,480)});R=Image.open(BytesIO(maps[1]));pix=lambda x,z:R.getpixel(tuple(max(0,min(s-1,int(t*s))) for t,s in zip(uv(x,z),R.size)))[1];self.assertGreater(pix(-1.32,.622)-pix(-.887,.622),48)
            self.assertEqual(len(P),512);self.assertGreater(len(set(round(k[0],3) for k in P)),95)
            for i,(x,y,z) in enumerate(P):self.assertAlmostEqual(y,-.0055,places=6);self.assertTrue(all(abs(a-b)<1e-6 for a,b in zip(uv(x,z),U[i])))
            fingerprints.append((P,[hashlib.sha256(x).hexdigest() for x in maps]));self.assertEqual(any(n['name']=='street_red_echo' for n in d['nodes']),s=='v')
        self.assertEqual(fingerprints[0],fingerprints[1])
    def test_every_actual_cue_vertex_has_wet_surface_directly_below(self):
        d,b=glb('v');p=prim(d,'city_e02_apron_runoff');P=vec(d,b,p['attributes']['POSITION']);I=vec(d,b,p['indices']);cue=rec(d,'street_red_echo');offset=cue['translation'];self.assertAlmostEqual(offset[0],-.887,places=5);self.assertAlmostEqual(offset[2],.622,places=5);C=vec(d,b,prim(d,'street_red_echo')['attributes']['POSITION']);m=d['materials'][prim(d,'street_red_echo')['material']];self.assertGreater(m['emissiveFactor'][0],6*m['emissiveFactor'][1]);gaps=[]
        for x,y,z in C:
            h=ground_y(P,I,x+offset[0],z+offset[2]);self.assertIsNotNone(h,'reflection lost its receiver');gaps.append(y+offset[1]-h)
        self.assertEqual(len(gaps),782);self.assertGreater(min(gaps),.00005);self.assertLess(max(gaps),.0019)
        dv=[json.loads((ROOT/f'assets/visual/clips/ce02s03p0{k}.json').read_text())['props'].get('street_red_echo') for k in (1,2)];self.assertEqual(dv,[None,{'visible':[[0,0],[.72,0],[1,1],[4.32,1],[5.2,0],[19,0]]}]);print('actual mesh vertices',len(gaps),'surface distance mm',round(min(gaps)*1000,3),round(max(gaps)*1000,3))
if __name__=='__main__':unittest.main()
