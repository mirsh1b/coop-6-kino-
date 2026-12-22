"""Constrain the existing hand-held inspection lamp to its lens rather than the opaque case.
Preserves the original binary buffer, all surfaces, maps, scene grants and actor motion.
"""
import argparse,json,math,struct
from pathlib import Path
LIGHT='small warm civil lantern'
SPOT={'innerConeAngle':.46,'outerConeAngle':.93}
def read(path):
 data=path.read_bytes();magic,version,size,chunk,kind=struct.unpack_from('<5I',data)
 if (magic,version,size,kind)!=(0x46546c67,2,len(data),0x4e4f534a):raise ValueError('not the expected GLB')
 return json.loads(data[20:20+chunk]),data[20+chunk:]
def apply(path):
 doc,body=read(path);e='KHR_lights_punctual';lights=doc['extensions'][e]['lights'];selected=[(i,q) for i,q in enumerate(lights) if q.get('name')==LIGHT]
 if len(selected)!=1:raise ValueError('missing or ambiguous inspection lamp')
 i,q=selected[0];tag=[j for j,n in enumerate(doc['nodes']) if n.get('name')=='p09_exit_lamp_emitter'];assert len(tag)==1
 node=doc['nodes'][tag[0]];assert node['extensions'][e]['light']==i and node['translation']==[0,0,-.18]
 assert any(n.get('name')=='p09_exit_lamp' and tag[0] in n.get('children',[]) for n in doc['nodes'])
 if q.get('type')=='spot' and q.get('spot')==SPOT:return False
 if q.get('type')!='point' or q.get('intensity')!=2.8 or q.get('range')!=1.68:raise ValueError('unexpected authored lamp')
 q.update(type='spot',spot=SPOT);encoded=json.dumps(doc,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode();encoded+=b' '*(-len(encoded)%4)
 blob=struct.pack('<5I',0x46546c67,2,20+len(encoded)+len(body),len(encoded),0x4e4f534a)+encoded+body
 tmp=path.with_suffix('.beam.tmp');tmp.write_bytes(blob);tmp.replace(path);return True
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('root',type=Path);args=p.parse_args()
 for seat in ('d','v'):print(seat,apply(args.root/'assets/visual'/f'e09_exit_{seat}.glb'))
