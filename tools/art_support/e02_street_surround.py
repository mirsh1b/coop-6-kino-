"""Continue the same E02 public courtyard beyond its two original street dressings.
Pass an original seat-local street GLB. The distant source contains no actors, props,
text or documents; retain every existing node and vertex in the private GLB.
"""
from pathlib import Path
import json, struct

SURROUND = {'city_west', 'city_east', 'city_north', 'city_far_pavement', 'city_far_planting'}


def unpack(path):
    data = path.read_bytes()
    magic, version, total, n, kind = struct.unpack_from('<5I', data)
    assert (magic, version, total, kind) == (0x46546c67, 2, len(data), 0x4e4f534a)
    assert struct.unpack_from('<2I', data, 20+n) == (len(data)-28-n, 0x004e4942)
    return json.loads(data[20:20+n]), data[28+n:]


def append_street(path, surroundings):
    assert path.name in {'e02_s03_street_v.glb', 'e02_s03_street_d.glb'}
    original, payload = unpack(path)
    city, tail = unpack(surroundings)
    assert {q['name'] for q in city['nodes']} == SURROUND
    assert set(city) <= {'asset','scene','scenes','nodes','meshes','materials','bufferViews','accessors','buffers','images','textures'}
    previous = {q['name'] for q in original['nodes']}
    if SURROUND <= previous:
        return  # Idempotent; Blender's preceding export always creates a fresh original.
    assert not (SURROUND & previous) and len(payload) % 4 == 0
    assert len(city['buffers']) == 1 and len(city['scenes']) == 1
    assert all(v.get('buffer') == 0 for v in city['bufferViews'])
    assert not (original.get('textures') or original.get('images'))  # Both near dressings are physically shaded, no maps.
    for i in city['images']:
        assert 'uri' not in i
        i['bufferView'] += len(original['bufferViews'])
    for v in city['bufferViews']:
        v['byteOffset'] = v.get('byteOffset', 0) + len(payload)
    for a in city['accessors']:
        assert 'sparse' not in a
        a['bufferView'] += len(original['bufferViews'])
    for m in city['meshes']:
        for p in m['primitives']:
            assert set(p) <= {'attributes','indices','material','mode'}
            p['indices'] += len(original['accessors']); p['material'] += len(original['materials'])
            p['attributes'] = {k:v+len(original['accessors']) for k,v in p['attributes'].items()}
    for n in city['nodes']:
        assert set(n) == {'name','mesh'}
        n['mesh'] += len(original['meshes'])
    original['scenes'][original['scene']]['nodes'].extend(i+len(original['nodes']) for i in city['scenes'][0]['nodes'])
    for k in ('nodes','meshes','materials','bufferViews','accessors','images','textures'):
        original.setdefault(k, []).extend(city[k])
    raw=payload+tail; original['buffers'][0]['byteLength']=len(raw)
    header=json.dumps(original,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode();header+=b' '*(-len(header)%4)
    path.write_bytes(struct.pack('<5I',0x46546c67,2,28+len(header)+len(raw),len(header),0x4e4f534a)+header+struct.pack('<2I',len(raw),0x004e4942)+raw)


if __name__ == '__main__':
    visual=Path(__file__).resolve().parents[2]/'assets/visual'
    for seat in ('d','v'):
        append_street(visual/f'e02_s03_street_{seat}.glb', visual/'e02_s01_city_context.glb')
