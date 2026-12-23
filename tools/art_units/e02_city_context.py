"""Generate the distant physical streets around the existing E02 courtyard.

No background billboard, new characters, labels or shared render changes. All
geometry starts outside the original playable marks and uses original procedural
surfaces. Rebuild with the packaged Python authoring dependencies, from source.
"""
from io import BytesIO
from math import cos, sin, tau
from pathlib import Path
from random import Random
import json
from PIL import Image, ImageDraw

from e03_court_model import Model

ROOT=Path(__file__).resolve().parents[2]
ASSET='assets/visual/e02_s01_city_context.glb'
SHOTS=tuple(f'E02.S01.P{i:02}' for i in range(1,7))+('E02.S02.P01','E02.S02.P02')


def texture(seed, kind):
    rng=Random(seed)
    width=192
    datum={
        'render': (174, 170, 155),
        'road': (103, 106, 105),
        'roof': (115, 113, 109),
        'brick': (147, 118, 101),
    }[kind]
    pixels=bytearray()
    for y in range(width):
        for x in range(width):
            shade=2.7*sin(x*tau/width*2.0)+3.5*sin(y*tau/width*3.0)+rng.randrange(-7,8)
            if kind=='road' and (x*29+y*67)%123<2:shade+=22
            pixels.extend(max(0,min(255,round(value+shade))) for value in datum)
    image=Image.frombytes('RGB',(width,width),bytes(pixels)); pen=ImageDraw.Draw(image)
    if kind=='brick':
        for row,y in enumerate(range(0,width,24)):
            pen.line((0,y,width,y),fill=(156,145,129))
            for x in range(16*(row%2),width,32):pen.line((x,y,x,y+23),fill=(155,145,131))
    elif kind=='roof':
        for k in range(0,width,48):pen.line((k,0,k,width),fill=(122,121,117))
    out=BytesIO();image.save(out,format='JPEG',quality=84,optimize=True)
    return 'image/jpeg',out.getvalue()


def make():
    m=Model();m.maps.update({kind:texture(i+518,kind) for i,kind in enumerate(('render','road','roof','brick'))})
    for name,color,rough,mapping in [
        ('paving','c1c6c6',.94,'road'), ('curb','898880',.93,None),
        ('stucco_warm','dbd2c2',.89,'render'), ('stucco_cold','bbcbd1',.84,'render'),
        ('brick','d7c6bb',.88,'brick'), ('roof','8d9297',.91,'roof'),
        ('jamb','7d8587',.91,None),('glass_blue','4a6066',.57,None),
        ('glass_muted','69726e',.67,None),('foliage','617363',.91,None),('bark','62645c',.97,None),
    ]:m.mat(name,color,rough,0,mapping)
    def box(node,mat,p,d):m.box(node,mat,p,d)
    def strip(x0,x1,y0,y1):
        # Original pavement ends at x ±21 and y ±20.5, z=-.01. Outer town
        # paving joins below the boundary with no coplanar overlap.
        box('city_far_pavement','paving',((x0+x1)/2,(y0+y1)/2,-.18),(x1-x0,y1-y0,.316))
    strip(-96,96,20.49,96);strip(-96,-20.99,-82,20.49)
    strip(20.99,96,-82,20.49);strip(-20.99,20.99,-82,-20.49)
    for y in (22.68,27.18,49.10,55.70):
        box('city_far_pavement','curb',(0,y,-.002),(130,.24,.055))
    for x in (-25.36,-22.05,22.05,25.36):
        box('city_far_pavement','curb',(x,7.8,-.002),(.21,60,.055))

    def block(node, x,y,w,d,h,wall,group):
        # Three-dimensional shells, recessed glazing, banded plinths and real
        # roof volumes. Each distant sector is batched by finish, not a skyline
        # plane. Narrow dark alleys reveal the deeper layer instead of a void.
        box(node,wall,(x,y,h/2),(w,d,h))
        box(node,'jamb',(x,y,.27),(w+.11,d+.11,.57))
        box(node,'roof',(x,y,h+.12),(w+.32,d+.34,.26))
        box(node,wall,(x+w*.21,y+d*.17,h+.65),(w*.23,d*.30,1.08))
        levels=max(1,int((h-.65)/2.62)); cols=max(3,int(w/2.68))
        for level in range(levels):
            z=1.48+level*2.55
            for c in range(cols):
                k=x+w*((c+.5)/cols-.5)
                color='glass_muted' if (group+c*3+level*5)%9<2 else 'glass_blue'
                # Actual inset faces (single opaque mesh surface), small lintel
                # volumes catch directional light without adding fake bloom.
                t=y-d/2-.012; ww=1.18 if c%3 else .96
                m.quad(node,color,(k-ww/2,t,z-.67),(k+ww/2,t,z-.67),(k+ww/2,t,z+.67),(k-ww/2,t,z+.67))
                if group<7:box(node,'jamb',(k,t-.03,z-.69),(ww+.12,.11,.08))
            if abs(x)>17:
                xside=x-w/2-.012 if x>0 else x+w/2+.012
                p0,p1=(1,-1) if x>0 else (-1,1)
                for j in range(max(2,round(d/3.5))):
                    cy=y+d*((j+.5)/max(2,round(d/3.5))-.5)
                    m.quad(node,'glass_blue',(xside,cy+p0*.53,z-.59),(xside,cy+p1*.53,z-.59),
                           (xside,cy+p1*.53,z+.59),(xside,cy+p0*.53,z+.59))
        box(node,'jamb',(x-.28*w,y-d/2-.028,1.03),(1.24,.13,2.1))

    layout=(
        (-31,16,11,16,10.4),(-24,30,10,9,13.7),(-10,34,13,9,12.9),
        (6,34,14,9,13.8),(21,30,11,10,11.3),(34,22,12,16,12.2),
        (37,1,13,19,10.8),(-34,-6,12,15,11.9),
        (-55,47,19,14,16.9),(-33,50,18,16,19.5),(-12,47,18,13,15.9),
        (10,48,18,15,19.2),(32,49,19,13,16.7),(54,45,19,15,18.3),
        (61,18,16,17,14.4),(-58,17,16,19,16.6),(59,-15,17,18,14.3),(-54,-18,17,16,13.9),
    )
    for i,params in enumerate(layout):
        batch='city_'+('west' if params[0]<-16 else 'east' if params[0]>16 else 'north')
        block(batch,*params,('stucco_warm','stucco_cold','brick')[i%3],i)

    for i,(x,y) in enumerate([(-23.3,25.7),(20.95,29.9),(22.5,34.3),(-24.4,11.5),(24.4,12.3),
                              (-29.2,38.5),(11.5,42.2),(-9.8,43.0),(24.2,-4.7),(-25.8,-4.0)]):
        node='city_far_planting';m.tube(node,'bark',(x,y,0),(x+.10,y,3.8),.12,8,.07)
        for j in range(3):
            z=2.6+j*.61;r=1.28-j*.20;dx=.24*cos(j+i);dy=.22*sin(j+i)
            m.tube(node,'foliage',(x+dx,y+dy,z-.61),(x+dx,y+dy,z+.70),r,10,r*.55)
    return m


def mount_rows(root):
    root=Path(root)
    if not (root/ASSET).is_file():raise ValueError('missing staged courtyard city context')
    catalogue=root/'art/catalog.json';data=json.loads(catalogue.read_bytes())
    for key in SHOTS:
        row=data['shots'][key]
        scoped={'E02.S01.P05':'e02_s01_intercom_elapsed','E02.S01.P06':'e02_s01_truck_clock'}.get(key)
        if scoped and row.get('model')=='assets/visual/e02_s03_neutral_yard.glb' and row.get('dressing')=={'model':'assets/visual/'+scoped+'.glb'}:continue
        if row.get('model') not in ('assets/visual/set06.glb','assets/visual/e02_s03_neutral_yard.glb') or row.get('dressing') not in (None, {'model':ASSET}):
            raise ValueError(f'not the assigned unmodified courtyard: {key}')
        row['dressing']={'model':ASSET}
    catalogue.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n')


def emit(root=ROOT, mount=False):
    root=Path(root)
    make().emit(root/ASSET)
    if mount:mount_rows(root)


if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=ROOT)
    group=p.add_mutually_exclusive_group();group.add_argument('--mount',action='store_true');group.add_argument('--mount-only',action='store_true');a=p.parse_args()
    if a.mount_only:mount_rows(a.root)
    else:emit(a.root,a.mount)
