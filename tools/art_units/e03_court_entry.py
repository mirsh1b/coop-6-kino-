"""Extend only the first civic courtyard scene with two physical side wings.

World coordinates are Blender metres. Keep the existing set, prop node IDs,
textures and indices byte-for-byte; the append consists of public architecture.
"""
from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import struct

from e03_court_model import Model, align, js

WORLD = 'assets/visual/e03_court_entry.glb'
BASE = 'assets/visual/e03_court.glb'
SHOTS = tuple(f'E03.S01.P{i:02}' for i in range(1, 7))


def wings():
    m = Model()
    # Materials that share the original baked plaster, brick and steel retain
    # their existing UVs and lighting. New finishes are muted public joinery.
    for key, color, roughness, metal in (
        ('wall', 'dfd6bf', .86, 0), ('brick', '997961', .91, 0),
        ('edge', '77948b', .48, .46), ('steel', '8a9693', .42, .66),
        ('annex_foundation', '85877b', .91, 0), ('annex_roof', '5c6e66', .76, .2),
        ('annex_door', '52665e', .68, .16), ('annex_reveal', '3b4e47', .82, .05),
        ('annex_pane', '668289', .36, .34), ('annex_stone', 'a2947e', .89, 0),
    ):
        m.mat(key, color, roughness, metal)
    for sign, side in ((-1, 'west'), (1, 'east')):
        wing = f'e03_entry_{side}_wing'
        fixtures = f'e03_entry_{side}_joinery'
        # End volumes, back wall, inset court-facing masonry and continuous
        # roof make the annex a building, not a view-facing sheet.
        face, depth = 11.65, 3.22
        lo, hi, roof = -7.7, 9.16, 4.70
        mid = (lo + hi) / 2
        def box(node, mat, x0, x1, y0, y1, z0, z1):
            m.box(node, mat, (sign * (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2),
                  (x1 - x0, y1 - y0, z1 - z0))
        def band(mat, x0, x1, z0, z1):
            box(wing, mat, x0, x1, lo, hi, z0, z1)
        band('annex_foundation', face - .26, face + depth + .08, -.028, .10)
        band('wall', face + depth - .20, face + depth, .10, roof - .14)
        for a, b in ((lo, lo + .26), (hi - .26, hi)):
            box(wing, 'wall', face + .22, face + depth - .20, a, b, .10, roof - .14)
        band('annex_roof', face - .18, face + depth + .09, roof - .14, roof)
        band('annex_stone', face - .10, face + .25, 4.28, 4.44)
        band('wall', face, face + .27, 4.44, roof - .14)
        # Opposite doors differ in size and placement without becoming clues.
        dy, span = (-1.75, 2.35) if sign < 0 else (-.72, 1.72)
        portal = (dy - span / 2, dy + span / 2, .14, 2.50, 'door')
        centers = (-5.85, .67, 3.47, 6.27) if sign < 0 else (-5.47, -3.08, 2.24, 4.67, 6.94)
        openings = sorted([portal, *((y - .76, y + .76, 1.65, 3.27, 'window') for y in centers)])
        cursor = lo
        for y0, y1, z0, z1, tag in openings:
            box(wing, 'wall', face, face + .35, cursor, y0, .10, 4.28)
            box(wing, 'brick', face - .075, face + .01, cursor, y0, .105, .52)
            cursor = y1
            box(wing, 'wall', face, face + .35, y0, y1, z1, 4.28)
            box(wing, 'wall', face, face + .35, y0, y1, .10, z0)
            ym, zm = (y0 + y1) / 2, (z0 + z1) / 2
            box(fixtures, 'annex_reveal', face + .23, face + .42, y0, y1, z0, z1)
            trim = 'annex_stone' if tag == 'door' else 'edge'
            for y in (y0, y1):
                box(fixtures, trim, face - .05, face + .10, y - .073, y + .073, z0, z1 + .07)
            for z in (z0, z1):
                box(fixtures, trim, face - .12, face + .10, y0 - .092, y1 + .092, z - .05, z + .05)
            if tag == 'door':
                # Threshold, concrete landing, paired inset leaves, push bars,
                # sidelights and an overhanging metal entry canopy.
                box(fixtures, 'annex_foundation', face - .90, face + .02, y0 - .30, y1 + .30, .002, .075)
                box(fixtures, 'annex_stone', face - .51, face + .16, y0 - .16, y1 + .16, .075, .14)
                for end, start in ((ym - .016, y0 + .075), (y1 - .075, ym + .016)):
                    box(fixtures, 'annex_door', face + .085, face + .24, start, end, .19, z1 - .07)
                    box(fixtures, 'annex_pane', face + .063, face + .086, start + .11, end - .11, 1.34, 2.22)
                    box(fixtures, 'steel', face + .031, face + .065, start + .16, end - .16, 1.02, 1.051)
                box(fixtures, 'annex_roof', face - .89, face + .04, y0 - .26, y1 + .26, 2.63, 2.78)
                box(fixtures, 'steel', face - .91, face - .87, y0 - .31, y1 + .31, 2.59, 2.78)
                for y in (y0 - .12, y1 + .12):
                    m.tube(fixtures, 'steel', (sign * (face - .76), y, 2.65), (sign * face, y, 2.35), .021, 8)
            else:
                box(wing, 'brick', face - .075, face + .01, y0, y1, .105, .52)
                box(fixtures, 'annex_pane', face + .12, face + .25, y0 + .045, y1 - .045, z0 + .045, z1 - .045)
                box(fixtures, 'edge', face + .08, face + .14, ym - .027, ym + .027, z0, z1)
                box(fixtures, 'edge', face + .08, face + .14, y0, y1, zm + .22, zm + .268)
        box(wing, 'wall', face, face + .35, cursor, hi, .10, 4.28)
        box(wing, 'brick', face - .075, face + .01, cursor, hi, .105, .52)
        for y in (lo + .35, hi - .69):
            m.tube(fixtures, 'steel', (sign * (face - .14), y, .12),
                   (sign * (face - .14), y, 4.42), .044, 10)
        # A foreground curb would alter the blocking; keep this service strip
        # at the physical wing and out of paths of actors and camera alike.
        band('annex_foundation', face - .65, face - .26, .001, .042)
    return m


def read_glb(path):
    raw = Path(path).read_bytes()
    magic, version, length, size, kind = struct.unpack_from('<5I', raw)
    assert (magic, version, length, kind) == (0x46546C67, 2, len(raw), 0x4E4F534A)
    assert struct.unpack_from('<II', raw, 20 + size) == (len(raw) - 28 - size, 0x004E4942)
    return json.loads(raw[20:20 + size]), raw[28 + size:]


def build(base, output, *, addition=wings):
    with TemporaryDirectory() as d:
        piece = Path(d) / 'wings.glb'
        addition().emit(piece)
        add, wing_bytes = read_glb(piece)
    doc, old_bytes = read_glb(base)
    assert not {'images', 'textures', 'animations', 'skins'} & add.keys()
    assert len(doc['buffers']) == len(add['buffers']) == 1
    index = {x['name']: i for i, x in enumerate(doc['materials'])}
    mapped_materials = []
    for material in add['materials']:
        name = material['name']
        if name not in index:
            index[name] = len(doc['materials'])
            doc['materials'].append(material)
        mapped_materials.append(index[name])
    dn, dm, da, db = (len(doc[x]) for x in ('nodes', 'meshes', 'accessors', 'bufferViews'))
    for node in add['nodes']:
        assert node['name'].startswith('e03_entry_') and set(node) == {'name', 'mesh'}
        node['mesh'] += dm
    for mesh in add['meshes']:
        for prim in mesh['primitives']:
            prim['indices'] += da
            prim['attributes'] = {k: v + da for k, v in prim['attributes'].items()}
            prim['material'] = mapped_materials[prim['material']]
    for acc in add['accessors']:
        acc['bufferView'] += db
    for view in add['bufferViews']:
        view['byteOffset'] += len(old_bytes)
    for key in ('nodes', 'meshes', 'accessors', 'bufferViews'):
        doc[key].extend(add[key])
    doc['scenes'][doc['scene']]['nodes'].extend(i + dn for i in add['scenes'][add['scene']]['nodes'])
    payload = old_bytes + wing_bytes
    doc['buffers'][0]['byteLength'] = len(payload)
    head = align(js(doc), b' ')
    Path(output).write_bytes(struct.pack('<5I', 0x46546C67, 2, 28 + len(head) + len(payload), len(head), 0x4E4F534A)
                             + head + struct.pack('<II', len(payload), 0x004E4942) + payload)


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[2])
    options = p.parse_args()
    build(options.root / BASE, options.root / WORLD)


if __name__ == '__main__':
    main()
