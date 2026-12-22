"""One E06.S02 sightline: keep the original civic shelter and complete its street."""
import argparse
from io import BytesIO
import json
from pathlib import Path
from random import Random
import struct
from PIL import Image, ImageDraw

from e03_court_model import Model, align, js

ROOT = Path(__file__).resolve().parents[2]
BASE = 'assets/visual/e06_shelter.glb'
OUT = 'assets/visual/e06_s02_transfer_context.glb'
UNIT = 'art/units/E06.json'
SHOT = 'E06.S02.P90'


def finish(name, rgb, seed):
    n = 160
    r = Random(seed)
    pixels = bytes(max(0, min(255, v + r.randrange(-7, 8))) for _ in range(n * n) for v in rgb)
    image = Image.frombytes('RGB', (n, n), pixels)
    d = ImageDraw.Draw(image)
    if name == 'render':
        for y in range(0, n, 20):
            d.line((0, y, n - 1, y), fill=(157, 151, 139))
            for x in range(10 * ((y // 20) % 2), n, 32):
                d.line((x, y, x, y + 20), fill=(156, 149, 139))
    if name == 'metal':
        for x in range(0, n, 18):
            d.line((x, 0, x, n - 1), fill=(99, 114, 110))
    f = BytesIO()
    image.save(f, format='JPEG', optimize=True, quality=82)
    return 'image/jpeg', f.getvalue()


def yard():
    m = Model()
    for i, (n, tone) in enumerate((
        ('tarmac', (124, 129, 128)), ('render', (149, 145, 133)),
        ('metal', (130, 143, 134)),
    )):
        m.maps[n] = finish(n, tone, 7047 + i)
    for n, rgb, r, metal, tex in (
        ('asphalt', 'a4acac', .64, .02, 'tarmac'),
        ('road', '919b9b', .61, .04, 'tarmac'),
        ('walk', 'adb0a4', .87, 0, None),
        ('verge', '829183', .90, 0, None),
        ('render', 'c5bcb1', .85, 0, 'render'),
        ('siding', 'a7b3ae', .77, .12, 'metal'),
        ('roof', '75877f', .81, .10, None),
        ('hardware', '64746c', .55, .25, None),
        ('windows', '818d8c', .52, .11, None),
        ('concrete', 'a7aca6', .91, 0, None),
        ('stripe', 'c5c6b5', .85, 0, None),
    ):
        m.mat('s90_' + n, rgb, r, metal, tex)
    ground, town, kerb, trees = ('s90_yard_surface', 's90_service_buildings', 's90_access_kerbs', 's90_verge')
    def B(o, n, p, d):
        m.box(o, 's90_' + n, p, d)
    def slab(n, x0, x1, y0, y1, top):
        B(ground, n, ((x0 + x1) / 2, (y0 + y1) / 2, top - .38), (x1 - x0, y1 - y0, .76))
    # Continue the existing ground at its real edges, under the original
    # foreground rather than making a fake sky tube. Lightly raised curbs keep
    # the service lane legible and well clear of the performance.
    slab('asphalt', -48, 65, -69, -12.98, -.038)
    slab('asphalt', 15.46, 65, -12.98, 26, -.034)
    slab('verge', -48, 65, -91, -69, -.048)
    slab('verge', 15.46, 65, 26, 45, -.048)
    slab('road', -40, 54, -25.0, -19.0, -.024)
    B(kerb, 'walk', (4.0, -26.1, .010), (87.0, 1.72, .10))
    B(kerb, 'walk', (16.18, -.4, .005), (1.22, 24.7, .091))
    for k in range(14):
        B(kerb, 'stripe', (-36+k*6.15, -22.10, -.019), (2.43, .101, .007))
    for x in (-23.0, -5.2, 14.0, 35.1):
        for i in range(6):
            y = -29 + .36 * i
            B(kerb, 'concrete', (x, y, .26), (.33, .13, .52))
    def shed(x, y, w, d, h, tag):
        B(town, tag, (x, y, h / 2), (w, d, h))
        B(town, 'roof', (x, y, h + .14), (w + .28, d + .30, .28))
        B(town, 'concrete', (x, y, .28), (w + .09, d + .09, .56))
        north = y + d / 2 + .009
        west = x - w / 2 - .008
        # The silhouettes are physical buildings with inward-facing relief.
        for j in range(max(3, int(w / 2.8))):
            a = x + w * ((j + .5) / max(3, int(w / 2.8)) - .5)
            m.quad(town, 's90_windows', (a + .54, north, 1.53), (a - .54, north, 1.53),
                   (a - .54, north, 2.56), (a + .54, north, 2.56))
            B(town, 'hardware', (a, north + .059, 1.50), (1.16, .139, .051))
        for j in range(max(3, int(d / 3))):
            a = y + d * ((j + .5) / max(3, int(d / 3)) - .5)
            m.quad(town, 's90_windows', (west, a + .55, 1.53), (west, a - .55, 1.53),
                   (west, a - .55, 2.56), (west, a + .55, 2.56))
        B(town, 'hardware', (x + .21 * w, north + .028, .96), (1.22, .082, 1.92))
    blocks = [
        (-30,-42,14,10,5.1),(-13.5,-35.8,12.7,9.3,4.2),(.8,-42.2,13.4,11.3,4.6),
        (16.2,-37.4,13.8,10.6,4.3),(32.4,-40.2,14.4,11,4.7),(48.1,-40,13.4,11.7,5.6),
        (-21,-55.1,15.2,10.6,6),(-5.3,-54.4,12.1,8.4,5.2),
        (11.4,-57.3,17.1,11.2,5.8),(28,-55,13.3,9.7,5.5),
        (49,8.5,13.1,13.2,6.1),(43.0,21,13.1,10.5,5.8),(30.0,24.5,10.5,10.4,5.0),
        (60.0,-29.65,8.4,12.5,4.7),(61.3,-17.30,8.5,12.20,4.9),
    ]
    for i, vals in enumerate(blocks):
        shed(*vals, 'render' if i % 2 else 'siding')
    for x, y, h in (
        (-23.8,-32.8,3.8),(-5.1,-34,3.6),(10.2,-34.9,3.9),(23.9,-34.2,4.2),
        (38.5,-32.5,3.7),(47.0,-29.3,4.5),(40.1,11.1,4.4),(31.1,15.9,3.5),
    ):
        m.tube(trees, 's90_hardware', (x,y,0), (x,y,h*.66), .11, 6, .05)
        for k in range(2):
            z=h*(.52+.22*k)
            m.tube(trees,'s90_verge',(x,y,z),(x+.23,y-.06,z+h*.26),1.2-.25*k,7,.28)
    return m


def pages(data):
    sig, ver, length, size, kind = struct.unpack_from('<5I', data)
    if (sig, ver, length, kind) != (0x46546C67, 2, len(data), 0x4E4F534A):
        raise ValueError('invalid stage GLB')
    n, kind = struct.unpack_from('<2I', data, 20 + size)
    if kind != 0x004E4942 or n != len(data) - 28 - size:
        raise ValueError('invalid stage BIN')
    return json.loads(data[20:20 + size]), data[28 + size:]


def extend(base, extra):
    a, stem = pages(base)
    b, tail = pages(extra)
    keys = ('nodes', 'meshes', 'materials', 'accessors', 'bufferViews', 'images', 'textures')
    ofs = {k: len(a.get(k, [])) for k in keys}
    if set(b) & {'skins', 'animations', 'extensions'} or len(a['buffers']) != 1 or len(b['buffers']) != 1:
        raise ValueError('expected only a static shelter supplement')
    if {n.get('name') for n in a['nodes']} & {n.get('name') for n in b['nodes']}:
        raise ValueError('unexpected duplicate shelter node')
    for v in b['bufferViews']:
        v['byteOffset'] += len(stem)
    for v in b['accessors'] + b['images']:
        v['bufferView'] += ofs['bufferViews']
    for v in b['textures']:
        v['source'] += ofs['images']
    for v in b['materials']:
        p = v['pbrMetallicRoughness'].get('baseColorTexture')
        if p:
            p['index'] += ofs['textures']
    for v in b['nodes']:
        v['mesh'] += ofs['meshes']
    for mesh in b['meshes']:
        for p in mesh['primitives']:
            p['material'] += ofs['materials']
            p['indices'] += ofs['accessors']
            p['attributes'] = {k: i + ofs['accessors'] for k, i in p['attributes'].items()}
    for k in keys:
        a.setdefault(k, []).extend(b[k])
    a['scenes'][a.get('scene', 0)]['nodes'].extend(i + ofs['nodes'] for i in b['scenes'][0]['nodes'])
    payload = stem + tail
    a['buffers'][0]['byteLength'] = len(payload)
    head = align(js(a), b' ')
    return struct.pack('<5I', 0x46546C67, 2, 28 + len(head) + len(payload), len(head), 0x4E4F534A) + head + \
        struct.pack('<2I', len(payload), 0x004E4942) + payload


def mount(root):
    p = root / UNIT
    doc = json.loads(p.read_bytes())
    row = doc['shots'][SHOT]
    if (row['set'] != 'courtyard' or row['model'] not in (BASE, OUT)
            or row['clip'] != 'assets/visual/clips/e06_wait_observer.json'
            or row.get('stationaryPlatform') is not True
            or row['dressing'] != {'model': 'assets/visual/e06_wait_observer.glb'}
            or not (root / OUT).is_file()):
        raise ValueError('unexpected observer-camera catalog')
    row['model'] = OUT
    p.write_text(json.dumps(doc, ensure_ascii=False, separators=(',', ':'), allow_nan=False) + '\n')


if __name__ == '__main__':
    class Buffer:
        def write_bytes(self, data):
            self.data = data

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, default=ROOT)
    group = p.add_mutually_exclusive_group()
    group.add_argument('--mount', action='store_true')
    group.add_argument('--mount-only', action='store_true')
    args = p.parse_args()
    if not args.mount_only:
        extra = Buffer()
        yard().emit(extra)
        (args.root / OUT).write_bytes(extend((args.root / BASE).read_bytes(), extra.data))
    if args.mount or args.mount_only:
        mount(args.root)
