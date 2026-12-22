"""Integrity checks only, never a substitute for in-motion observation."""
import json,struct,sys,unittest,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]/'assets/visual'
def unpack(path):
 data=path.read_bytes(); magic,version,length,jlen,jtype=struct.unpack_from('<4sIIII',data)
 assert magic==b'glTF' and version==2 and length==len(data) and jtype==0x4e4f534a
 j=json.loads(data[20:20+jlen]);blen,btype=struct.unpack_from('<II',data,20+jlen)
 assert btype==0x004e4942 and 28+jlen+blen==len(data)
 assert 'uri' not in j['buffers'][0]
 for image in j.get('images',[]):assert 'bufferView' in image and 'uri' not in image
 assert not any(token in data[:20+jlen] for token in (b'/workspace/', b'/home/', b'file:', b'http:'))
 return j
class TestActors(unittest.TestCase):
 def test_bundled_actors(self):
  for key in (f'actor{i:02}' for i in range(1,21)):
   with self.subTest(key=key):
    j=unpack(ROOT/(key+'.glb'))
    labels={o.get('name') for o in j['nodes']}
    self.assertTrue({'head','hand_l','hand_r','foot_l','foot_r','spine_03','calf_l','calf_r'}<=labels)
    self.assertGreaterEqual(len(j['skins'][0]['joints']),50)
    duty=key in ('actor01','actor02','actor05','actor06','actor07','actor08','actor10','actor11')
    # Fixed High pilot map additions, not an allowance for arbitrary growth.
    extra={'actor01':11,'actor08':6,'actor09':6,'actor15':4}.get(key,0)
    self.assertEqual(len(j['images']),(14 if key in ('actor01','actor02') else 8 if duty else 7)+extra)
    if key in ('actor01','actor02'):
     for tier in ('trainee','patrol','elite'):self.assertGreaterEqual(sum(o.startswith('Kit_'+tier+'_') for o in labels),6)
     for name in ('Kit_elite_Glove_l','Kit_elite_Glove_r','Kit_elite_Collar','Kit_patrol_Coach_yoke','Kit_trainee_Shirt'):self.assertIn(name,labels)
    if duty:self.assertTrue({'Carrier_left','Carrier_right'}<=labels)
    if key=='actor02':self.assertIn('Nape_coil',labels)
    body=next(m for m in j['meshes'] if 'jawOpen' in m.get('extras',{}).get('targetNames',[]));expected=['jawOpen','lipRound','blinkL','blinkR','brow']
    if key in ('actor01','actor02'):
     expected+=['outerBrow','lipPress','corner'];opt=next(m for m in j['meshes'] if 'lookLeft' in m.get('extras',{}).get('targetNames',[]));self.assertEqual(opt['extras']['targetNames'],['lookLeft','lookRight','lookDown','lookUp'])
     skin=next(m for m in j['materials'] if m['name'].endswith('_skin'));self.assertIn('normalTexture',skin);self.assertIn('metallicRoughnessTexture',skin['pbrMetallicRoughness'])
    self.assertEqual(body['extras']['targetNames'],expected)
    targets=body['primitives'][0]['targets'];self.assertEqual(len(targets),len(expected))
    for target in targets:
     acc=j['accessors'][target['POSITION']]
     self.assertGreater(max(abs(i) for i in acc['min']+acc['max']),.001)
if __name__=='__main__':unittest.main()
