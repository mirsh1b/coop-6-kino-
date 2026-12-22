"""Fit the short side-swept groom to the approved head. Do not edit brows, face, eyes or wardrobe.

The production E08 take uses an earlier fringe correction and a brow fix. Each
asset must start from its own pin; copying one actor file over the other would
discard those corrections. Usage: python finish_actor07_crown.py src/ output/.
"""
from hashlib import sha256
from pathlib import Path
import argparse, json, os
import numpy as np
from real_groom_fit import Glb, named, short_crop, arr

# Hashes are replaced by the two approved published inputs below.
EXPECTED = {'actor07': 'd83f7faac14ef8429e849f78646711d03253ca8f3a97c464d8d5789e1295f947', 'actor07_e08_take': 'cfc132629f72a6f178ef8b60df9ea21a201f9841825da46e4be28ef9b7a64591'}
def build(src, target, key):
    raw=src.read_bytes()
    if sha256(raw).hexdigest()!=EXPECTED[key]:
        raise ValueError(f"{key}: require the approved starting groom")
    g=Glb(raw);a=Glb(raw);d=a.doc
    _,_,face=named(g,'actor07_face');_,_,hair=named(g,'actor07_hair')
    report=short_crop(g,'actor07',face)
    new=g.finish();b=Glb(new);q=b.doc
    permitted={hair['attributes']['POSITION'],hair['attributes']['NORMAL']}
    allowedViews={d['accessors'][i]['bufferView'] for i in permitted}
    # All previous rigged body, garment and face views, including sparse
    # morph indices, original UV sheets, skin maps and weights, remain exact.
    for i,view in enumerate(d['bufferViews']):
        assert view==q['bufferViews'][i]
        off=view.get('byteOffset',0);end=off+view['byteLength']
        assert (a.raw[off:end]!=b.raw[off:end]) == (i in allowedViews),(key,i)
    assert d['skins']==q['skins'] and d.get('animations')==q.get('animations')
    assert d['images']==q['images'] and d['textures']==q['textures']
    assert d['meshes']==q['meshes'][:len(d['meshes'])]
    assert d['accessors'][:hair['attributes']['POSITION']]==q['accessors'][:hair['attributes']['POSITION']]
    for i,v in enumerate(d['accessors']):
        if i!=hair['attributes']['POSITION']:assert v==q['accessors'][i]
    for i,m in enumerate(d['materials']):
        if i!=hair['material']:assert m==q['materials'][i]
    nn=len(d['nodes']); assert len(q['nodes'])==nn+1
    for old,n in zip(d['nodes'],q['nodes'][:nn]):
        fix=dict(n)
        if 'children' in fix:fix['children']=[k for k in fix['children'] if k!=nn]
        assert old==fix
    tips=q['nodes'][-1];assert tips['name']=='actor07_hair_tips' and tips['skin']==named(g,'actor07_hair')[1]['skin']
    prim=q['meshes'][tips['mesh']]['primitives'][0];attrs=prim['attributes']
    oldJ,oldW=[arr(a,hair['attributes'][k]) for k in ('JOINTS_0','WEIGHTS_0')]
    newJ,newW=[arr(b,attrs[k]) for k in ('JOINTS_0','WEIGHTS_0')]
    binding={x.tobytes()+y.tobytes() for x,y in zip(oldJ,oldW)}
    assert all(x.tobytes()+y.tobytes() in binding for x,y in zip(newJ,newW))
    assert np.max(np.abs(newW.sum(1)-1))<2e-6
    assert len(new)-len(raw)<=40000 and report['addedTriangles']<=450 and report['closestNewStrandFromScalpMm']>=1.9
    return new, dict(asset=key,permittedChangedOriginalViews=len(allowedViews),originalViewsPreserved=len(d['bufferViews'])-len(allowedViews),
            oldTexturesCarried=len(d['textures']),candidateSha256=sha256(new).hexdigest(),addedBytes=len(new)-len(raw),**report)
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--check',action='store_true',help='rebuild independently and compare both production bytes')
    u=p.parse_args();rows=[]
    if u.output.resolve()==u.source.resolve():raise ValueError('keep the approved inputs intact')
    if not u.check:u.output.mkdir(exist_ok=True,parents=True)
    for k in EXPECTED:
        dest=u.output/(k+'.glb');raw,report=build(u.source/(k+'.glb'),dest,k)
        if u.check: assert dest.read_bytes()==raw,k
        else:
            tmp=dest.with_name(dest.name+'.rebuild');tmp.write_bytes(raw);os.replace(tmp,dest)
        rows.append(report)
    print(json.dumps(rows,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
