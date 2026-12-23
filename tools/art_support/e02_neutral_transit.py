"""Make the E02.S03-only public yard with no baked digits on either truck display.
The original shared yard, all other takes and grants stay byte-for-byte unchanged.
Delete original topology AND unreferenced binary ranges, not just draw visibility.
"""
from copy import deepcopy
from pathlib import Path
import struct
from e02_street_depth import ROOT,unpack,align,js

BASENAME='e02_s03_neutral_yard'

def indices(p):return {p['indices'],*p['attributes'].values()}
def build(root=ROOT):
    root=Path(root);visual=root/'assets/visual';d,raw=unpack(visual/'set06.glb')
    # This fixed layout has no animators, skins/morphs, compressed geometry,
    # sparse accessors or external buffers. Refuse changes that need new logic.
    if set(d)-{'asset','extensionsUsed','scene','scenes','nodes','materials','meshes','textures','images','accessors','bufferViews','samplers','buffers'}:raise ValueError('unknown yard layout')
    if any('sparse'in a for a in d['accessors']) or any('targets'in p or 'extensions'in p for m in d['meshes'] for p in m['primitives']):raise ValueError('unexpected geometry layout')
    n=next(n for n in d['nodes'] if n['name']=='truck');sh=d['meshes'][n['mesh']];prim=sh['primitives'];face=lambda p:d['materials'][p['material']]['name']
    # The script that built set06 (tools/art/wet_yard.py) groups the chassis
    # and two disconnected reader boxes by metal finish. Only the *first*
    # isolated 216-vertex component is the chassis at 0.456..0.674 m.
    metal=next(p for p in prim if face(p)=='darkmetal');overrides={}
    for key,i in [('indices',metal['indices']),*list(metal['attributes'].items())]:
        a=d['accessors'][i];v=d['bufferViews'][a['bufferView']];o=v['byteOffset'];l=v['byteLength'];chunk=raw[o:o+l]
        assert 'byteStride' not in v and not a.get('byteOffset',0);assert a['count']==(972 if key=='indices' else 648)
        n=324 if key=='indices' else 216;assert l%a['count']==0;fmt={'indices':'<H','POSITION':'<3f','NORMAL':'<3f','TEXCOORD_0':'<2f'}[key];rows=list(struct.iter_unpack(fmt,chunk))
        if key=='indices':assert max(r[0] for r in rows[:n])<216<=min(r[0] for r in rows[n:]);assert len(rows)%3==0
        if key=='POSITION':assert all(.455<x[1]<.675 for x in rows[:n]) and all(1.319<x[1]<1.541 for x in rows[n:])
        a['count']=n
        for k,fn in [('min',min),('max',max)]:
            if k in a:a[k]=list(map(fn,zip(*rows[:n])))
        overrides[a['bufferView']]=chunk[:n*struct.calcsize(fmt)]
    removed=[p for p in prim if face(p) in ('amber','mint','screen')];assert len(removed)==3 and sum(d['accessors'][p['attributes']['POSITION']]['count'] for p in removed)==588
    sh['primitives']=[p for p in prim if p not in removed];remaining={i for m in d['meshes'] for p in m['primitives'] for i in indices(p)};dead={i for p in removed for i in indices(p)}-remaining # a generic bevel-box index accessor is shared by other neutral objects
    assert len(dead)==11 and not (remaining & dead) and remaining|dead==set(range(len(d['accessors'])))
    used_access=sorted(remaining);remap={old:i for i,old in enumerate(used_access)}
    for m in d['meshes']:
        for p in m['primitives']:p['indices']=remap[p['indices']];p['attributes']={k:remap[i] for k,i in p['attributes'].items()}
    deadviews={d['accessors'][i]['bufferView'] for i in dead};d['accessors']=[d['accessors'][i] for i in used_access];usedviews={a['bufferView'] for a in d['accessors']}|{im['bufferView'] for im in d['images']}
    assert len(deadviews)==11 and not deadviews&usedviews and deadviews|usedviews==set(range(len(d['bufferViews'])))
    vmap={i:n for n,i in enumerate(sorted(usedviews))};new=[];blob=bytearray()
    for i in sorted(usedviews):
        a=deepcopy(d['bufferViews'][i]);o=a['byteOffset'];l=a['byteLength'];chunk=overrides.get(i,raw[o:o+l]);a['byteOffset']=len(blob);a['byteLength']=len(chunk);blob+=align(chunk);new.append(a)
    for a in [*d['accessors'],*d['images']]:a['bufferView']=vmap[a['bufferView']]
    d['bufferViews']=new;d['buffers']=[{'byteLength':len(blob)}];h=align(js(d),b' ')
    (visual/(BASENAME+'.glb')).write_bytes(struct.pack('<5I',0x46546c67,2,28+len(h)+len(blob),len(h),0x4e4f534a)+h+struct.pack('<2I',len(blob),0x004e4942)+blob)
if __name__=='__main__':build()
