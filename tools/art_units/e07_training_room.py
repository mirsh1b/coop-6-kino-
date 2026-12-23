"""Refit the existing E07 classroom without changing its screen, furniture top
heights, performance, or role grants. XYZ in metres, Blender convention.
Both side walls are actual apertures. The west side opens into a preparation
room; the east side onto a daylit courtyard. All scenery is authored here.
Calibrated oak and painted plaster reuse the already attributed CC0 sources
from set01.glb (see art/sources/office-surfaces.json), entirely offline.
"""
import io,json,math,random,struct
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from e03_court_model import align,js
from e09_print_set import ROOT

# Wall length 8.42m; gap bound coordinates (along Y) and sill/head (Z).
PORTALS={-1:(.00,3.83,1.005,2.52),1:(-2.37,3.55,1.08,2.64)}
WEST=PORTALS[-1];EAST=PORTALS[1]


def encoded(im,alpha=False):
    f=io.BytesIO()
    if alpha: im.save(f,'PNG',optimize=True)
    else: im.convert('RGB').save(f,'JPEG',quality=90,subsampling=0,optimize=True)
    return ('image/png' if alpha else 'image/jpeg',f.getvalue())


def source_map(root,key,sz=512):
    raw=(root/'assets/visual/set01.glb').read_bytes();n=struct.unpack_from('<I',raw,12)[0]
    doc=json.loads(raw[20:20+n]);image=next(i for i in doc['images'] if i['name']==key)
    v=doc['bufferViews'][image['bufferView']];off=28+n+v.get('byteOffset',0)
    im=Image.open(io.BytesIO(raw[off:off+v['byteLength']])).convert('RGB')
    im.thumbnail((sz,sz),Image.Resampling.LANCZOS)
    return im


def rgb8(a):
    return Image.fromarray(np.clip(a,0,255).astype('uint8'))


def setup(w,root):
    # About 1.2m per UV repetition; consistent in BOTH actor perspectives.
    for name in ('oak-albedo','plaster-albedo'):
        a=np.asarray(source_map(root,name),dtype=float)
        # Refinish the original CC0 scans for a silver birch worktop and cool
        # cream limestone plaster; retain their actual grain/veins and relief.
        center=np.median(a,axis=(0,1));target=np.array([173,145,111] if name=='oak-albedo' else [204,202,191])
        w.maps[name]=encoded(rgb8(target+(a-center)*(.99 if name=='oak-albedo' else 1.15)))
    for name,color,rough,m,texture in [
        ('wood_face','eee3d2',.78,0,'oak-albedo'),('oak_edge','c3ac89',.62,0,'oak-albedo'),
        ('wall','e7e5d6',.89,0,'plaster-albedo'),('ceiling','e3e1d7',.91,0,'plaster-albedo'),
        ('exterior_plaster','e3d5bf',.83,0,'plaster-albedo'),('prep_paint','c6d4cc',.89,0,'plaster-albedo'),
        ('brick_ochre','c0ada0',.79,0,None),('joint_mortar','aeaaa0',.88,0,None),
        ('enamel','aabbb5',.59,.13,None),('gasket','413e39',.86,0,None),
        ('anodised','958c76',.40,.58,None),('shelf_dark','524e42',.79,0,None),
        ('file_chalk','e0d9c1',.84,0,None),('file_sage','80968d',.79,0,None),
        ('file_clay','b58470',.83,0,None),('file_navy','657b81',.81,0,None),
        ('terra','a96c53',.91,0,None),('plant_soil','504031',.95,0,None),
        ('stem','746c51',.94,0,None),('leaf_silver','798c69',.87,0,None),
        ('leaf_warm','94a274',.90,0,None),('leaf_dark','657e5c',.86,0,None),
        ('bright_diffuser','f4e3bf',.41,.03,None),('leaf_lite','b1af7b',.83,0,None),
        ('case_linen','a19e88',.91,0,None),('repro_leak','e2c99e',.78,0,None),
    ]:w.mat(name,color,rough,m,texture)
    # Lightly repaired, non-uniform terrazzo: 2–14mm mineral chips, soft
    # pores, no jagged checkerboard or pseudo-PBR made from inverted albedo.
    rng=np.random.default_rng(70501);rand=random.Random(741)
    size=512;yy,xx=np.mgrid[:size,:size];noise=rng.normal(0,1.8,(size,size))
    slow=2*np.sin(2*np.pi*xx/size)*np.cos(2*np.pi*yy/size)
    floor=rgb8(np.array([143,140,126])+noise[:,:,None]+slow[:,:,None]);height=Image.new('L',(size,size),127);rough=Image.new('RGB',(size,size),(255,212,0))
    draw=ImageDraw.Draw(floor);hd=ImageDraw.Draw(height);rd=ImageDraw.Draw(rough)
    stone=[(163,157,137),(190,183,161),(121,115,98),(103,107,99),(202,193,166),(148,148,136)]
    for i in range(5100):
        x,y=rand.randrange(size),rand.randrange(size);a=rand.choices([.7,1.3,1.9,2.6,3.4],[2,4,4,2,1])[0];b=a*rand.uniform(.35,1.1);rot=rand.random()*math.tau
        pts=[(x+a*math.cos(rot+j*math.tau/5)*rand.uniform(.75,1.2),y+b*math.sin(rot+j*math.tau/5)*rand.uniform(.75,1.2)) for j in range(5)]
        co=rand.choice(stone);dxs=[0]+([size] if x<4 else [-size] if x>size-5 else []);dys=[0]+([size] if y<4 else [-size] if y>size-5 else [])
        h=rand.randrange(119,134);r=rand.randrange(151,207)
        for dx in dxs:
            for dy in dys:
                p=[(u+dx,v+dy) for u,v in pts];draw.polygon(p,fill=co);hd.polygon(p,fill=h);rd.polygon(p,fill=(255,r,0))
    w.maps['terrazzo']=encoded(floor);w.mat('floor','e4e1d7',.9,0,'terrazzo');w.mat('noble','dedacf',.91,0,'terrazzo')
    # Woven acoustic panels and reversible cushion fabric: continuous warp and
    # weft with a little pilling, diffuse weave, not a row of large boards.
    warp=np.cos(2*np.pi*(xx/5.33+.035*np.sin(2*np.pi*yy/32)))
    weft=np.cos(2*np.pi*(yy/4+.035*np.sin(2*np.pi*xx/32)))
    fibre=4.2*warp+3.7*weft+2.6*warp*weft+rng.normal(0,1.25,xx.shape)
    w.maps['weave']=encoded(rgb8(np.array([154,151,134])+fibre[:,:,None]))
    w.mat('soundpanel','b5b4ab',.95,0,'weave');w.mat('textile','b8c5b7',.89,0,'weave')
    w.mat('case_linen','ddd8c4',.89,0,'weave')
    # Store separate bytes for glTF normal and packed roughness channels.
    def relief(arr,scale):
        arr=np.asarray(arr,dtype=float);du=(np.roll(arr,-1,1)-np.roll(arr,1,1))*scale
        dv=(np.roll(arr,-1,0)-np.roll(arr,1,0))*scale
        v=np.stack((-du,dv,np.ones_like(du)),axis=-1);v/=np.linalg.norm(v,axis=-1)[:,:,None]
        return rgb8(127.5+127.5*v)
    w._training_maps={
        'oak_n':encoded(source_map(root,'wood_table-normal')),'oak_r':encoded(source_map(root,'wood_table-rough')),
        'plaster_n':encoded(source_map(root,'painted_plaster_wall-normal')),'plaster_r':encoded(source_map(root,'painted_plaster_wall-rough')),
        'stone_n':encoded(relief(height.filter(ImageFilter.GaussianBlur(.52)),.05)),'stone_r':encoded(rough),
        'weave_n':encoded(relief(fibre,.051)),'weave_r':encoded(rgb8(np.stack((xx*0+255,215+4.0*warp+3.0*weft,xx*0),axis=-1))),
    }
    # Alpha-tapered beam slices, not the eight opaque-looking diagonal faces.
    d=80;yy,xx=np.mgrid[:d,:d];r=((xx+.5-d/2)/(d/2-2))**2+((yy+.5-d/2)/(d/2-2))**2
    fade=np.maximum(0,(1-r))**1.55
    im=np.zeros((d,d,4),dtype=np.uint8);im[:,:,:3]=[169,185,187];im[:,:,3]=(fade*29).astype('uint8')
    w.maps['beam_falloff']=encoded(Image.fromarray(im),True);w.mat('beam_falloff','ffffff',.99,0,'beam_falloff')


def wall(w,side):
    x=side*4.051;a,b,lo,hi=PORTALS[side]
    for y0,y1,z0,z1 in [(-3.91,a,0,3.12),(b,4.51,0,3.12),(a,b,0,lo),(a,b,hi,3.12)]:
        w.box('lesson_wall_reveals','wall',(x,(y0+y1)/2,(z0+z1)/2),(.22,y1-y0,z1-z0))
    inside=side*3.937;w.box('lesson_baseboard','gasket',(inside,.28,.085),(.034,8.22,.133))
    for j in range(15):
        y=-3.48+j*.55
        if y+.26>a and y-.26<b:continue
        w.box('lesson_wall_fabric','soundpanel',(inside,y,1.59),(.025,.513,1.47))
    # A real sill through the opening, chamfered lip, gasketed fixed reveal
    # and frame 106mm into the wall. Glass uses the engine's transmissive
    # path and is not allowed to cast an opaque shadow.
    mid=(a+b)/2;span=b-a;n=5 if side>0 else 3
    w.box('lesson_stone_sill','noble',(side*4.001,mid,lo+.018),(.438,span+.115,.036))
    w.box('lesson_sill_lip','oak_edge',(side*3.791,mid,lo+.028),(.014,span+.119,.027))
    for z in [lo+.060,hi-.028]:
        w.box('lesson_frame','enamel',(side*4.077,mid,z),(.102,span,.058))
    hz=lo+(hi-lo)*.76
    for j in range(n+1):
        cy=a+.025+j*(span-.050)/n
        w.box('lesson_frame','enamel',(side*4.075,cy,(hi+lo)/2),(.093,.060,hi-lo-.041))
        w.box('lesson_frame','gasket',(side*4.025,cy,(hi+lo)/2),(.012,.036,hi-lo-.070))
    for j in range(n):
        ya=a+.025+j*(span-.05)/n+.032;yb=a+.025+(j+1)*(span-.05)/n-.032
        # Both faces physically separate from plaster; do not place a dark
        # wall, shadow-catching solid box or false image behind clear glass.
        w.quad('glazing_return','clear_glass',(x,ya,lo+.091),(x,yb,lo+.091),(x,yb,hi-.061),(x,ya,hi-.061))
        w.box('lesson_frame','anodised',(side*4.064,(ya+yb)/2,hz),(.075,yb-ya,.038))
        if (j+side)%2:continue
        h=1.62 if side>0 else 1.55
        w.box('lesson_latch','anodised',(side*4.006,ya+.016,h),(.039,.032,.103))
        w.box('lesson_latch','enamel',(side*3.979,ya+.052,h+.028),(.034,.091,.022))


def beam(w):
    # Beam and screen footprint from the original shot, with 22 individually
    # transparent elliptical falloffs instead of the former hard frustum.
    uv=[(0,1),(1,1),(1,0),(0,0)]
    for j in range(22):
        t=(j+.45)/22;ctr=2.61-.64*t;rx=.045*(1-t)+1.72*t;rz=.035*(1-t)+1.03*t;y=-1.482+5.539*t
        w.quad('e07_projector_haze','beam_falloff',(-rx,y,ctr-rz),(rx,y,ctr-rz),(rx,y,ctr+rz),(-rx,y,ctr+rz),uv)


def book(w,node,x,y,z,width,height,depth,mat,axis='y'):
    # Standing binder with hollow cover, visible inset pages and spine label.
    B=w.box
    if axis=='y':
        B(node,mat,(x,y,z+height/2),(width,depth,height))
        B(node,'file_chalk',(x,y-depth/2-.002,z+height*.69),(width*.61,.004,height*.145))
        B(node,'gasket',(x,y-depth/2-.003,z+height*.26),(width*.37,.004,.014))
    else:
        B(node,mat,(x,y,z+height/2),(depth,width,height))
        B(node,'file_chalk',(x+depth/2+.002,y,z+height*.70),(.004,width*.62,height*.14))
        B(node,'gasket',(x+depth/2+.003,y,z+height*.24),(.004,width*.39,.013))


def leaf(w,n,start,end,width,tilt,mat):
    x,y,z=start;ex,ey,ez=end;dx=ex-x;dy=ey-y;ln=math.hypot(dx,dy) or .001
    px=-dy/ln*width;py=dx/ln*width
    m=(x+dx*.53,y+dy*.53,z+(ez-z)*.53+tilt)
    a=(m[0]+px,m[1]+py,m[2]-.15*width);b=(m[0]-px,m[1]-py,m[2]-.35*width)
    for tri in ((start,a,m),(a,end,m),(end,b,m),(b,start,m)):w.mesh[n][mat].face(tri)


def plant(w,x,y,z,h,seed):
    # Articulated leaves fold around a vein and connect to a real stem; no
    # floating spheres, shape scaled for a real indoor broadleaf.
    rnd=random.Random(seed);r=h*.19;n='lesson_planters'
    w.tube(n,'terra',(x,y,z),(x,y,z+h*.34),r*.75,18,r)
    w.tube(n,'terra',(x,y,z+h*.31),(x,y,z+h*.35),r*1.04,18)
    w.tube(n,'plant_soil',(x,y,z+h*.35),(x,y,z+h*.354),r*.92,18)
    for j in range(10):
        th=j*2.399+.3*rnd.random();u=h*rnd.uniform(.12,.29)
        a=(x,y,z+h*.34);b=(x+math.cos(th)*u*.71,y+math.sin(th)*u*.71,z+h*rnd.uniform(.55,.95))
        c=(b[0]+math.cos(th)*u*.81,b[1]+math.sin(th)*u*.81,b[2]-h*rnd.uniform(.02,.135))
        w.tube(n,'stem',a,b,h*.005,6,h*.0035);leaf(w,n,b,c,h*rnd.uniform(.034,.068),.035*h,['leaf_silver','leaf_warm','leaf_dark'][j%3])


def preparation_room(w):
    B=w.box;T=w.tube;n='west_preparation_room'
    B(n,'floor',(-5.71,2.75,-.080),(3.45,12.6,.15));B(n,'ceiling',(-5.71,2.75,3.18),(3.45,12.6,.15))
    B(n,'prep_paint',(-7.48,2.75,1.55),(.19,12.6,3.30))
    for y in [-3.61,9.10]:B(n,'prep_paint',(-5.72,y,1.60),(3.60,.14,3.2))
    B(n,'enamel',(-7.369,2.75,.41),(.026,12.48,.81))
    B(n,'oak_edge',(-7.340,2.75,.84),(.051,12.48,.046))
    for y in [-2.30,.46,3.18,7.83]:
        B(n,'enamel',(-7.328,y,1.57),(.084,.093,3.12))
    # Non-uniform groups, 1.06m working heights and depth cues across several
    # metres into the corridor. Fronts face the actual Vera camera.
    for bay,y in enumerate([-.82,1.11,4.18,6.12,8.1]):
        width=1.35 if bay!=2 else 1.64;x=-6.93
        B(n,'wood_face',(x,y,.906),(.587,width,.039))
        for dy in [-width*.48,width*.48]:
            B(n,'anodised',(x,y+dy,1.22),(.44,.037,2.36))
        for row,z in enumerate([1.25,1.63,2.024]):
            B(n,'oak_edge',(x,y,z-.013),(.475,width,.026))
            for k in range(5+(bay+row)%3):
                if (k+bay+row)%9==2:continue
                yy=y-width*.39+k*.103
                book(w,n,x+.098,yy,z,.087,.212+.025*((k*3+bay)%4),.215,['file_sage','file_clay','file_navy','file_chalk'][(k//2+bay+row)%4],'x')
        for s in [-.27,.23]:B(n,'enamel',(x+.16,y+s,.655),(.207,.40,.39))
    # Near cornice hangs in front of the stacks: obvious layer separation
    # on a pan but not an opening into infinite black.
    for cy in [1.32,4.52,7.62]:
        B(n,'anodised',(-5.51,cy,2.984),(.112,1.27,.065));B(n,'bright_diffuser',(-5.51,cy,2.947),(.080,1.21,.021))
    # Room adjacent to the west beyond the short buffer, glimpse of a glazed
    # transom and columns set at different depths.
    for cy in [1.89,7.65]:
        B(n,'prep_paint',(-5.54,cy,1.55),(.135,.138,3.1))
    plant(w,-6.14,3.01,.00,1.22,7)


def courtyard(w):
    B=w.box;T=w.tube;n='east_paved_yard'
    B(n,'floor',(10.0,5.63,-.142),(12.3,21,.25))
    # Bench, back-raked timber rails and galvanized bike hoops, all fixed
    # to the courtyard. Repeated foliage alone must not supply scene depth.
    for y in [2.78,7.42,11.50]:
        x=6.9
        for dx in [-.155,-.049,.057,.163]:B(n,'oak_edge',(x+dx,y,.497),(.095,1.56,.046))
        for dy in [-.59,.59]:
            B(n,'anodised',(x,y+dy,.244),(.31,.062,.488));T(n,'anodised',(x+.14,y+dy,.40),(x+.23,y+dy,.91),.023)
        for z in [.71,.83]:B(n,'oak_edge',(x+.225,y,z),(.044,1.56,.091))
    for yy in [-1.52,-.72,.08,4.64,5.44]:
        points=[(5.31,yy,0),(5.31,yy,.66),(5.33,yy,.76),(5.41,yy,.82),(5.67,yy,.82),(5.75,yy,.76),(5.77,yy,.66),(5.77,yy,0)]
        for a,b in zip(points,points[1:]):T(n,'anodised',a,b,.019,8)
    # Low field wall + separate far elevation made of piers, deep bays, lintel
    # and transom. From the room the distance reads in real moving parallax.
    B(n,'exterior_plaster',(13.27,5.9,.31),(.26,23.3,.62));B(n,'noble',(13.27,5.9,.645),(.32,23.4,.066))
    for j in range(9):
        yy=-5.4+j*2.94;x=15.04
        B(n,'exterior_plaster',(x,yy,2.27),(.51,.42,4.54))
        B(n,'brick_ochre',(x-.06,yy+.98,1.165),(.32,1.64,2.33))
        B(n,'exterior_plaster',(x,yy+1.47,3.88),(.53,2.94,1.32))
        B(n,'anodised',(x+.17,yy+1.38,2.29),(.23,2.40,.10))
        B(n,'anodised',(x+.10,yy+1.43,3.17),(.11,2.51,.06))
        B(n,'prep_paint',(x+1.46,yy+1.40,2.62),(.16,2.86,1.76))
        for dy in [.48,1.52,2.38]:B(n,'enamel',(x+.03,yy+dy,2.71),(.095,.060,.88))
    B(n,'anodised',(14.69,6.35,4.55),(.78,24.40,.105))
    # Real planted beds; native branch limbs and folded, tapered leaves
    # replace silhouettes made of green spheres. Purely original geometry.
    for idx,(x,y,h) in enumerate([(9.04,-.48,4.02),(10.2,3.76,3.61),(8.85,7.95,4.32),(11.74,11.87,4.58)]):
        rng=random.Random(700+idx);B(n,'exterior_plaster',(x,y,.11),(1.60,1.43,.22));B(n,'plant_soil',(x,y,.226),(1.48,1.31,.026))
        tip=(x+.12,y-.11,h*.81);T(n,'stem',(x,y,.230),tip,.080,12,.028)
        for twig in range(15):
            a=twig*2.40+rng.uniform(-.18,.18);z=rng.uniform(.31,.78)*h
            start=(x+.11*z/h,y-.10*z/h,z)
            reach=h*rng.uniform(.10,.29)*(1.36-z/h)
            middle=(x+reach*.56*math.cos(a),y+reach*.56*math.sin(a),z+.29)
            end=(x+reach*math.cos(a+.18),y+reach*math.sin(a+.18),z+rng.uniform(.59,1.16))
            T(n,'stem',start,middle,.026,7,.017);T(n,'stem',middle,end,.017,7,.005)
            for k in range(16):
                u=.33+.66*k/15;fork=a+(-1 if k%2 else 1)*rng.uniform(.61,1.77)
                q=tuple(m+(e-m)*u for m,e in zip(middle,end));run=rng.uniform(.073,.151)
                cp=(q[0]+math.cos(fork)*run,q[1]+math.sin(fork)*run,q[2]+rng.uniform(.019,.12))
                leaf(w,n,q,cp,rng.uniform(.024,.043),.021,['leaf_dark','leaf_silver','leaf_warm','leaf_lite'][(k+idx+twig)%4])


def near_fitout(w):
    B=w.box;T=w.tube
    # Tool-reference cupboards replace the two featureless grey cuboids.
    # Footprints match originals; the corridor is not narrowed.
    for side in (-1,1):
        cx=side*3.44;cy=3.83;n='lesson_tall_cabinet';front=3.526
        B(n,'enamel',(cx,cy,.066),(.68,.53,.132));B(n,'wood_face',(cx,cy,1.04),(.724,.55,.036))
        B(n,'enamel',(cx,cy+.261,1.08),(.722,.038,1.99))
        for dx in [-.344,.344]:
            B(n,'enamel',(cx+dx,cy,1.04),(.035,.57,2.025))
        for z in [.38,.745]:
            B(n,'enamel',(cx,front,z),(.655,.055,.328));B(n,'anodised',(cx,front-.05,z+.031),(.151,.049,.017))
            B(n,'file_chalk',(cx-.19,front-.031,z+.069),(.088,.005,.034))
        for row,z in enumerate([1.049,1.366,1.73]):
            B(n,'oak_edge',(cx,cy,z-.012),(.654,.54,.026))
            if row!=1:
                for k in range(5 if side>0 else 4):
                    book(w,n,cx-.21+k*.089,cy-.117,z+.004,.068,.216+(k%2)*.041,.22,['file_navy','file_clay','file_sage','file_chalk'][(row+k//2+side)%4])
            else:
                for i in [0,1]:
                    bx=cx-.16+i*.274
                    B(n,'case_linen',(bx,cy-.104,z+.083),(.229,.244,.157));B(n,'oak_edge',(bx,cy-.104,z+.168),(.239,.25,.016))
                    B(n,'anodised',(bx,cy-.230,z+.091),(.106,.011,.036));B(n,'file_chalk',(bx,cy-.239,z+.093),(.084,.004,.021))
        for dx in (-.318,0,.318):B(n,'anodised',(cx+dx,front,1.55),(.020,.025,.993))
        for z in [1.052,2.052]:B(n,'enamel',(cx,front,z),(.661,.037,.036))
        for k in [0,1]:
            x=cx-.16+.32*k;z0,z1=1.073,2.028
            w.quad('glazing_return','clear_glass',(x-.15,front,z0),(x+.15,front,z0),(x+.15,front,z1),(x-.15,front,z1))
        B(n,'wood_face',(cx,cy,2.071),(.753,.60,.036))
        # One living plant, one archive roll case, not identical decor copies.
        if side>0:plant(w,cx,cy,2.09,.49,9)
        else:
            for i in range(2):
                T(n,'file_chalk',(cx-.24,cy-.05,2.127+i*.066),(cx+.21-i*.042,cy-.05,2.127+i*.066),.033,16)
    # A ribbed weathered cast radiator under each window with proper valves.
    for side,cy in [(1,.25),(1,2.35),(-1,2.38)]:
        n='lesson_radiators';x=side*3.798
        B(n,'enamel',(x+.020*side,cy,.503),(.12,1.12,.484))
        for j in range(20):
            yy=cy-.51+j*.054
            B(n,'enamel',(x-.027*side,yy,.502),(.127,.023,.468))
        for z in [.262,.751]:
            T(n,'enamel',(x,cy-.574,z),(x,cy+.574,z),.033,12)
        T(n,'anodised',(x,cy+.57,.747),(x,cy+.705,.747),.025,10)
        T(n,'file_chalk',(x,cy+.671,.747),(x,cy+.749,.747),.039,12)
        T(n,'anodised',(x,cy-.619,.026),(x,cy-.619,.274),.019,9);T(n,'anodised',(x,cy-.619,.274),(x,cy-.563,.274),.018,9)
    # Several real neutral objects, outside actor/hand swept enclosures.
    for cx,cy in [(-2.04,-.20),(2.09,-.23)]:
        for i in range(3):
            y=cy+.126-.011*i;x=cx+(.48 if cx<0 else -.49)+.013*i
            B('lesson_reference_stack',['file_sage','file_chalk','file_clay'][i],(x,y,.952+i*.019),(.148,.212,.018))
        x=cx+(.630 if cx<0 else -.63);y=cy+.11
        T('lesson_reference_stack','anodised',(x,y,.947),(x,y,1.04),.028,14)
        for k in range(3):
            dx=.012*math.cos(2.093*k);dy=.012*math.sin(2.093*k)
            T('lesson_reference_stack','ochre',(x+dx,y+dy,1.008),(x+1.6*dx,y+1.6*dy,1.085+.008*k),.003,6)
    # Board rails and a narrow actual acoustic slat screen below the existing
    # projector backing. The projection picture itself is untouched.
    for y,z in [(4.213,.135),(4.221,.872)]:
        B('lesson_front_joinery','oak_edge',(0,y,z),(7.81,.056,.031))
    for j in range(50):
        x=-3.90+.159*j
        B('lesson_front_joinery','oak_edge',(x,4.207,.494),(.029,.049,.696))
    # Shallow cornice and small recessed maintenance race, clear of screen.
    B('lesson_front_joinery','enamel',(0,4.249,2.954),(7.91,.132,.068))
    for x in [-2.49,2.49]:
        B('lesson_front_joinery','anodised',(x,4.23,1.77),(.039,.032,2.22))


def pack(model,path):
    raw=path.read_bytes();n=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+n]);out=bytearray(raw[28+n:])
    tex={}
    for k,(mime,data) in model._training_maps.items():
        off=len(out);out.extend(align(data));g['bufferViews'].append(dict(buffer=0,byteOffset=off,byteLength=len(data)))
        g['images'].append(dict(name=k,mimeType=mime,bufferView=len(g['bufferViews'])-1));g['textures'].append(dict(source=len(g['images'])-1));tex[k]=len(g['textures'])-1
    for m in g['materials']:
        name=m['name'];p=m['pbrMetallicRoughness'];kind=(
            'plaster' if name in ('wall','ceiling','exterior_plaster','prep_paint') else
            'oak' if name in ('wood_face','oak_edge') else 'stone' if name in ('floor','noble') else
            'weave' if name in ('textile','soundpanel','case_linen') else 'brick' if name=='brick_ochre' else None)
        if kind:
            m['normalTexture']={'index':tex[kind+'_n'],'scale':{'plaster':.36,'oak':.29,'stone':.50,'weave':.38,'brick':.70}[kind]}
            p['metallicRoughnessTexture']={'index':tex[kind+'_r']};p['roughnessFactor']=1.
        if name in ('clear_glass','beam_falloff'):
            m.update(alphaMode='BLEND',doubleSided=True)
            p['baseColorFactor'][-1]=.055 if name=='clear_glass' else .13
            if name=='beam_falloff':
                # Stage intentionally honours transparency only on clear_glass.
                # Beam's per-pixel alpha map is separate from the window pane.
                m['name']='clear_glass'
        if name in ('bright_diffuser','warmemit'):m['emissiveFactor']=[.44,.37,.21]
        if name.startswith('leaf_'):m['doubleSided']=True
    practicals(g)
    g['buffers'][0]['byteLength']=len(out);j=align(js(g),b' ')
    path.write_bytes(struct.pack('<III',0x46546c67,2,28+len(out)+len(j))+struct.pack('<II',len(j),0x4e4f534a)+j+struct.pack('<II',len(out),0x004e4942)+out)


def desk(w,n,x,y):
    # Boat-shaped corners and a reverse bevel at underside, flush 945.5mm
    # height for the existing placed notebook and actual hand contacts.
    def ring(a,b,r,z):
        return [(x+sx*(a-r)+r*math.cos(th+j*math.pi/12),
                 y+sy*(b-r)+r*math.sin(th+j*math.pi/12),z)
                for sx,sy,th in [(1,1,0),(-1,1,math.pi/2),(-1,-1,math.pi),(1,-1,3*math.pi/2)]
                for j in range(7)]
    layers=[ring(.784,.293,.036,.9005),ring(.805,.310,.046,.908),ring(.805,.310,.046,.9405),ring(.801,.306,.042,.9455)]
    w.mesh[n]['wood_face'].face(layers[-1]);w.mesh[n]['wood_face'].face(layers[0][::-1])
    for k,(a,b) in enumerate(zip(layers,layers[1:])):
        for j in range(len(a)):
            u=(j+1)%len(a);w.quad(n,'oak_edge' if k!=1 else 'wood_face',a[j],a[u],b[u],b[j])
    # Thin recessed powder-coated apron and bolted brackets replace a solid
    # second tabletop. Metalwork sits back 44mm from the plank edge.
    for dx in [-.725,.725]:
        w.box(n,'enamel',(x+dx,y,.865),(.037,.537,.069))
    for dy in [-.242,.242]:
        w.box(n,'anodised',(x,y+dy,.865),(1.444,.033,.062))
    for dx in [-.683,.683]:
        for dy in [-.260,.260]:
            w.tube(n,'steel',(x+dx,y+dy,.865),(x+dx,y+dy*1.019,.865),.009,10)
    # The user requested an inhabited room; ordinary objects only. A tactile
    # hook for a satchel under the apron; does not approach any actor.
    w.tube(n,'anodised',(x+.608,y-.203,.861),(x+.608,y-.203,.796),.007,8)
    w.tube(n,'anodised',(x+.608,y-.203,.796),(x+.608,y-.231,.796),.007,8)


def chair(w,n,x,y):
    # Curved beech-and-fabric seat instead of perfectly rectangular blocks.
    def shell(a,b,r,z):
        ring=[]
        for sx,sy,th in [(1,1,0),(-1,1,math.pi/2),(-1,-1,math.pi),(1,-1,3*math.pi/2)]:
            for j in range(6):
                xx=sx*(a-r)+r*math.cos(th+j*math.pi/10);yy=sy*(b-r)+r*math.sin(th+j*math.pi/10)
                ring.append((x+xx,y+yy,z+.009*(xx/a)**2-.007*max(0,yy/b)))
        return ring
    low=shell(.220,.207,.064,.425);rim=shell(.229,.217,.071,.445);edge=shell(.223,.213,.066,.461)
    for k,(al,bl) in enumerate([(low,rim),(rim,edge)]):
        for j in range(len(al)):
            a=(j+1)%len(al);w.quad(n,'oak_edge' if k==0 else 'textile',al[j],al[a],bl[a],bl[j])
    w.mesh[n]['oak_edge'].face(low[::-1]);w.mesh[n]['textile'].face(edge)
    # The back bows by 27mm away from the torso; round ends and a distinct top
    # edge, with paired low-gloss mounting rivets.
    axis=[-.222,-.212,-.18,-.114,0,.114,.18,.212,.222]
    for j in range(len(axis)-1):
        xa,xb=axis[j:j+2]
        def p(xx,front,top):
            rel=xx/.222
            z=(.886-.034*abs(rel)**5) if top else (.577+.02*abs(rel)**5)
            yy=y-.223+.029*rel*rel+.029*(1 if not top else 0)+(.026 if front else 0)
            return (x+xx,yy,z)
        w.quad(n,'textile',p(xb,1,0),p(xa,1,0),p(xa,1,1),p(xb,1,1))
        w.quad(n,'oak_edge',p(xa,0,0),p(xb,0,0),p(xb,0,1),p(xa,0,1))
        w.quad(n,'oak_edge',p(xa,1,1),p(xa,0,1),p(xb,0,1),p(xb,1,1))
        w.quad(n,'oak_edge',p(xa,1,0),p(xb,1,0),p(xb,0,0),p(xa,0,0))
        if j==0:w.quad(n,'oak_edge',p(xa,0,0),p(xa,0,1),p(xa,1,1),p(xa,1,0))
        if j==len(axis)-2:w.quad(n,'oak_edge',p(xb,1,0),p(xb,1,1),p(xb,0,1),p(xb,0,0))
    for dx in [-.155,.155]:
        w.tube(n,'anodised',(x+dx,y-.186,.739),(x+dx,y-.175,.739),.010,10)
    for dx in (-.184,.184):
        for dy in (-.17,.17):
            w.tube(n,'gasket',(x+dx,y+dy,.001),(x+dx*.994,y+dy*.992,.043),.018,10,.017)


def practicals(g):
    # Inner tables retain the existing practical lighting setup. These local
    # fills illuminate the two newly modelled spaces where the old lighting
    # only had to illuminate an opaque wall. Ranges stop inside the court /
    # prep room; neither light follows an actor or a camera. KHR is core to
    # the project's bundled GLTFLoader; no external materials or plugins.
    ext='KHR_lights_punctual'
    lights=[('Prep strip',(-5.51,3.54,2.85),[1.0,.864,.673],21,4.0),
            ('Court sky', (9.17,6.65,5.84),[.80,.91,1.0],122,12.0),
            ('Court reflection',(10.93,13.4,4.15),[.99,.92,.78],82,11.0)]
    g.setdefault('extensionsUsed',[]).append(ext);g.setdefault('extensions',{})[ext]={'lights':[]}
    for name,(x,y,z),c,i,r in lights:
        lamp={'name':name,'type':'point','color':c,'intensity':i,'range':r}
        k=len(g['extensions'][ext]['lights']);g['extensions'][ext]['lights'].append(lamp)
        g['scenes'][0]['nodes'].append(len(g['nodes']));g['nodes'].append({'name':name.replace(' ','_'),'translation':[x,z,-y],'extensions':{ext:{'light':k}}})


def brick(w):
    # Tiled running bond at true scale: wall UVs cover ~1.2m, 16 courses
    # (75.3mm) and 5 stretchers (241mm) with recessed mineral mortar.
    d=640;y,x=np.mgrid[:d,:d];row=y//40;u=(x+64*(row%2))%128;v=y%40
    rnd=np.random.default_rng(70508);noise=rnd.normal(0,1.3,(d,d))
    lip=np.minimum.reduce([u+0.,127-u+0.,v*1.03,39.-v])+noise*.34
    m=np.clip((lip-1.4)/2.3,0,1)
    tones=np.array([[153,112,89],[151,114,97],[165,128,102],[143,106,84],[159,118,92],[171,135,108]])
    idx=rnd.integers(0,len(tones),(16,5));base=tones[idx[row,(x//128+(x%128+64*(row%2))//128)%5]]
    broad=np.cos((x/d*6.28)*3+.59*np.sin(y/d*6.28))*np.sin((y/d*6.28)*5)
    grain=rnd.normal(0,4.,(d,d))+3.1*broad
    c=np.array([163,158,142])*(1-m[:,:,None])+(base+grain[:,:,None])*m[:,:,None]
    w.maps['brick_fired']=encoded(rgb8(c));w.mat('brick_ochre','eddfce',.89,0,'brick_fired')
    relief=m*.26+grain*.0021;dx=np.roll(relief,-1,1)-np.roll(relief,1,1);dy=np.roll(relief,-1,0)-np.roll(relief,1,0)
    no=np.stack((-dx,dy,np.ones_like(dx)),axis=-1);no/=np.linalg.norm(no,axis=-1)[:,:,None]
    w._training_maps['brick_n']=encoded(rgb8(127.5+127.5*no))
    w._training_maps['brick_r']=encoded(rgb8(np.stack((x*0+255,(232-18*m+grain*.4),x*0),axis=-1)))


def yard_finish(w):
    B=w.box;T=w.tube;n='court_service_wing'
    # Continuous interior return 2.35m behind outer piers; no gaps into void.
    B(n,'prep_paint',(17.50,6.12,2.18),(.19,25.8,4.36));B(n,'floor',(16.2,6.12,-.036),(2.84,25.8,.072))
    B(n,'ceiling',(16.22,6.12,4.39),(2.86,25.8,.12))
    for j in range(9):
        yy=-5.4+j*2.94
        B(n,'brick_ochre',(14.727,yy,2.06),(.102,.40,4.12));B(n,'brick_ochre',(14.734,yy+1.47,3.54),(.09,2.71,.56))
        B(n,'noble',(14.647,yy+1.47,3.263),(.244,2.72,.071));B(n,'anodised',(14.641,yy+1.47,3.135),(.272,2.60,.085))
        for dz in [0,.064,.13]:B(n,'anodised',(14.604,yy+1.47,3.019+dz),(.043,2.53,.022))
        B(n,'oak_edge',(14.696,yy+1.05,1.081),(.235,1.57,.087))
        cx=16.48;cy=yy+1.51;B(n,'wood_face',(cx,cy,1.030),(.64,1.57,.069))
        for end in [-.67,.67]:B(n,'anodised',(cx,cy+end,.50),(.51,.053,1.0))
        for k in range(3):B(n,'enamel',(cx+.10,cy-.46+k*.34,.73),(.32,.288,.31))
        for k in range(3+(j%3)):
            B(n,['file_clay','file_navy','file_sage'][k%3],(cx-.154+(k%2)*.107,cy-.51+k*.210,1.184),(.193,.177,.238+.013*(k%2)))
        if j%2==0:
            B(n,'anodised',(14.618,yy+1.09,1.476),(.08,.57,.305))
            for k in range(6):B(n,'gasket',(14.57,yy+1.09,1.358+k*.044),(.023,.489,.015))
        if j%3!=1:
            T(n,'anodised',(14.665,yy-.104,.13),(14.665,yy-.104,4.47),.040,14)
            for z in [.72,2.16,3.77]:B(n,'shelf_dark',(14.710,yy-.104,z),(.076,.124,.062))
    # Open timber pergola mid-plane, distinct supports, cast brackets and gutter.
    for j in range(3):
        y=2.06+2.67*j;x=8.67
        B(n,'enamel',(x,y,1.32),(.085,.085,2.64));T(n,'anodised',(x,y,2.11),(x+.47,y,2.60),.023)
        B(n,'anodised',(x+.70,y,2.643),(1.60,.076,.085))
    for k in range(8):B(n,'oak_edge',(8.61+k*.196,4.74,2.694+.018*k),(.081,5.75,.081))
    T(n,'anodised',(8.48,1.80,2.642),(8.48,7.64,2.642),.046,12)
    for j,(xx,yy,h) in enumerate([(7.44,2.20,1.37),(7.52,2.91,1.59),(7.32,3.40,1.30),(8.10,4.46,1.68),(7.94,5.00,1.52),(8.03,5.66,1.45),(8.04,6.48,1.52)]):
        plant(w,xx,yy,-.010,h,56+j)


def west_details(w):
    B=w.box;T=w.tube;n='prep_detail'
    x,y=-6.66,2.56;B(n,'wood_face',(x,y,1.032),(.58,.93,.039))
    for dy in [-.376,.376]:B(n,'enamel',(x,y+dy,.52),(.465,.034,1.022))
    for j in range(4):
        yy=y+.21-j*.119;T(n,'paper',(x-.145,yy,1.114),(x+.201,yy,1.114),.062,16)
        T(n,'file_clay',(x-.022,yy,1.114),(x+.005,yy,1.114),.063,16)
    B(n,'oak_edge',(-7.327,y,1.91),(.050,1.07,.75));B(n,'case_linen',(-7.294,y,1.91),(.030,1.003,.678))
    for j in range(5):
        yy=y-.394+j*.186
        for k in range(2):B(n,['file_sage','terra','file_chalk','wood_face','enamel'][(j+2*k)%5],(-7.257,yy,1.80+k*.211+j*.006),(.032,.145,.150))
    for z in [2.713,2.762]:T(n,'anodised',(-7.341,-2.61,z),(-7.341,8.35,z),.014,8)
    for yy in [-1.6,.96,2.28,4.24,6.14,8.05]:B(n,'file_chalk',(-7.352,yy,2.739),(.069,.051,.121))
