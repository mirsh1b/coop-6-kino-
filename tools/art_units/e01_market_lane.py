"""Local west return behind the market in E01.S02 and E01.S06; original metre-scale scenery, embedded materials.

The playable work island, people, cameras, clocks and existing square are unchanged.
There is a real aisle past the stalls, instead of closing the sky with a large plane.
"""
from pathlib import Path
import argparse,json,math
from e03_court_model import Model,ROOT
from e02_city_context import texture

ASSET='assets/visual/e01_public_market_lane.glb'
SHOTS=tuple(f'E01.S06.P{i:02}' for i in range(1,13))
# All four lawful scene-02 arrivals reference the same two public exterior shots.
ARRIVAL=('E01.S01.P06','E01.S01.P07')

def make():
    m=Model();m.maps.update({k:texture(seed,k) for k,seed in [('brick',710),('render',711),('road',712),('roof',713)]})
    for key,col,r,metal,tex in (
        ('roughwall','efe1cb',.89,0,'render'), ('brickwork','b69e89',.91,0,'brick'),
        ('paving','dbd2c7',.96,0,'road'), ('zinc','bdc7be',.67,.24,'roof'),
        ('cement','aca99e',.93,0,None),('deep','403e37',.91,0,None),('beam','55605d',.73,.27,None),
        ('wind','74908e',.52,.12,None),('slate','586c6c',.68,.14,None),('frame','afa793',.86,0,None),
        ('wares','b3986f',.90,0,None),('door','556963',.83,.07,None),('drain','696f63',.68,.45,None),
        ('soffit','cfc8af',.81,0,None),('warm','e2c48e',.76,0,None),('roofmat','a5a29b',.90,0,'roof'),
    ):m.mat(key,col,r,metal,tex)
    def b(mat,x,y,z,dx,dy,dz):m.box('market_west_return',mat,(x,y,z),(dx,dy,dz))
    def t(mat,a,b,r=.04,n=7):m.tube('market_west_return',mat,a,b,r,n)
    # The original asphalt slab ends at x=-22.5. Only this narrow outside patch
    # extends it; the irregular standing area and its marks remain untouched.
    b('paving',-26.55,-.2,-.130,8.2,32,.20)
    b('cement',-17.40,1.30,.074,2.50,25.9,.15)
    b('frame',-16.10,1.30,.057,.10,25.9,.114)
    for y in range(-10,14,2):b('slate',-17.39,y,.150,2.40,.021,.008)
    # A thin drainage course and sparse protectors articulate the old car park edge.
    for y in (-7.7,.1,8.4):
        b('drain',-15.91,y,.014,.20,.71,.027)
        for k in range(5):b('deep',-15.91,y-.28+.14*k,.029,.14,.037,.006)
    for y in (-9.8,-3.3,4.35,11.7):
        t('beam',(-16.53,y,.15),(-16.53,y,.88),.071,9)
        b('soffit',-16.53,y,.77,.148,.148,.069)
    # A shallow two-storey market office, with bays cut out of its wall. The
    # mullions, inner rooms, stock and unlit rear surfaces are metres apart.
    x=-19.12;y0=-10.70;dy=2.90;nb=5;y1=y0+dy*nb;h=7.20
    b('brickwork',x-3.72,(y0+y1)/2,h/2,.27,dy*nb,h)
    for y in (y0,y1):b('brickwork',x-1.83,y,h/2,3.98,.29,h)
    b('cement',x-.09,(y0+y1)/2,.40,.39,y1-y0,.80)
    b('brickwork',x-.09,(y0+y1)/2,3.36,.38,y1-y0,.88)
    b('roughwall',x-.09,(y0+y1)/2,6.42,.40,y1-y0,1.05)
    b('roofmat',x-1.84,(y0+y1)/2,7.045,4.14,y1-y0+.36,.26)
    b('zinc',x+.19,(y0+y1)/2,6.93,.18,y1-y0+.44,.16)
    b('deep',x-2.0,(y0+y1)/2,4.05,3.55,y1-y0,.18)
    for i in range(nb):
        y=y0+(i+.5)*dy
        for z in (1.84,4.99):
            b('brickwork' if z<2 else 'roughwall',x-.08,y-dy/2,z,.36,.51,2.40)
            b('beam',x-.09,y,z,.114,.05,2.23)
            b('frame',x-.04,y,z+.28,.14,2.44,.076)
            b('cement',x+.075,y,z-1.10,.47,2.48,.13)
            b('deep',x-2.53,y,z,.16,2.60,2.32)
            b('wind' if (i+int(z))%3 else 'slate',x-1.65-(i%2)*.25,y+.46,z+.40,.065,.63,.94)
        if i%2==0:
            for k in range(3):
                b('beam',x-1.24,y,1.11+k*.39,.58,1.40,.042)
                b('wares' if k!=1 else 'warm',x-1.25,y+.20*(-1)**k,1.24+k*.39,.38,.50+.13*k,.21)
        else:
            b('slate',x-1.05,y-1.02,1.73,.54,.11,1.70)
            b('warm',x-1.10,y+.47,1.82,.38,.56,.11)
    # The entrance recess separates the market from the single-storey annex.
    # Adjacent pitched sawtooth roofs have different silhouettes and visible sides.
    for i,(ya,yb,xf,height) in enumerate(((5.38,11.16,-20.3,4.12),(11.3,14.7,-21.0,3.81))):
        yc=(ya+yb)/2
        for yy in (ya,yb):b('brickwork',xf-2.02,yy,height/2,4.0,.22,height)
        b('deep',xf-3.96,yc,height/2,.25,yb-ya,height)
        b('brickwork',xf-.09,yc,.52,.33,yb-ya,1.03)
        b('roughwall',xf-.12,yc,height-.49,.32,yb-ya,.89)
        b('roofmat',xf-2.02,yc,height,4.20,yb-ya+.39,.21)
        for k in (-.32,.0,.32):b('frame',xf-.07,yc+k*(yb-ya),2.02,.16,.12,2.12)
        b('slate',xf-.71,yc,2.10,.13,yb-ya-.30,1.99)
        b('soffit',xf+.54,yc,2.97,1.38,yb-ya+.38,.15)
        for yy in (ya+.37,yb-.37):t('beam',(xf+.02,yy,2.35),(xf+1.12,yy,2.90),.037)
    # Service entrance behind the real gap between structures; reveal still reads
    # from the Vera camera and not as an abrupt plane at the end of the asphalt.
    b('roughwall',-27.35,4.48,2.42,.35,5.25,4.82)
    b('door',-27.13,4.48,1.43,.17,2.49,2.81)
    for z in (.54,1.16,1.78,2.40):b('frame',-27.021,4.48,z,.075,2.29,.041)
    for yy in (-10.37,3.59):
        t('drain',(x+.15,yy,.39),(x+.15,yy,6.79),.077,9)
        t('drain',(x+.15,yy,.39),(x+.48,yy,.18),.077,9)
    # Roof dressing instead of an unbroken rectangle. Closed muted housings, not signage.
    for i,yy in enumerate((-8.96,-3.28,1.72)):
        b('zinc',x-2.35,yy,7.47,1.04,.91,.72)
        b('roofmat',x-2.35,yy,7.86,1.24,1.1,.10)
        for j in range(4):b('deep',x-1.812,yy,7.25+.12*j,.036,.65,.040)
    return m

def mount(root):
    path=root/'art/catalog.json';raw=path.read_bytes();data=json.loads(raw)
    for sid in (*SHOTS,*ARRIVAL):
        row=data['shots'][sid];expected='assets/visual/set02.glb' if sid in ARRIVAL else 'assets/visual/set03.glb'
        if row.get('model')!=expected or row.get('dressing') not in (None,{'model':ASSET}):raise ValueError('different location or another dressing')
        row['dressing']={'model':ASSET}
    path.write_bytes(json.dumps(data,ensure_ascii=False,separators=(',',':')).encode()+(b'\n' if raw.endswith(b'\n') else b''))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=ROOT);p.add_argument('--mount',action='store_true');a=p.parse_args();make().emit(a.root/ASSET)
    if a.mount:mount(a.root)
