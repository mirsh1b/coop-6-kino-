"""Fit the protagonist's fictional duty jacket and four already-sewn work labels.

Three existing back panels and the patrol breast window keep their exact UVs
and gain original Cyrillic police lettering. One skinned draw covers the sewn
storm facing, collar and shoulder returns. No real seal, rank badge, new prop,
partner file, old rig, facial material, clip or camera is altered.
"""
from pathlib import Path
import argparse
from collections import Counter
import io
from PIL import Image, ImageDraw, ImageFont
import hashlib
import json
import numpy as np

from glb_material_io import Glb
from real_wardrobe import add, append_material, arr

EXACT_INPUT = '44b4d8080a96c6cc2291f8f6e483fa233824174670c4f43705fa70cc57937fb2'
NODE = 'Kit_patrol_Sewn_storm_facing'


def intersect(poly, f):
    result = []
    for a, b in zip(poly[-1:] + poly[:-1], poly):
        x, y = f(a), f(b)
        if (x >= 0) != (y >= 0):
            t = x / (x - y)
            result.append(tuple((1 - t) * q + t * w for q, w in zip(a, b)))
        if y >= 0:
            result.append(b)
    return result


def facing_map():
    """Subdued dark-blue serge with separately woven narrow returns."""
    dim = 384
    y, x = np.indices((dim, dim))
    u, v = x / (dim - 1), y / (dim - 1)
    rng = np.random.default_rng(9197)
    f = rng.normal(0, .0045, u.shape)
    twill = .007 * np.sin(.79 * x + 1.11 * y) + .004 * np.sin(.94 * x - .79 * y)
    trench = -.030 * np.exp(-((u - .17) / .064) ** 2) - .042 * np.exp(-((u - .82) / .069) ** 2)
    ridge = .018 * np.exp(-((u - .51) / .164) ** 2)
    edge = (np.exp(-((u - .095) / .026) ** 2) + np.exp(-((u - .903) / .029) ** 2))
    thread = .069 * edge * (0.45 + .55 * np.maximum(0, np.cos(y * 1.11)))
    top = np.asarray([.210, .276, .317], dtype=float)
    trim = np.asarray([.229, .296, .331], dtype=float)
    base = top[None, None, :] + (trim - top)[None, None, :] * (v > .49)[..., None]
    return np.clip(base + (f + twill + trench + ridge + thread)[..., None], 0, 1)


COLORS = {'trainee':((38,54,65),(189,198,193)), 'patrol':((28,48,62),(198,205,196)),
          'elite':((34,46,50),(196,203,196))}
LABEL_FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'


def work_labels(g):
    """Reuse the four existing image slots. Fabric, stitching, wordmark and number are original."""
    names = {('Woven service back tab | '+k):('back',k) for k in COLORS}
    names['Woven service chest tab | patrol'] = ('chest','patrol')
    out = {}
    for m in g.doc['materials']:
        if m['name'] not in names:
            continue
        placement, tier = names[m['name']]
        base = m['pbrMetallicRoughness']['baseColorTexture']['index']
        source = g.source_for(base)
        w,h = source.size
        assert (w,h) == ((576,192) if placement=='back' else (384,320))
        col,ink = COLORS[tier]
        y,x = np.indices((h,w))
        rng = np.random.default_rng(5209)
        fiber = (1.35*np.sin(1.71*x+.31*y)+1.55*np.sin(1.64*y-.20*x)+rng.normal(0,.64,(h,w)))
        im = Image.fromarray(np.uint8(np.rint(np.clip(np.array(col)+fiber[:,:,None],0,255))))
        draw = ImageDraw.Draw(im)
        # One application-neutral fictional pattern, no copied state emblems or real unit marks.
        draw.rounded_rectangle((7,7,w-8,h-8),radius=13,outline=(91,106,112),width=4)
        for xx in range(21,w-21,10):
            for yy in (17,h-18): draw.line((xx,yy,xx+4,yy),fill=(110,124,125),width=2)
        for yy in range(27,h-25,10):
            for xx in (17,w-18): draw.line((xx,yy,xx,yy+4),fill=(110,124,125),width=2)
        def line(word,cy,room,max_height,fill):
            # Centre the actual ink bounds (not a font ascender), with the large word dominant.
            for sz in range(180,7,-1):
                font=ImageFont.truetype(LABEL_FONT,sz)
                l,t,r,b=draw.textbbox((0,0),word,font=font)
                if r-l<=room and b-t<=max_height: break
            draw.text(((w-(r-l))/2-l,cy-(b-t)/2-t),word,font=font,fill=fill)
        if placement=='back':
            line('ПОЛИЦИЯ',h*.505,w*.90,h*.53,ink)
        else:
            line('ПОЛИЦИЯ',h*.345,w*.855,h*.235,ink)
            draw.line((w*.20,h*.525,w*.80,h*.525),fill=(101,120,125),width=3)
            line('ПАТРУЛЬ 52',h*.685,w*.76,h*.164,(169,187,190))
        outbuf=io.BytesIO()
        im.save(outbuf,'JPEG',quality=92,optimize=True,subsampling=0)
        idx=g.replace_albedo(base,outbuf.getvalue(),'image/jpeg',g.doc['images'][g.doc['textures'][base]['source']]['name'])
        assert idx==base,'do not allocate a second texture for the existing label'
        out[m['name']]={'pixels':[w,h],'textureSlot':idx}
    assert set(out)==set(names)
    return out


def regions():
    x = lambda q: q[0][0]
    y = lambda q: q[0][1]
    z = lambda q: q[0][2]
    n = lambda q: q[1]
    # The facing stays in the opening between the two former carrier sides.
    rg = [('front', 'Kit_patrol_Jacket', (
        lambda q: x(q) + .0195, lambda q: .0200 - x(q),
        lambda q: y(q) - 1.011, lambda q: 1.343 - y(q),
        lambda q: z(q) - .077, lambda q: n(q)[2] - .36),
        lambda p: ((p[0] + .0195) / .0395, (p[1] - 1.011) / .332 * .47 + .012), .0038)]
    # External lower collar return, below the original binding.
    rg.append(('collar', 'Kit_patrol_Collar', (
        lambda q: y(q) - 1.382, lambda q: 1.394 - y(q),
        lambda q: z(q) + .009, lambda q: n(q)[0] * x(q) + n(q)[2] * (z(q) - .007) - .013),
        lambda p: ((p[1] - 1.382) / .012, .52 + .18 * (p[0] + .098) / .196), .0027))
    for sign, side in ((-1, 'right'), (1, 'left')):
        w = lambda p, sign=sign: 1.373 - .29 * (sign * p[0] - .142)
        rg.append(('shoulder_' + side, 'Kit_patrol_Coach_yoke', (
            lambda q, sign=sign: sign * x(q) - .145,
            lambda q, sign=sign: .245 - sign * x(q),
            lambda q, w=w: y(q) - w(q[0]) + .0085,
            lambda q, w=w: w(q[0]) + .0085 - y(q),
            lambda q: z(q) + .006,
            lambda q: n(q)[2] + .32 * n(q)[1] - .25),
            lambda p, w=w, sign=sign: ((p[1] - w(p) + .0085) / .017,
                                       .727 + .25 * (sign * p[0] - .145) / .10), .0030))
    return rg


def make(g):
    d = g.doc
    orig = {n['name']: (i,n) for i,n in enumerate(d['nodes']) if 'name' in n}
    if NODE in orig:
        raise ValueError('facing already present')
    vertices, normals, uvs, joints, weights, faces = [], [], [], [], [], []
    support = []
    total = Counter()
    carriers = set()
    for part, name, planes, uv, lift in regions():
        node_index, node = orig[name]
        parents = [i for i,n in enumerate(d['nodes']) if node_index in n.get('children', [])]
        assert len(parents) == 1
        carriers.add((parents[0],node['skin']))
        assert not set(node) & {'translation','rotation','scale','matrix'}
        mesh = d['meshes'][node['mesh']]
        primitive, = mesh['primitives']
        attr = primitive['attributes']
        P, N, J, W = [arr(g, attr[k]) for k in ('POSITION', 'NORMAL','JOINTS_0','WEIGHTS_0')]
        idx = arr(g, primitive['indices']).reshape(-1, 3)
        basis = np.eye(3)
        for tri in idx:
            sides = P[tri]
            face = np.cross(sides[1] - sides[0], sides[2] - sides[0])
            length = np.linalg.norm(face)
            if length < 1e-10:
                continue
            face /= length
            center = sides.mean(axis=0)
            # Do not sew on internal lining facets: Blender can give a shared
            # seam vertex an outward smooth normal even on an inward triangle.
            if np.dot(face,N[tri].mean(axis=0)) < .15:
                continue
            if (part == 'front' and face[2] < .24 or
                    part == 'collar' and (face[0]*center[0]+face[2]*(center[2]-.007)) < .012 or
                    part.startswith('shoulder') and face[2]+.32*face[1] < .18):
                continue
            contour = [(P[i].astype(float),N[i].astype(float), b) for i,b in zip(tri,basis)]
            for f in planes:
                if max(f(q) for q in contour) < 0:
                    contour = []
                    break
                contour = intersect(contour,f)
                if len(contour) < 3:
                    break
            if len(contour) < 3:
                continue
            begin = len(vertices)
            for p,n,b in contour:
                u,v = uv(p)
                n /= max(1e-8, np.linalg.norm(n))
                hi = lift * (.66 + .34 * np.exp(-((u - .53) / .19) ** 2))
                mix = Counter()
                for old, z in zip(tri,b):
                    for j, w in zip(J[old],W[old]):
                        if w > 0 and z > 0:
                            mix[int(j)] += float(z*w)
                picked = sorted(mix.items(), key=lambda q:(-q[1],q[0]))[:4]
                summed = sum(w for _,w in picked)
                assert summed >= .990
                vertices.append(p + hi * n)
                normals.append(n)
                uvs.append((np.clip(u,0,1),np.clip(v,0,1)))
                joints.append([j for j,_ in picked] + [0] * (4 - len(picked)))
                weights.append([w / summed for _,w in picked] + [0.] * (4 - len(picked)))
                support.append(dict(part=part, carrier=name, of=[int(i) for i in tri], ratio=b.tolist()))
            for i in range(1,len(contour)-1):
                area=np.linalg.norm(np.cross(vertices[begin+i]-vertices[begin],vertices[begin+i+1]-vertices[begin]))
                if area > 1e-9:
                    faces.extend((begin,begin+i,begin+i+1))
                    total[part] += 1
    assert len(carriers) == 1 and len(total) == 4 and 80 < len(faces)//3 <= 720,(carriers,total)
    # Adjacent clipped faces sometimes describe the same sewn vertex twice.
    # Weld exact render/skin attributes only; the original jacket is untouched.
    unique, used, mapped = {}, [], []
    for i in faces:
        key = (tuple(round(float(x),8) for x in (*vertices[i],*normals[i],*uvs[i],*weights[i])),
               tuple(joints[i]))
        if key not in unique:
            unique[key] = len(used)
            used.append(i)
        mapped.append(unique[key])
    vertices, normals, uvs, joints, weights, support = (
        [values[i] for i in used] for values in (vertices,normals,uvs,joints,weights,support))
    faces = mapped
    parent,skin = next(iter(carriers))
    mat,_ = append_material(g,'Turned serge | tailored patrol facing',facing_map(),.89)
    attrs = {k:add(g,x,component,typ,34962) for k,x,component,typ in (
        ('POSITION',vertices,5126,'VEC3'),('NORMAL',normals,5126,'VEC3'),('TEXCOORD_0',uvs,5126,'VEC2'),
        ('JOINTS_0',joints,5123,'VEC4'),('WEIGHTS_0',weights,5126,'VEC4'))}
    mesh = len(d['meshes'])
    d['meshes'].append(dict(name=NODE,primitives=[
        dict(attributes=attrs,indices=add(g,faces,5123,'SCALAR',34963),material=mat)]))
    d['nodes'][parent]['children'].append(len(d['nodes']))
    d['nodes'].append(dict(name=NODE,mesh=mesh,skin=skin))
    return {'vertexSupport':support,'triangles':dict(total),'vertexCount':len(vertices),'skin':skin}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--support',type=Path,required=True,help='offline test-only support map; never package')
    a = p.parse_args()
    if len({a.source.resolve(),a.output.resolve(),a.support.resolve()}) != 3:
        raise ValueError('keep the approved model, proposed layer, and offline proof separate')
    raw = a.source.read_bytes()
    if hashlib.sha256(raw).hexdigest() != EXACT_INPUT:
        raise ValueError('require the exact canonical V11 actor01')
    g = Glb(raw)
    proof = make(g)
    proof['labels'] = work_labels(g)
    a.output.write_bytes(g.finish())
    a.support.write_text(json.dumps(proof,separators=(',',':'),allow_nan=False)+'\n')
    print(json.dumps({k:v for k,v in proof.items()if k!='vertexSupport'}))


if __name__ == '__main__':
    main()
