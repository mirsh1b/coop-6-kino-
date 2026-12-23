"""Public receiving entrance, secondary square only: cast ceramic, working door framing,
a deep corrugated privacy light and weathered threshold. No new readable text,
story information, actors, clocks, room views or user interactions."""
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import math,random
import numpy as np
from PIL import Image,ImageDraw
from e02_vehicle_continuity import Graft
from e02_street_depth import ROOT,Model,unpack,mapbytes
from e03_court_model import linear


def make_finishes():
    # Project-original seamless enamel/galvanized finish; original hue comes
    # from the PBR material. Uneven fine oxide and scuffs live on the object.
    rng=np.random.RandomState(2306);s=384;t=np.arange(s)/s;xx,yy=np.meshgrid(t,t)
    w=8*np.sin(2*np.pi*(xx+yy)) + 3*np.sin(2*np.pi*(xx*7-yy*5)) + 2.8*np.cos(2*np.pi*(yy*17+xx*3))
    fine=rng.normal(0,2.4,(s,s));a=np.uint8(np.clip(225+w+fine,0,255));im=Image.fromarray(a,'L')
    rr=random.Random(801);dr=ImageDraw.Draw(im)
    for k in range(430):
        x,y=rr.randrange(s-12),rr.randrange(s-12);k=rr.choice([1,1,1,2,2,3,7,10]);dr.line((x,y,x+k,y+(rr.choice([-1,0,0,1]))),fill=rr.randint(158,218))
    def jpg(a,q):o=BytesIO();a.save(o,'JPEG',quality=q,subsampling=0,optimize=True);return o.getvalue()
    return jpg(im.convert('RGB'),83)

def metalwork():
    w=Model();w.maps.update(e02_square_enamel=('image/jpeg',make_finishes()))
    for name,color,rough,m,tex in [
        ('e02_door_paint','57716b',.65,.18,'e02_square_enamel'),('e02_door_inner','445d55',.73,.14,'e02_square_enamel'),
        ('e02_pressed_shadow','3f514e',.70,.16,None),('e02_zinc_plate','a2a497',.49,.66,'e02_square_enamel'),
        ('e02_gasket','373c37',.91,.01,None),('e02_castedge','68776e',.63,.40,None),
        ('e02_backlight','738b84',.59,.07,None),('e02_glass_haze','abc1b4',.36,.19,None),
        ('e02_privacy_wire','59635f',.55,.37,None),('e02_threshold_stone','968c72',.85,.02,None),
        ('e02_casing_stone','c0b9a2',.83,.02,None),('e02_casing_shadow','6f7164',.91,.02,None),
        ('e02_umber','715d47',.72,.19,None),('e02_opal','dfdabc',.34,.04,None),
        ('e02_threshold_tack','bba571',.43,.58,None),('e02_body_seam','676961',.78,.24,None)]:
        w.mat(name,color,rough,m,tex)
    for side,sgn in [('left',1),('right',-1)]:
        n='e02_receiving_'+side+'_leaf'
        # Door-authoring origin is its existing hinge. x in 0..0.985 away
        # from hinge, y negative to street; glass remains backed by an INSIDE
        # pane so a changed asset cannot expose content in the receiving room.
        x0=.0175;x1=.0175+.985
        def b(m,x,y,z,dx,dy,dz):w.box(n,m,(sgn*x,y,z),(dx,dy,dz))
        def r(m,a,e,d,nv=10):w.tube(n,m,(a[0]*sgn,a[1],a[2]),(e[0]*sgn,e[1],e[2]),d,nv)
        def poly(m,pts):
            pts=[(x*sgn,y,z) for x,y,z in pts];w.mesh[n][m].face(pts if sgn==1 else pts[::-1])
        def panel(m,xl,xr,lo,hi,y0,y1,bevel):
            vs=[(xl+bevel,lo),(xr-bevel,lo),(xr,lo+bevel),(xr,hi-bevel),(xr-bevel,hi),(xl+bevel,hi),(xl,hi-bevel),(xl,lo+bevel)]
            midx=(xl+xr)/2;midz=(lo+hi)/2
            top=[(x,y0,z) for x,z in vs];back=[(x+(bevel*.3 if x>=midx else -bevel*.3),y1,z+(bevel*.3 if z>=midz else -bevel*.3)) for x,z in vs]
            poly(m,top)
            for i in range(len(top)):
                poly(m,[back[i],back[(i+1)%len(top)],top[(i+1)%len(top)],top[i]])
        # Real opening: continuous two stiles, bottom, mid and top rails; front
        # and rear glazing gaskets separated by 35mm. Rail is not a painted line.
        for xl,xr,zl,zh in [(x0,.176,0,1.94),(.844,x1,0,1.94),(.176,.844,0,1.087),(.176,.844,1.757,1.94)]:
            b('e02_door_paint',(xl+xr)/2,0,(zl+zh)/2,xr-xl,.073,zh-zl)
        panel('e02_door_inner',.153,.867,.356,.987,-.039,-.034,.022)
        for z in [.410,.727,.886]:
            # Rolled mid panel ribs only a few mm from the recessed face.
            b('e02_door_paint',.510,-.044,z,.586,.012,.017)
        b('e02_zinc_plate',.510,-.041,.173,.900,.012,.255)
        for x in [.089,.93]:
            for z in [.074,.269]:r('e02_castedge',(x,-.049,z),(x,-.053,z),.0055,6)
        for x in [.171,.849]:
            b('e02_pressed_shadow',x,-.014,1.422,.038,.070,.703);b('e02_zinc_plate',x,-.045,1.422,.016,.018,.701)
        for z in [1.085,1.756]:
            b('e02_pressed_shadow',.510,-.014,z,.699,.070,.034);b('e02_zinc_plate',.510,-.045,z,.699,.018,.013)
        for x in [.191,.829]:b('e02_gasket',x,-.031,1.421,.015,.013,.644)
        for z in [1.099,1.744]:b('e02_gasket',.510,-.031,z,.654,.013,.012)
        # 68mm lightwell: opaque stippled opal backing denies direct room view;
        # wire grid is a distinct plane inside the reed-glass front, not paint.
        b('e02_backlight',.510,.035,1.422,.646,.008,.645)
        for i in range(12):
            xx=.203+i*.055; r('e02_privacy_wire',(xx,.019,1.110),(xx,.019,1.735),.0014,5)
        for j in range(12):
            zz=1.116+j*.055;r('e02_privacy_wire',(.202,.018,zz),(.820,.018,zz),.0014,5)
        # Baked vertical reed cross-section, each flute is a subtly differing
        # fixed normal. Gaps between reeds reveal the dark wire/back surface.
        for i in range(33):
            xx=.198+i*.01885; pw=.0102; front=-.024-(i%3)*.0004
            poly('e02_glass_haze',[(xx,front,1.106),(xx+pw*.45,front-.0026,1.106),(xx+pw*.45,front-.0026,1.739),(xx,front,1.739)])
            poly('e02_glass_haze',[(xx+pw*.45,front-.0026,1.106),(xx+pw,front,1.106),(xx+pw,front,1.739),(xx+pw*.45,front-.0026,1.739)])
        # Bent lever, strike plate, pivot, escutcheon and door closer actually
        # attach to the same leaf as the opening, not to a neighbouring wall.
        lock=.832
        b('e02_zinc_plate',lock,-.041,.982,.075,.015,.208)
        for zz in [.894,1.071]:r('e02_gasket',(lock,-.047,zz),(lock,-.052,zz),.004,6)
        for zz in [.931,1.023]:r('e02_castedge',(lock,-.046,zz),(lock,-.063,zz),.016,12)
        r('e02_zinc_plate',(lock,-.061,1.022),(lock-.006,-.104,1.022),.013,10)
        r('e02_zinc_plate',(lock-.006,-.104,1.022),(lock-.112,-.107,1.018),.012,10)
        for z in [.28,1.47,1.71]:r('e02_castedge',(.026,-.036,z),(.026,-.036,z+.112),.012,9)
        b('e02_castedge',.280,-.056,1.843,.271,.044,.070);r('e02_zinc_plate',(.319,-.079,1.875),(.539,-.089,1.905),.007,8)
    n='e02_receiving_architecture'
    def b(m,x,y,z,dx,dy,dz):w.box(n,m,(x,y,z),(dx,dy,dz))
    def r(m,a,e,d,nv=10):w.tube(n,m,a,e,d,nv)
    for x,floor,lintel in [(-1.85,.43,2.48),(1.72,.10,2.17)]:
        # External weather seal and set-back drip groove; no change to 985mm clear leaf.
        for sg in (-1,1):
            xx=x+sg*.612;b('e02_casing_shadow',xx,3.407,floor+1.008,.119,.060,2.056)
            for j in range(4):
                z0=floor+j*.505+.003;b('e02_casing_stone',xx,3.366,(z0+z0+.497)/2,.122,.083,.497)
                b('e02_threshold_stone',xx-sg*.049,3.328,z0+.248,.017,.021,.496)
        b('e02_casing_shadow',x,3.402,lintel+.003,1.348,.11,.128)
        b('e02_casing_stone',x,3.350,lintel+.014,1.359,.103,.119)
        b('e02_zinc_plate',x,3.294,lintel+.087,1.424,.153,.022)
        # Rain cap with a downturned outer hem, two overlapping folded ends.
        b('e02_castedge',x,3.218,lintel+.076,1.424,.018,.036)
        for sx in (-1,1):b('e02_zinc_plate',x+sx*.690,3.286,lintel+.091,.029,.142,.028)
        b('e02_threshold_stone',x,3.465,floor+.003,1.04,.105,.009)
        for dx in [-.443,.443]:r('e02_threshold_tack',(x+dx,3.455,floor+.004),(x+dx,3.455,floor+.010),.006,8)
    # A single external rainwater pipe belongs to the existing right-hand
    # collection awning, outside both door openings and the hatches.
    xx=3.92
    for start,end in [((xx,3.365,.29),(xx,3.365,2.42)),((xx,3.365,2.42),(xx,3.309,2.53)),((xx,3.309,2.53),(xx,3.309,3.33))]:
        r('e02_zinc_plate',start,end,.040,12)
    r('e02_castedge',(xx,3.365,.29),(xx,3.261,.216),.042,12)
    for z in [.58,1.56,2.94]:
        yy=3.365 if z<2.8 else 3.309
        r('e02_castedge',(xx,yy,z-.011),(xx,yy,z+.011),.045,12)
        b('e02_castedge',xx,yy+.036,z,.124,.021,.019)
    return w

def build(root=ROOT):
    visual=Path(root)/'assets/visual'
    with TemporaryDirectory() as td:
        tmp=Path(td)/'portico.glb';metalwork().emit(tmp);sub,bin_=unpack(tmp)
        names=[n['name'] for n in sub['nodes']]
        for seat in 'dv':
            path=visual/f'e02_s03_square_{seat}.glb';w=Graft(path)
            if w.has('e02_receiving_architecture'):continue
            base,b=unpack(visual/f'e02_s03_street_{seat}.glb')
            w.graft(base,b,['city_court_wall_returns','city_apron_wearing_course','city_shallow_water'])
            w.graft(sub,bin_,names);w.save()
if __name__=='__main__':build()
