"""E04.S01 night street vanishing points, visible through real open glass.

These are textured physical blocks and street sections outside the existing
set, not a fog card/raster or a replacement for the authored car and street.
"""
from io import BytesIO
from math import sin,cos,tau
from pathlib import Path
from random import Random
import json
from PIL import Image,ImageDraw
from e03_court_model import Model

ROOT=Path(__file__).resolve().parents[2]
ASSET='assets/visual/e04_s01_rain_context.glb'
UNIT='art/units/E04.json'
SHOTS=tuple(f'E04.S01.P{i:02}'for i in range(1,7))


def texture(kind,seed):
    core={'asphalt':(66,72,78),'cement':(141,145,145),'brick':(112,91,85),'tar':(79,89,95)}[kind]
    r=Random(seed);dim=192;pixels=bytearray()
    for y in range(dim):
        for x in range(dim):
            waves=4.4*cos(x*tau/dim)+3.5*sin((x+y)*tau/dim*2)+r.randint(-8,8)
            if kind=='asphalt' and (x*29+y*67)%117<3:waves+=20
            pixels.extend(max(0,min(255,round(value+waves))) for value in core)
    im=Image.frombytes('RGB',(dim,dim),bytes(pixels));pen=ImageDraw.Draw(im)
    if kind=='brick':
        for j,y in enumerate(range(0,dim,24)):
            pen.line((0,y,dim,y),fill=(115,108,105));
            for x in range(16*(j%2),dim,32):pen.line((x,y,x,y+23),fill=(118,108,103))
    if kind=='tar':
        for p in range(0,dim,48):pen.line((p,0,p,dim),fill=(89,98,104))
    out=BytesIO();im.save(out,format='JPEG',quality=84,optimize=True)
    return 'image/jpeg',out.getvalue()


def make():
    m=Model();m.maps.update({tag:texture(tag,9656+i) for i,tag in enumerate(('asphalt','cement','brick','tar'))})
    for label,col,rough,tex in [
        ('road','c4cbd2',.34,'asphalt'),('damp','71818c',.23,None),('joint','6b747a',.65,None),
        ('curb','7c8280',.79,None),('cement','b9c9d0',.85,'cement'),('street_brick','c1b6b5',.85,'brick'),
        ('tar','929ca4',.81,'tar'),('metal','697782',.52,None),('glass','3a525c',.49,None),
        ('warm_glass','76716d',.54,None),('deep_glass','35444e',.58,None),('lane','9aa0a0',.67,None),
    ]:m.mat(label,col,rough,0,tex)
    B=m.box
    ground='e04_ctx_continuation'
    def road(x0,x1,y0,y1):
        B(ground,'road',((x0+x1)/2,(y0+y1)/2,-.18),(x1-x0,y1-y0,.316))
    # The existing set ends at ±24.5 x, ±17 y. New ground starts below
    # the edge of that concrete, never beneath the car's floor or actors.
    road(-100,100,16.98,96);road(-100,100,-90,-16.98)
    road(-100,-24.48,-16.98,16.98);road(24.48,100,-16.98,16.98)
    for y in (-7.23,-4.75,4.62,7.26,23.60):
        B(ground,'curb',(-53.7,y,.017),(52.2,.23,.081))
    for x in range(-78,-25,7):
        B(ground,'lane',(x,.16,-.014),(1.6,.062,.010))
        B(ground,'joint',(x-1.6,-4.63,.036),(.45,.19,.016))
    for i,(x,y) in enumerate([(-38,-2.62),(-30,2.52),(-50,.87),(-33,-9.6),(-39,12.2),(8.2,22.72),(-45,-20.4)]):
        w=1.8+i*.23;d=.28+i*.064
        m.quad(ground,'damp',(x-w,y-d,-.014),(x+w-.21,y-d*.75,-.014),(x+w,y+d,-.014),(x-w+.36,y+d*.64,-.014))

    def block(node,x,y,w,d,h,finish,k):
        if k in (0,2,5):
            from e04_rain_bays import block_with_reveals
            return block_with_reveals(m,node,x,y,w,d,h,finish,k)
        B(node,finish,(x,y,h/2),(w,d,h));B(node,'joint',(x,y,.39),(w+.11,d+.12,.78))
        B(node,'tar',(x,y,h+.12),(w+.26,d+.25,.25));B(node,'metal',(x+w*.21,y+d*.16,h+.51),(w*.24,d*.26,.78))
        floors=max(2,int(h/2.57));columns=max(2,int(w/2.66));sides=max(2,int(d/2.78));depth=y-d/2-.011
        for f in range(floors):
            z=1.34+2.48*f
            for i in range(columns):
                x0=x+w*((i+.5)/columns-.5);col='warm_glass' if (i*3+f+k*2)%12<2 else 'glass'
                m.quad(node,col,(x0-.57,depth,z-.56),(x0+.57,depth,z-.56),(x0+.57,depth,z+.57),(x0-.57,depth,z+.57))
                if k<6:B(node,'metal',(x0,depth-.025,z-.587),(1.23,.10,.045))
            # Both camera positions looking along the street see setbacks and
            # windows in the east-facing side, not a featureless slab edge.
            xs=x+w/2+.011
            for i in range(sides):
                y0=y+d*((i+.5)/sides-.5);col='warm_glass' if (i+f*3+k)%13<2 else 'deep_glass'
                m.quad(node,col,(xs,y0-.51,z-.53),(xs,y0+.51,z-.53),(xs,y0+.51,z+.57),(xs,y0-.51,z+.57))
        B(node,'metal',(x+w*.11,depth-.03,1.20),(1.42,.09,2.38))
    layout=(
        (-32,-11.2,11.8,11,8.9),(-32,-26.2,13,16,10.5),(-32,8.7,12.9,8.9,8.9),
        (-45,17.1,10.6,13.2,10.4),(-45,-16.4,12.1,13.0,12.0),
        (6.2,24.3,14,10.5,10.3),(21.8,28.2,13.7,13.5,12.2),
        (-56,-24.5,13,20,13.2),(-61,-3.3,12,15.0,15.5),(-61,15.3,13.5,13.5,16.3),
        (-55,32.4,11.0,20.4,17.1),(-43.7,37.6,10.4,16.0,16.8),(-70,6.6,10,7,5.6),
        (-30,38,12.1,13.1,14.4),(-7,42.4,13.7,14,16.3),
        (13.7,42.4,13.8,12.7,17.9),(36,41,17.2,16,15.1),
        (-48,-48,18,14,16),(-20,-47,17,16,14),(6,-45,15,14,12),
    )
    for i,params in enumerate(layout):
        node='e04_ctx_'+('west' if params[0]<-24 else 'north' if params[1]>15 else 'south')
        block(node,*params,'street_brick' if i%3==1 else 'cement',i)
    for x,y in [(-27.6,3.98),(-28,-4.71),(-46.2,5.51),(-52,-3.97),(-44.2,-4.6),(14.6,20.15)]:
        o='e04_ctx_street_fittings'
        m.tube(o,'metal',(x,y,0),(x,y,4.54),.069,8,.047)
        m.tube(o,'metal',(x,y,4.54),(x,y-.71,4.67),.038,8)
        B(o,'glass',(x,y-.74,4.64),(.32,.43,.102))
        B(o,'curb',(x,y,.14),(.21,.21,.28))
    from e04_rain_bays import add
    add(m)
    return m


def mount_rows(root):
    root=Path(root);path=root/UNIT
    if not (root/ASSET).is_file():raise ValueError('missing E04.S01 staged rain context')
    art=json.loads(path.read_bytes());rows=art['shots']
    for key in SHOTS:
        o=rows[key];want='rain_cabin' if int(key[-2:])%2 else 'rain_street'
        if o.get('model')!='assets/visual/e04_road.glb' or o.get('set')!=want or o.get('dressing') not in (None,{'model':ASSET}):
            raise ValueError(f'not an unchanged assigned location: {key}')
        o['dressing']={'model':ASSET}
    path.write_text(json.dumps(art,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n')


if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=ROOT)
    g=p.add_mutually_exclusive_group();g.add_argument('--mount',action='store_true');g.add_argument('--mount-only',action='store_true');a=p.parse_args()
    if not a.mount_only:
        from e04_rain_bays import pack
        make().emit(a.root/ASSET);pack(a.root/ASSET,a.root)
    if a.mount or a.mount_only:mount_rows(a.root)
