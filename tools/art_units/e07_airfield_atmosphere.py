"""Original shot-local atmosphere for the two E07 terminal-window lenses.
No replacement of the transit model, shared grants, plane motion, or actor tracks.
The terminal has open window bays, not glass: all new depth is outside.
"""
from io import BytesIO
import json
import struct
from math import sin, cos, pi
from pathlib import Path
import random
from PIL import Image
from e03_court_model import Model, ROOT
from transit_reels import terminal_wind

MODEL='assets/visual/e07_airfield_atmosphere.glb'
IDS=('E07.S05.P09','E07.S05.P10')

def daylight():
    # A deterministically authored soft cloud deck. Frequencies are fixed in the
    # exterior world; none of the variation is screen noise or a frame overlay.
    W,H=768,288
    rnd=random.Random(243305)
    def field(w,h):
        patch=Image.new('L',(w,h))
        patch.putdata([rnd.randrange(12,245) for _ in range(w*h)])
        return patch.resize((W,H),Image.Resampling.BICUBIC)
    coarse,med,fine=[v.load() for v in (field(11,10),field(32,23),field(79,54))]
    def mix(a,b,x): return [u+(v-u)*x for u,v in zip(a,b)]
    def bound(x): return min(1,max(0,x))
    def smooth(x):x=bound(x);return x*x*(3-2*x)
    rows=[]
    for j in range(H):
        height=1-j/(H-1)
        for i in range(W):
            x=i/(W-1)
            sky=mix((153,172,174),(48,91,129),smooth((height+.03)/.92))
            n=(.59*coarse[i,j]+.30*med[i,j]+.11*fine[i,j])/255
            axis=.31+.095*sin(x*5.2+.63)+.043*sin(x*11.7)
            mass=bound((n-.30)*3.1)*max(0,1-abs(height-axis)/.265)
            mass+=.24*bound((n-.41)*4.4)*max(0,1-abs(height-(.62+.07*cos(x*8.6)))/.21)
            sky=mix(sky,(216,210,193),smooth(mass)*.92)
            rows.append(tuple(int(bound(v/255)*255+.5) for v in sky))
    im=Image.new('RGB',(W,H));im.putdata(rows);stream=BytesIO();im.save(stream,'JPEG',quality=90,optimize=True)
    return 'image/jpeg', stream.getvalue()

def exterior():
    kit=Model()
    kit.maps['daylight']=daylight()
    for name,color,rough,metal,tex in [
        ('haze_sky','ffffff',1,0,'daylight'),
        ('ridge_haze','71858c',.97,0,None),('roof_fog','71848b',.88,.04,None),
        ('roof_slate','525f68',.72,.18,None),('roof_lip','a6aaa2',.63,.24,None),
        ('exterior_vent','64777c',.51,.27,None),('vent_shadow','343f46',.87,.05,None),
        ('mast_paint','7f8987',.56,.36,None),('windsock_warm','be6748',.93,0,None),
        ('windsock_pale','d8cbb1',.88,0,None)]:
        kit.mat('air_'+name,color,rough,metal,tex)
    # A shallow curved sky (~54—66m out), always behind the far aircraft.
    # A lower ridge at ~45m and working roofs at 23—30m create real parallax,
    # even with the two seats' two-metre lens separation. The flight stays open.
    for i in range(12):
        def p(j,z):
            a=(-.82+1.64*j/12)
            return (69*sin(a),64*cos(a)+2,z)
        kit.quad('air_window_daylight','air_haze_sky',p(i,-6),p(i+1,-6),p(i+1,36),p(i,36),
                 uv=[(i/12,1),((i+1)/12,1),((i+1)/12,0),(i/12,0)])
    rnd=random.Random(52524)
    last=None
    for i in range(81):
        x=-49+i*1.225
        z=3.0+.48*sin(x*.13)+.29*cos(x*.21)+rnd.uniform(-.27,.28)
        y=43.8+.34*cos(x*.14)
        if last:
            lx,ly,lz=last;kit.quad('air_distant_ridgeline','air_ridge_haze',(lx,ly,.05),(x,y,.05),(x,y,z),(lx,ly,lz))
        last=(x,y,z)
    def box(n,m,p,d):kit.box('air_'+n,'air_'+m,p,d)
    def tube(n,m,p,q,r):kit.tube('air_'+n,'air_'+m,p,q,r,8)
    for i,(x,y,level,width) in enumerate([(-17.7,22.9,3.98,7.1),(-7.3,25.9,4.15,7.4),(.7,28.3,3.67,5.6),(8.2,26.8,4.02,6.1),(16.6,24,3.82,5.8)]):
        box('service_roofs','roof_fog',(x,y,level-.42),(width,3.5,.84))
        box('drip_edges','roof_lip',(x,y-1.81,level+.039),(width+.21,.13,.087))
        box('service_roofs','roof_slate',(x,y,level+.02),(width+.20,3.6,.09))
        box('vent_bases','roof_slate',(x-.56,y-.24,level+.13),(1.60,.95,.20))
        box('vent_cowls','exterior_vent',(x-.56,y-.24,level+.41),(1.36,.71,.47))
        for j in range(5):box('vent_louvres','vent_shadow',(x-1.02+j*.222,y-.604,level+.42),(.136,.028,.29))
        for j in (0,1):
            u=x+width*.29+j*.38
            tube('short_flanges','mast_paint',(u,y+.19,level),(u,y+.19,level+.32+j*.20),.098)
            box('vent_caps','roof_slate',(u,y+.19,level+.34+j*.20),(.29,.29,.066))
    # Municipal aerodrome windsock. Matte fabric; five broad tapered sections,
    # horizontal beyond the two nearest roofs and below the recorded flight.
    origin=(8.8,24.5,5.38)
    tube('windsock_pole','mast_paint',(origin[0],origin[1],3.08),origin,.042)
    for i in range(5):
        d0=.29*i;d1=.29*(i+1)
        def centre(d):return (origin[0]+d,origin[1]-.14*d,origin[2]-.16*d*d)
        kit.tube('air_wind_fabric','air_'+('windsock_warm' if i%2==0 else 'windsock_pale'),
                 centre(d0),centre(d1),.16-.062*d0,14,.16-.062*d1)
    # Give the windsock a genuine pivot, not a spin around world origin.
    for surf in kit.mesh['air_wind_fabric'].values():
        surf.p=[(x-origin[0],y-origin[2],z+origin[1]) for x,y,z in surf.p]
    return kit

def build(root=ROOT):
    root=Path(root);exterior().emit(root/MODEL)
    raw=(root/MODEL).read_bytes();size=struct.unpack_from('<I',raw,12)[0]
    model=json.loads(raw[20:20+size]);tail=raw[20+size:]
    sock=next(n for n in model['nodes'] if n['name']=='air_wind_fabric')
    sock['translation']=[8.8,5.38,-24.5]
    source=json.dumps(model,separators=(',',':')).encode();source+=b' '*(-len(source)%4)
    (root/MODEL).write_bytes(struct.pack('<III',0x46546c67,2,20+len(source)+len(tail))+struct.pack('<II',len(source),0x4e4f534a)+source+tail)
    path=root/'art/units/E07.json';doc=json.loads(path.read_bytes())
    for key in IDS:
        spec=doc['shots'][key];assert spec['model'].endswith('/e07_airview.glb') and spec.get('dressing',{}).get('model',MODEL)==MODEL
        spec['dressing']={'model':MODEL}
        clip=root/spec['clip'];motion=json.loads(clip.read_bytes())
        # Small nonrepeating crosswind, beginning and ending at rest. Same
        # physical fabric and curve from both authorised eyes; no random time.
        motion['props']['air_wind_fabric']=terminal_wind()
        clip.write_text(json.dumps(motion,ensure_ascii=False,separators=(',',':'))+'\n')
    path.write_text(json.dumps(doc,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n')

if __name__=='__main__':build()
