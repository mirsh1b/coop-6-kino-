"""Close the rear of the E07 receiving bay without changing the lens or cast."""
import argparse
from io import BytesIO
import json
from pathlib import Path
from random import Random
import struct
from PIL import Image, ImageDraw

from e03_court_model import Model, align, js

ROOT = Path(__file__).resolve().parents[2]
PREFIX = 'assets/visual/'
UNIT = 'art/units/E07.json'
DRESS = {i: 'e07_' + ('followup_h1' if i < 5 else 'followup_h2' if i < 7 else 'open_ward')
         for i in range(3, 9)}


def asset(name, fixed=False):
    return PREFIX + name + ('_bay' if fixed else '') + '.glb'


def grain(name, rgb, seed):
    dim = 160
    r = Random(seed)
    data = bytes(max(0, min(255, v + r.randrange(-6, 7))) for _ in range(dim * dim) for v in rgb)
    image = Image.frombytes('RGB', (dim, dim), data)
    d = ImageDraw.Draw(image)
    if name == 'tile':
        for y in range(0, dim, 40):
            d.line((0, y, dim - 1, y), fill=(163, 165, 154), width=2)
            for x in range(0, dim, 40):
                d.line((x, y, x, y + 39), fill=(160, 164, 151), width=2)
    if name == 'rubber':
        for y in range(3, dim, 12):
            d.line((0, y, dim - 1, y), fill=(122, 132, 125))
    f = BytesIO()
    image.save(f, format='JPEG', quality=84, optimize=True)
    return 'image/jpeg', f.getvalue()


def model():
    m = Model()
    for i, (name, rgb) in enumerate((
        ('plaster', (183, 199, 186)), ('tile', (175, 181, 170)), ('rubber', (141, 149, 138)),
    )):
        m.maps[name] = grain(name, rgb, 729 + i)
    for name, color, rough, metal, tex in (
        ('wall', 'd4d7c8', .91, 0, 'plaster'), ('base', '798f80', .88, 0, None),
        ('tilefloor', 'c5c6b7', .69, .03, 'tile'), ('rubbermat', '7b8b83', .94, 0, 'rubber'),
        ('ceiling', 'bdc5b8', .94, 0, None), ('steel', '94a69d', .56, .28, None),
        ('shelf', '768d80', .77, .12, None), ('quiet', '85968c', .87, 0, None),
        ('canvas', '969d92', .91, 0, None), ('kraft', 'ad9780', .93, 0, None),
        ('paper', 'd4cdb0', .88, 0, None), ('seam', '686d64', .86, 0, None),
        ('opal', 'ddd5ae', .59, .08, None),
    ):
        m.mat('svc_' + name, color, rough, metal, tex)
    shell, fit, stores = ('svc_bay_shell', 'svc_bay_fittings', 'svc_bay_stores')
    def B(node, mat, p, d):
        m.box(node, 'svc_' + mat, p, d)
    def T(node, mat, a, b, r):
        m.tube(node, 'svc_' + mat, a, b, r, 8)
    # Back and two service returns. The open face at x=-5.06 is the real
    # established bay entrance. No wall or roof crosses the main corridor.
    B(shell, 'tilefloor', (-6.62, -7.77, -.096), (3.13, 3.84, .152))
    B(shell, 'wall', (-8.17, -7.77, 1.53), (.22, 3.97, 3.21))
    for y in (-9.72, -5.82):
        B(shell, 'wall', (-6.60, y, 1.53), (3.09, .18, 3.21))
        B(shell, 'base', (-6.57, y + (.112 if y < -7 else -.112), .105), (3.01, .043, .225))
        B(shell, 'steel', (-6.4, y + (.11 if y < -7 else -.11), 2.73), (2.79, .024, .053))
    B(shell, 'ceiling', (-6.62, -7.77, 3.10), (3.19, 3.94, .13))
    B(shell, 'base', (-8.038, -7.77, .106), (.038, 3.75, .21))
    B(shell, 'wall', (-5.13, -7.77, 2.965), (.16, 3.815, .18))
    B(fit, 'rubbermat', (-6.23, -8.67, -.014), (1.11, .77, .016))
    # A true wall toe and short sill backing below the unchanged finish.
    toe = 'svc_bay_foundation'
    B(toe, 'tilefloor', (5.18, -.15, -.143), (.69, 9.02, .129))
    B(toe, 'tilefloor', (-1.43, -4.69, -.149), (1.56, .68, .128))
    # Scene-local utility cabinets and stores, all behind the existing doorway.
    for y in (-8.98, -6.62):
        B(fit, 'steel', (-7.82, y, 1.10), (.39, 1.11, 2.14))
        for dy in (-.58, .58):
            B(fit, 'shelf', (-7.61, y + dy, 1.08), (.69, .044, 2.15))
        for j, z in enumerate((.11, .56, 1.05, 1.53, 2.13)):
            B(fit, 'shelf', (-7.59, y, z), (.76, 1.19, .045))
            if j == 4:
                continue
            for k, dy in enumerate((-.29, .25)):
                w, h = (.40 + .032 * ((j + k) % 2), .21 + .063 * ((j * 2 + k) % 3))
                cx, cy = -7.47 + .037 * ((j + k) % 3), y + dy
                B(stores, 'canvas' if (j + k) % 3 == 0 else 'kraft',
                  (cx, cy, z + .03 + h / 2), (w, .376, h))
                B(stores, 'paper', (cx + w / 2 + .003, cy, z + .044 + h * .53),
                  (.006, .153, .058))
                for line in range(2):
                    B(stores, 'seam', (cx + w / 2 + .007, cy - .011, z + .05 + h * .53 - .019 * line),
                      (.002, .082, .004))
    for y in (-8.87, -6.70):
        B(fit, 'steel', (-6.36, y, 3.019), (.92, .183, .039))
        B(fit, 'opal', (-6.36, y, 2.994), (.81, .137, .018))
    T(fit, 'steel', (-7.96, -9.48, .74), (-7.96, -9.48, 2.73), .026)
    T(fit, 'steel', (-7.96, -9.48, 2.73), (-7.96, -6.01, 2.73), .026)
    B(fit, 'quiet', (-7.96, -9.47, 1.36), (.089, .151, .174))
    return m


def pages(data):
    sig, ver, length, size, kind = struct.unpack_from('<5I', data)
    if (sig, ver, length, kind) != (0x46546C67, 2, len(data), 0x4E4F534A):
        raise ValueError('invalid source stage GLB')
    n, kind = struct.unpack_from('<2I', data, 20 + size)
    if kind != 0x004E4942 or n != len(data) - 28 - size:
        raise ValueError('invalid source stage BIN')
    return json.loads(data[20:20 + size]), data[28 + size:]


def attach(base, additional):
    old, stock = pages(base)
    add, tail = pages(additional)
    if len(old['buffers']) != 1 or len(add['buffers']) != 1 or set(add) & {'skins', 'animations', 'extensions'}:
        raise ValueError('only a new static set layer can be appended')
    if {r['name'] for r in add['nodes']} & {r.get('name') for r in old['nodes']}:
        raise ValueError('rear bay node name conflict')
    fields = ('nodes', 'meshes', 'materials', 'accessors', 'bufferViews', 'images', 'textures')
    offsets = {n: len(old.get(n, [])) for n in fields}
    for v in add['bufferViews']:
        v['byteOffset'] += len(stock)
    for a in add['accessors'] + add['images']:
        a['bufferView'] += offsets['bufferViews']
    for t in add['textures']:
        t['source'] += offsets['images']
    for material in add['materials']:
        pbr = material['pbrMetallicRoughness']
        if 'baseColorTexture' in pbr:
            pbr['baseColorTexture']['index'] += offsets['textures']
        if material['name'] == 'svc_opal':
            material['emissiveFactor'] = [.11, .105, .083]
    for node in add['nodes']:
        node['mesh'] += offsets['meshes']
    for mesh in add['meshes']:
        for p in mesh['primitives']:
            p['indices'] += offsets['accessors']
            p['material'] += offsets['materials']
            p['attributes'] = {key: i + offsets['accessors'] for key, i in p['attributes'].items()}
    for key in fields:
        old.setdefault(key, []).extend(add[key])
    old['scenes'][old.get('scene', 0)]['nodes'].extend(i + offsets['nodes'] for i in add['scenes'][0]['nodes'])
    payload = stock + tail
    old['buffers'][0]['byteLength'] = len(payload)
    head = align(js(old), b' ')
    out = struct.pack('<5I', 0x46546C67, 2, 28 + len(head) + len(payload), len(head), 0x4E4F534A)
    return out + head + struct.pack('<2I', len(payload), 0x004E4942) + payload


def mount(root):
    path = root / UNIT
    doc = json.loads(path.read_bytes())
    for i, name in DRESS.items():
        key = f'E07.S05.P{i:02}'
        row = doc['shots'][key]
        fixed = asset(name, True)
        if (row['set'] != 'e07_airview' or row['model'] != PREFIX + 'e07_airview.glb' or
                row['dressing'] not in ({'model': asset(name)}, {'model': fixed}) or not (root / fixed).is_file()):
            raise ValueError(f'not an unchanged assigned receiving bay: {key}')
        row['dressing']['model'] = fixed
    path.write_text(json.dumps(doc, ensure_ascii=False, separators=(',', ':'), allow_nan=False) + '\n')


if __name__ == '__main__':
    class Memory:
        def write_bytes(self, data):
            self.data = data

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, default=ROOT)
    group = p.add_mutually_exclusive_group()
    group.add_argument('--mount', action='store_true')
    group.add_argument('--mount-only', action='store_true')
    args = p.parse_args()
    if not args.mount_only:
        extra = Memory()
        model().emit(extra)
        for name in sorted(set(DRESS.values())):
            (args.root / asset(name, True)).write_bytes(attach((args.root / asset(name)).read_bytes(), extra.data))
    if args.mount or args.mount_only:
        mount(args.root)
