"""Small domestic details seen through the two authentic E08 side windows.
West: ceiling-pulley laundry drying rack, two distinct hanging, hemmed towels.
East: a narrow wicker linen cart and rooted living plants in the existing pots.
All dimensions are metres, all meshes and the three original maps are generated
locally. Nothing is placed between the cast and the physical windows.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import io, json, math, random, struct
from PIL import Image
from e03_court_model import Model, align, js
from e07_key_return import combine_static
WEST='court_west_airer'
EAST='court_east_linen'
PLANTS='court_east_planted_sill'
TEX='court_woven_checks'
CLOTH='court_laundry_linen'
W=384
H=384

def maps():
    """Over-under yarn, a muted tea towel and washed ochre stripe, no image source."""
    images=[Image.new('RGB',(W,H)) for _ in range(3)]
    p=[v.load() for v in images];r=random.Random(528092)
    for y in range(H):
        row=y//128;yy=y%128
        for x in range(W):
            a=math.cos(x*math.pi*.55);b=math.cos(yy*math.pi*.53);n=r.uniform(-3.6,3.6)
            c=((205,186,149),(152,101,83),(161,163,130))[row]
            if row==0 and (x%148 in range(31,35) or x%148 in range(39,44)):c=(101,133,126)
            if row==0 and yy in (20,21,24,25,103,104,107,108):c=(131,148,125)
            if row==1 and x%46<4:c=(213,176,139)
            if row==1 and yy%30<3:c=(201,158,121) if x%46>=4 else (237,210,177)
            if row==2 and (x%45<6):c=(117,131,110)
            gain=(a*.47+b*.44+a*b*.28)*6.0+2.7*math.sin(x*.027+row)+1.4*math.cos(yy*.11)+n
            p[0][x,y]=tuple(max(0,min(255,round(q+gain))) for q in c)
            p[1][x,y]=(round(128+17*math.sin(x*math.pi*.55)),round(128+15*math.sin(yy*math.pi*.53)),252)
            p[2][x,y]=(255,max(0,min(255,round(227+n+a*4.5+b*2))),0)
    out=[]
    for im in images:
        b=io.BytesIO();im.save(b,'JPEG',quality=90,subsampling=0,optimize=True);out.append(b.getvalue())
    return out

def room(albedo):
    m=Model();m.maps[TEX]=('image/jpeg',albedo)
    for key,c,r,me in [('court_laundry_steel','77837a',.58,.40),('court_laundry_oak','b39670',.79,0),
        ('court_laundry_rope','b9af91',.94,0),('court_laundry_wicker','a58058',.88,0),
        ('court_pelargonium','85946b',.89,0),('court_leaf_shadow','536c52',.91,0),
        ('court_petals','ab7169',.90,0)]:
        m.mat(key,c,r,me)
    m.mat(CLOTH,'ffffff',.99,0,TEX)
    metal='court_laundry_steel';oak='court_laundry_oak';rope='court_laundry_rope';wicker='court_laundry_wicker'
    tube=m.tube;box=m.box
    # A ceiling-hung airer lives inside the room: straps reach the real soffit
    # at 2.888 m. Rise and return of the lines separate rack from glazing.
    X=-8.51;top=2.255
    for yy in (2.12,4.62):
        box(WEST,metal,(X,yy,2.882),(.182,.141,.04))
        tube(WEST,metal,(X,yy,2.76),(X,yy,2.871),.047,12)
        for xx in (X-.16,X+.16):
            tube(WEST,rope,(X,yy,2.811),(xx,yy,top+.036),.009,7)
        tube(WEST,oak,(X-.235,yy,top),(X+.235,yy,top),.026,10)
    for xx in (X-.141,X+.141):tube(WEST,oak,(xx,2.105,top+.001),(xx,4.637,top+.001),.015,10)
    # A small hand-cleat and sloping return cord attach to the side wall.
    tube(WEST,rope,(X,4.62,2.795),(X,5.092,2.743),.007,7)
    tube(WEST,rope,(X,5.092,2.743),(X,5.092,1.396),.008,7)
    box(WEST,oak,(X,5.094,1.383),(.118,.046,.042))
    def fabric(lo,hi,base,height,slot,phase):
        # Actual folded cloth: two visible faces, short returned layer beyond
        # the airer bar and asymmetric drape; not a flat image rectangle.
        cols=18;rows=12;xx=X+.141
        def pos(u,v,back=False):
            bow=math.sin(math.pi*u);fold=math.sin(2*math.pi*(2.45*u+.07*math.sin(v*2)+phase))
            h=height*(.98+.055*math.sin(4.6*u+phase)+.036*math.sin(12*u)) if not back else .183+.025*bow
            return (xx+(.015 if not back else -.021)+((.016 if not back else -.011)+v*.043)*fold+.022*v*v*bow,
                    lo+(hi-lo)*u-.036*math.sin(2*math.pi*u)*v,
                    base+.031*(1-bow)-h*v-.022*bow*(1-v))
        def uv(u,v):return (.015+u*.97,(slot+.025+v*.95)/3)
        for back in (False,True):
            for i in range(cols):
                for j in range(rows if not back else 3):
                    nr=rows if not back else 3; us=[i/cols,(i+1)/cols];vs=[j/nr,(j+1)/nr]
                    c=[(us[0],vs[0]),(us[1],vs[0]),(us[1],vs[1]),(us[0],vs[1])]
                    if not back:c.reverse()
                    m.quad(WEST,CLOTH,*[pos(u,v,back) for u,v in c],[uv(u,v if not back else v*.18) for u,v in c])
        # cloth actually folds over the wooden rail: not two detached planes
        for i in range(cols):
            l=i/cols;r=(i+1)/cols
            m.quad(WEST,CLOTH,pos(l,0),pos(r,0),pos(r,0,True),pos(l,0,True),[uv(l,0),uv(r,0),uv(r,.03),uv(l,.03)])
        for u in (.15,.84):
            x,y,z=pos(u,0);box(WEST,oak,(x+.004,y,z+.013),(.045,.018,.071))
    fabric(2.18,3.245,top+.016,.81,0,.19)
    fabric(3.71,4.515,top+.020,.64,1,.41)

    # Narrow public linen cart. Four feet actually touch the interior floor;
    # bent timber rails hold spaced wicker laths instead of a solid basket cube.
    cx=8.67;cy=4.72;dx=.43;dy=.78
    for x in (cx-dx/2,cx+dx/2):
        for y in (cy-dy/2,cy+dy/2):
            box(EAST,oak,(x,y,1.016),(.045,.046,1.494))
    for z in (.42,1.08,1.778):
        for i in range(5):box(EAST,oak,(cx-dx/2+.047+i*.083,cy,z),(.066,dy+.056,.034))
        for x in (cx-dx/2,cx+dx/2):box(EAST,metal,(x,cy,z-.038),(.018,dy+.040,.063))
    for zz,hh in ((1.102,.314),(1.799,.271)):
        width=.68 if zz<1.3 else .565;depth=.35
        # Rails and flattened slats are offset in alternate courses, allowing
        # a little light through at the open top and between threads.
        for level in range(6):
            z=zz+.024+level*(hh-.044)/5
            for sign in (-1,1):
                box(EAST,wicker,(cx+sign*(depth/2+.003*(level%2)),cy,z),(.012,width,.022))
                box(EAST,wicker,(cx,cy+sign*width/2,z),(depth,.012,.022))
        for i in range(12):
            u=(i+.5)/12
            for sign in (-1,1):box(EAST,wicker,(cx+sign*depth/2,cy+width*(u-.5),zz+hh/2),(.013,.013,hh))
        for sign in (-1,1):
            box(EAST,oak,(cx+sign*depth/2,cy,zz+hh),(.022,width+.024,.022))
            box(EAST,oak,(cx,cy+sign*width/2,zz+hh),(depth+.024,.022,.022))
        # Folded textiles sit inside the basket's upper lip.
        if zz>1.3:
            for i in range(3):
                x0=cx-depth*.42;x1=cx+depth*.39;y0=cy-width*.43+i*.012;y1=cy+width*.43-i*.021
                z=zz+hh-.030+i*.024
                m.quad(EAST,CLOTH,(x0,y0,z),(x1,y0,z+.009),(x1,y1,z+.021),(x0,y1,z+.014),[(.15,.70),(.65,.70),(.65,.96),(.15,.96)])
                m.quad(EAST,CLOTH,(x0,y1,z+.014),(x0,y0,z),(x0,y0,z-.019),(x0,y1,z-.009),[(.2,.7),(.6,.7),(.6,.73),(.2,.73)])
    # Leaves and bloom heads are rooted in the original two actual pots. The
    # existing soil circles, pot rims and shelf remain completely untouched.
    rng=random.Random(52582)
    def plant(y,z,scale,flower):
        foot=(7.92,y,z-.006);leaf='court_pelargonium';vein='court_leaf_shadow'
        def point(a,r,d):return (foot[0]+math.cos(a)*r*scale,foot[1]+math.sin(a)*r*scale,z+d*scale)
        for branch in range(8):
            a=branch*2.400+rng.uniform(-.17,.17);le=rng.uniform(.135,.202);height=rng.uniform(.17,.316)
            mid=point(a,.035,height*.42);tip=point(a,.104,height*.81)
            tube(PLANTS,vein,foot,mid,.0043*scale,6);tube(PLANTS,vein,mid,tip,.0033*scale,6)
            origin=tip;r=le*.50
            def pos(l,s,h):
                return (origin[0]+scale*(math.cos(a)*l-math.sin(a)*s),origin[1]+scale*(math.sin(a)*l+math.cos(a)*s),origin[2]+scale*h)
            # Five lobes, not billboard quads: raised folded midrib, asymmetric
            # crenellations and dipped edge all generate honest shape in shade.
            cen=pos(r*.66,0,.027);ring=[]
            for j in range(16):
                q=2*math.pi*j/16;rad=1+.095*math.cos(5*q+branch*.3)
                ring.append(pos(r*.65-r*.95*math.cos(q)*rad,.87*r*math.sin(q)*rad,.009-.013*abs(math.sin(q))+.007*math.cos(3*q)))
            for j in range(16):m.mesh[PLANTS][leaf if j%5 else vein].face([cen,ring[j],ring[(j+1)%16]])
            tube(PLANTS,vein,origin,cen,.0018*scale,5)
        if flower:
            for i in range(3):
                a=i*2.1+.2;stem=point(a,.081,.36+.025*i);tube(PLANTS,vein,foot,stem,.0034*scale,7)
                for j in range(5):
                    ang=j*2.4+i;xx=stem[0]+.019*math.cos(ang);yy=stem[1]+.019*math.sin(ang);zz=stem[2]-.008*(j%3)
                    for k in range(5):
                        u=k*2*math.pi/5;v=u+.54;w=u+1.05
                        m.mesh[PLANTS]['court_petals'].face([(xx,yy,zz),(xx+.012*math.cos(u),yy+.012*math.sin(u),zz+.009),(xx+.014*math.cos(v),yy+.014*math.sin(v),zz+.012),(xx+.012*math.cos(w),yy+.012*math.sin(w),zz+.007)])
    plant(2.9776,1.57,1.0,True);plant(3.2016,1.526,.79,False)
    return m

def fit(source,output):
    source,output=map(Path,(source,output));imgs=maps()
    with TemporaryDirectory(prefix='p52-e08-interiors-') as name:
        extra=Path(name)/'rooms.glb';room(imgs[0]).emit(extra);combine_static(extra,source)
        data=extra.read_bytes();k=struct.unpack_from('<I',data,12)[0];g=json.loads(data[20:20+k]);b=bytearray(data[28+k:])
        assert sum(o['name']==WEST for o in g['nodes'])==1
        mat=next(x for x in g['materials'] if x['name']==CLOTH);mat['doubleSided']=True
        for n in ('court_pelargonium','court_leaf_shadow','court_petals'):next(x for x in g['materials'] if x['name']==n)['doubleSided']=True
        for tag,raw in zip(('yarn-normal','yarn-roughness'),imgs[1:]):
            v=len(g['bufferViews']);im=len(g['images']);tx=len(g['textures'])
            g['bufferViews'].append(dict(buffer=0,byteOffset=len(b),byteLength=len(raw)));b.extend(align(raw))
            g['images'].append({'name':TEX+'-'+tag,'mimeType':'image/jpeg','bufferView':v});g['textures'].append({'source':im})
            if tag=='yarn-normal':mat['normalTexture']={'index':tx,'scale':.34}
            else:mat['pbrMetallicRoughness']['metallicRoughnessTexture']={'index':tx}
        g['buffers'][0]['byteLength']=len(b);raw=align(js(g),b' ')
        output.write_bytes(struct.pack('<III',0x46546c67,2,28+len(raw)+len(b))+struct.pack('<II',len(raw),0x4e4f534a)+raw+struct.pack('<II',len(b),0x004e4942)+b)
if __name__=='__main__':
    import sys
    fit(*sys.argv[1:3])
