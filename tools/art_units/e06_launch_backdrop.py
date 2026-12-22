"""E06.S05 quay and basin continuation for four existing, permitted plans.

The original launch, deck, props, texture data, actor placements and private
quay dressing are untouched. Append new stage-local physical shore context to
an exact copy of the original meter-space set; no sky-enclosing polygon.
"""
from io import BytesIO
from math import sin,cos,tau
from pathlib import Path
from random import Random
import json,struct
from PIL import Image,ImageDraw
from e03_court_model import Model,align,js

ROOT=Path(__file__).resolve().parents[2]
BASE='assets/visual/e06_launch.glb'
ASSET='assets/visual/e06_s05_basin.glb'
UNIT='art/units/E06.json'
SHOTS=tuple(f'E06.S05.P{i:02}'for i in range(7,11))


def texture(kind,seed):
    rgb={'stone':(144,143,131),'brick':(145,119,107),'iron':(114,125,124),'water':(103,131,135)}[kind]
    dim=192;rng=Random(seed);data=bytearray()
    for y in range(dim):
        for x in range(dim):
            v=3*cos(x*tau/dim)+4*sin((x+y)*tau/dim*2)+rng.randrange(-5,6)
            if kind=='water':v+=5*sin((y+1.6*sin(x*tau/dim))*tau/dim*4)
            data.extend(max(0,min(255,round(value+v)))for value in rgb)
    im=Image.frombytes('RGB',(dim,dim),bytes(data));d=ImageDraw.Draw(im)
    if kind=='brick':
        for j,y in enumerate(range(0,dim,24)):
            d.line((0,y,dim,y),fill=(156,146,136))
            for x in range(16*(j%2),dim,32):d.line((x,y,x,y+23),fill=(155,145,131))
    if kind=='iron':
        for x in range(0,dim,32):d.line((x,0,x,dim),fill=(101,115,114))
    fl=BytesIO();im.save(fl,format='JPEG',quality=84,optimize=True);return 'image/jpeg',fl.getvalue()


def make():
    m=Model();m.maps.update({tag:texture(tag,280+i) for i,tag in enumerate(('stone','brick','iron','water'))})
    for tag,color,rough,metal,tex in [
        ('sea','718e93',.27,.09,'water'),('sea_crease','9baaad',.30,.07,None),
        ('concrete','c4c1b4',.87,0,'stone'),('embankment','a0a9a0',.91,0,'stone'),
        ('quay_edge','737c77',.78,.11,None),('shed_brick','d0c0b9',.85,0,'brick'),
        ('shed_steel','a6b0af',.70,.22,'iron'),('coping','738281',.78,.11,None),
        ('window','6f8b92',.52,.04,None),('recess','515c5d',.87,0,None),('grass','79897c',.97,0,None),
    ]:m.mat(tag,color,rough,metal,tex)
    B=m.box
    ground='basin_new_banks'
    def slab(x0,x1,y0,y1,z=.0):
        B(ground,'concrete',((x0+x1)/2,(y0+y1)/2,z-.38),(x1-x0,y1-y0,.76))
    # Keep the original open strip behind the floating wooden quay. The
    # raised apron starts where the existing western water surface ends.
    slab(-76,-8.04,-92,91,-.017)
    slab(-8.04,102,-96,-44.0,-.015);slab(-8.04,102,38.2,96,-.012)
    slab(41.55,102,-44.0,38.2,-.019)
    for x0,x1,y in [(-8.04,102,-44),(-8.04,102,38.2)]:
        B(ground,'quay_edge',((x0+x1)/2,y,-.24),(x1-x0,.18,.55))
    B(ground,'quay_edge',(-8.17,-2.95,-.26),(.17,82.07,.51))
    B(ground,'quay_edge',(41.53,-2.95,-.26),(.17,82.07,.51))
    for i in range(13):
        y=-45+i*7.9
        if -7.5<y<8:continue
        B(ground,'quay_edge',(-9.4,y,-.012),(.021,7.83,.012))

    def water(x0,x1,y0,y1,nx,ny,level=-.658):
        # A low-amplitude physical water mesh continues beyond the original
        # triangulated harbor patch. None intersects the playable boat surface.
        for i in range(nx):
            for j in range(ny):
                xx=x0+(x1-x0)*i/nx;xy=x0+(x1-x0)*(i+1)/nx
                yy=y0+(y1-y0)*j/ny;yx=y0+(y1-y0)*(j+1)/ny
                def v(x,y):return(x,y,level+.009*sin(x*.31+y*.69)*cos(y*.27-x*.52))
                m.quad('basin_water_continuation','sea',v(xx,yy),v(xy,yy),v(xy,yx),v(xx,yx))
    water(-8.04,41.55,-44,-16.45,14,9,-.74)
    water(-8.04,41.55,32.74,38.2,14,4,-.74)
    water(39.50,41.55,-16.45,32.74,3,14,-.74)
    for x,y,w in [(-5.8,-27,2.9),(4,-27,4.7),(14,-25,7),(27,-23,6),(15,35.6,6),(-1,34,4),(27,34.9,5),(40,-8,1.3)]:
        m.quad('basin_water_continuation','sea_crease',(x-w/2,y,-.728),(x+w/2,y+.08,-.728),
               (x+w/2-.23,y+.15,-.728),(x-w/2+.24,y+.093,-.728))

    def shed(node,x,y,w,d,h,tag,i):
        B(node,tag,(x,y,h/2),(w,d,h));B(node,'recess',(x,y,.41),(w+.11,d+.1,.82))
        B(node,'coping',(x,y,h+.12),(w+.29,d+.31,.24))
        B(node,'shed_steel',(x+w*.15,y+d*.17,h+.59),(w*.23,d*.21,.92))
        face=y-d/2-.009;east=x+w/2+.009
        for f in range(max(1,int(h/2.5))):
            z=1.36+2.42*f
            for k in range(max(3,int(w/2.9))):
                cx=x+w*((k+.5)/max(3,int(w/2.9))-.5)
                m.quad(node,'window',(cx-.56,face,z-.55),(cx+.56,face,z-.55),(cx+.56,face,z+.59),(cx-.56,face,z+.59))
                if i<7:B(node,'coping',(cx,face-.043,z-.565),(1.2,.135,.054))
            for k in range(max(2,int(d/3.3))):
                cy=y+d*((k+.5)/max(2,int(d/3.3))-.5)
                m.quad(node,'window',(east,cy-.46,z-.51),(east,cy+.46,z-.51),(east,cy+.46,z+.59),(east,cy-.46,z+.59))
        B(node,'recess',(x+w*.17,face-.039,1.08),(1.52,.11,2.1))
    layout=(
        (-14.6,-40,9.3,13.7,7.7),(-14.2,-25,8.5,12.2,7.5),(-15.3,-11.2,11.1,10.8,7.4),
        (-15.3,1.9,10.3,11.2,8.3),(-16.1,15.2,8.7,11.0,7.7),(-15.6,28.6,11.3,11.5,8.8),
        (-14.9,42.6,9.3,13.7,9.1),
        (5.0,-52.7,12.9,10.8,8.2),(20.3,-52.6,14.4,11.8,8.4),(36.7,-52.8,14.4,12.6,9.2),
        (-7.3,48,9.4,9.6,8.6),(5.1,45.8,13.7,10.7,9.1),(21.8,45.6,16.3,9.8,11.2),(39.1,47.5,15.1,12.1,9.6),(-1.85,62.2,12.2,10.6,10.4),
        (49.8,-49.4,12.7,9.0,9.1),(50,-35,12.3,14.1,9.8),(51,-18.5,13.3,14.3,9.4),(50.5,-1.2,12.8,15.4,10.1),
        (50.0,17.4,14.7,15.3,10.8),(53.1,33.4,13.9,14.8,10.6),(61.8,58.8,12.7,12.4,10.5),
        (-29.1,-40,15,20,12.8),(-29,4.4,13,13.8,12.3),(-30.8,24.3,13.8,17.2,13.2),
    )
    for i,v in enumerate(layout):
        node='basin_new_'+('west' if v[0]<0 else 'east' if v[0]>40 else 'north' if v[1]>0 else 'south')
        shed(node,*v,'shed_brick' if i%3==1 else 'shed_steel' if i%3==2 else 'embankment',i)
    for x,y,k in [(-7.3,-22,1),(-7.3,15,0),(-7.3,32,1),(39.6,-31.6,0),(39.6,30,1),(29.2,37.3,1),(15.1,37.3,0),(3.3,37.3,1)]:
        z=-.40 if x>38 else 0;node='basin_new_fittings'
        m.tube(node,'coping',(x,y,z),(x,y,z+.74+k*.19),.115,8,.090)
        B(node,'coping',(x,y,z+.16),(.42,.43,.09))
    return m


def chunks(raw):
    signature,version,full,size,kind=struct.unpack_from('<5I',raw)
    if (signature,version,full,kind)!=(0x46546C67,2,len(raw),0x4E4F534A):raise ValueError('invalid GLB')
    n,kind=struct.unpack_from('<2I',raw,20+size)
    if kind!=0x004E4942 or n!=len(raw)-28-size:raise ValueError('invalid GLB payload')
    return json.loads(raw[20:20+size]),raw[28+size:]


def smooth_launch_water(doc, blob):
    """Weld lighting only, not topology: Blender exported independent normals per wave cell.

    Identical coordinates on opposite sides of a water-cell boundary must reflect
    the same light. Adjacent sampled cells contribute equally; the original hull
    geometry, silhouettes, glazing, UVs, crests and even seam vertices are kept.
    """
    import math
    n,=[n for n in doc['nodes'] if n.get('name')=='water_surface__Water']
    prim,=doc['meshes'][n['mesh']]['primitives']
    def floats(label):
        acc=doc['accessors'][prim['attributes'][label]];v=doc['bufferViews'][acc['bufferView']]
        if acc['type']!='VEC3' or acc['componentType']!=5126 or v.get('byteStride',12)!=12 or v['buffer']!=0:
            raise ValueError('unexpected water vertex layout')
        off=acc.get('byteOffset',0)+v.get('byteOffset',0)
        return off,acc['count'],struct.iter_unpack('<3f',memoryview(blob)[off:off+12*acc['count']])
    _,ct,positions=floats('POSITION');off,norm_count,normals=floats('NORMAL')
    if ct!=norm_count:raise ValueError('incomplete water normals')
    keys=[];cells={}
    for xyz,nrm in zip(positions,normals):
        keys.append(xyz);cells.setdefault(xyz,set()).add(nrm)
    smoothed={}
    for key,ns in cells.items():
        # Stable accumulation, independent of Python set order.
        x,y,z=map(sum,zip(*sorted(ns)));d=math.sqrt(x*x+y*y+z*z)
        if not d or y<=0:raise ValueError('incorrect water winding')
        smoothed[key]=struct.pack('<3f',x/d,y/d,z/d)
    out=bytearray(blob)
    out[off:off+12*ct]=b''.join(smoothed[key] for key in keys)
    return bytes(out)


def extend(base,extra):
    a,data=chunks(base);b,append=chunks(extra)
    data=smooth_launch_water(a,data)
    if any(k in b for k in ('extensions','animations','cameras','skins')) or len(a['buffers'])!=1 or len(b['buffers'])!=1:
        raise ValueError('new launch environment must be plain static GLB')
    names={q.get('name')for q in a['nodes']}
    if any(q.get('name')in names for q in b['nodes']):raise ValueError('duplicate launch-stage node')
    fields=('bufferViews','accessors','materials','meshes','nodes','textures','images','samplers')
    offset={k:len(a.get(k,[]))for k in fields}
    for z in b['bufferViews']:z['byteOffset']=z.get('byteOffset',0)+len(data)
    for z in b['accessors']:z['bufferView']+=offset['bufferViews']
    for z in b.get('images',[]):z['bufferView']+=offset['bufferViews']
    for z in b.get('textures',[]):
        z['source']+=offset['images']
        if 'sampler'in z:z['sampler']+=offset['samplers']
    for z in b['materials']:
        pbr=z['pbrMetallicRoughness']
        if 'baseColorTexture'in pbr:pbr['baseColorTexture']['index']+=offset['textures']
    for m in b['meshes']:
        for p in m['primitives']:
            p['material']+=offset['materials'];p['indices']+=offset['accessors']
            p['attributes']={k:i+offset['accessors']for k,i in p['attributes'].items()}
    for z in b['nodes']:
        z['mesh']+=offset['meshes']
        if 'children'in z:z['children']=[k+offset['nodes']for k in z['children']]
    for k in fields:
        if k in b:a.setdefault(k,[]).extend(b[k])
    a['scenes'][a.get('scene',0)]['nodes'].extend(i+offset['nodes']for i in b['scenes'][b.get('scene',0)]['nodes'])
    blob=data+append;a['buffers'][0]['byteLength']=len(blob);head=align(js(a),b' ')
    return struct.pack('<5I',0x46546C67,2,28+len(head)+len(blob),len(head),0x4E4F534A)+head+struct.pack('<2I',len(blob),0x004E4942)+blob


def mount_rows(root):
    root=Path(root);path=root/UNIT
    if not (root/ASSET).is_file():raise ValueError('missing E06.S05 staged basin')
    art=json.loads(path.read_bytes());rows=art['shots']
    for key in SHOTS:
        o=rows[key];expected={'model':'assets/visual/e06_quay_outbox.glb'} if int(key[-2:]) in (7,8) else None
        if o.get('model')not in (BASE,ASSET) or o.get('set')!='e06_launch' or o.get('dressing')!=expected:
            raise ValueError(f'not an unchanged assigned launch location: {key}')
        o['model']=ASSET
    path.write_text(json.dumps(art,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n')


if __name__=='__main__':
    import argparse
    class InMemory:
        def write_bytes(self,data):self.value=data
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=ROOT)
    group=p.add_mutually_exclusive_group();group.add_argument('--mount',action='store_true');group.add_argument('--mount-only',action='store_true');a=p.parse_args()
    if not a.mount_only:
        part=InMemory();make().emit(part)
        (a.root/ASSET).write_bytes(extend((a.root/BASE).read_bytes(),part.value))
    if a.mount or a.mount_only:mount_rows(a.root)
