"""E08: move one period canopy upright into the rear rafter seat, add real joints.
Works on the exact shipped packed set. No performer, camera, receiver, original
light, gallery, western upright or roof is removed. Original forward rafter
remains; a diagonal head brace now carries its overhang. Units are metres.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import json, struct
from e03_court_model import Model, align, js
from e07_key_return import combine_static

NODE='court_canopy_east_return'
SHIFT=1.37               # original y=4.15, rear rafter seat y=5.52
SPECS={'steel':(540,186,288),'pedestal':(48,24,48)}

def members():
    m=Model();m.mat('court_canopy_forged','73817c',.66,.43)
    key='court_canopy_forged'; tube=lambda a,b,r,n=10:m.tube(NODE,key,a,b,r,n)
    box=lambda p,d:m.box(NODE,key,p,d)
    # Pinch plates at both rafter joints; non-occupiable space over the east edge.
    tube((1.94,5.51,1.975),(1.94,4.195,2.50),.027,12)
    tube((1.94,5.52,2.48),(1.94,5.52,2.652),.039,17)
    for y,z in ((5.52,1.988),(4.20,2.493),(5.52,2.617)):
        for x in (1.907,1.973):box((x,y,z),(.009,.104,.099))
        for dy in (-.032,.032):tube((1.896,y+dy,z),(1.984,y+dy,z),.008,6)
    box((1.94,5.52,.166),(.143,.143,.024))
    for x in (1.892,1.988):
        for y in (5.472,5.568):tube((x,y,.176),(x,y,.193),.009,6)
    return m

def fit(source,output):
    data=Path(source).read_bytes();nj=struct.unpack_from('<I',data,12)[0]
    g=json.loads(data[20:20+nj]);b=bytearray(data[28+nj:])
    if any(n.get('name')==NODE for n in g['nodes']):raise ValueError('already fitted')
    mesh=g['meshes'][next(n['mesh'] for n in g['nodes'] if n['name']=='night_canopy')]
    touched=set()
    for p in mesh['primitives']:
        material=g['materials'][p['material']]['name']
        if material not in SPECS:continue
        count,first,last=SPECS[material];a=g['accessors'][p['attributes']['POSITION']]
        v=g['bufferViews'][a['bufferView']];o=v.get('byteOffset',0)+a.get('byteOffset',0)
        assert a['count']==count and a['type']=='VEC3' and v.get('byteStride',12)==12
        xyz=[struct.unpack_from('<3f',b,o+12*i) for i in range(count)]
        for i in range(first,last):
            x,h,z=xyz[i];assert abs(x-1.94)<.11 and abs(z+4.15)<.11
            xyz[i]=(x,h,z-SHIFT);struct.pack_into('<3f',b,o+12*i,*xyz[i])
        a.update(min=list(map(min,zip(*xyz))),max=list(map(max,zip(*xyz))));touched.add(material)
    assert touched==SPECS.keys()
    raw=align(js(g),b' ')
    with TemporaryDirectory(prefix='p52-east-rafter-') as name:
        base=Path(name)/'base.glb';extra=Path(name)/'parts.glb'
        base.write_bytes(struct.pack('<III',0x46546c67,2,28+len(raw)+len(b))+struct.pack('<II',len(raw),0x4e4f534a)+raw+struct.pack('<II',len(b),0x004e4942)+b)
        members().emit(extra);combine_static(extra,base);Path(output).write_bytes(extra.read_bytes())

if __name__=='__main__':
    import sys
    fit(*map(Path,sys.argv[1:3]))
