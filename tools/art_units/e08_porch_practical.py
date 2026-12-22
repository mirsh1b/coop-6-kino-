"""Supply the existing invisible public canopy bulb with a fitted glass housing.
Its emitting origin and effective range do not move. Only this fixture's warm
output is adjusted to reveal the shaded close-up; no global/exposure change.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import json,struct,math
from e03_court_model import Model,align,js
from e07_key_return import combine_static
NODE='court_canopy_opal_bulkhead'
KEY='night_canopy_static_emitter'
X,Y=-.12,4.62

def body():
    m=Model();m.mat('court_porch_enamel','c6bdab',.63,.18);m.mat('court_porch_cage','818779',.55,.47);m.mat('court_porch_opal','e5dec7',.38,0)
    shell='court_porch_enamel';wire='court_porch_cage';opal='court_porch_opal';tau=2*math.pi;N=32
    # A ribbed oblong late-century hermetic lamp, assembled by rings. The top
    # plate intersects the actual corrugated roof; its lower concentric collar
    # seals the pressed lens rather than leaving the emitter hanging in space.
    def ring(a,b,mat,flutes=False):
        for i in range(N):
            def p(q,k):
                xx,yy,z=k;s=1+.014*math.cos(16*q) if flutes else 1
                return X+s*xx*math.cos(q),Y+s*yy*math.sin(q),z
            l,r=tau*i/N,tau*(i+1)/N
            m.quad(NODE,mat,p(r,a),p(l,a),p(l,b),p(r,b))
    cross=[(.190,.106,2.566),(.192,.109,2.542),(.177,.100,2.529),(.167,.094,2.519)]
    for a,b in zip(cross,cross[1:]):ring(a,b,shell)
    ring((.168,.095,2.521),(.168,.095,2.509),wire)
    lens=[(.160,.086,2.511),(.156,.084,2.501),(.142,.075,2.478),(.123,.063,2.463),(.094,.049,2.451),(.013,.007,2.447)]
    for a,b in zip(lens,lens[1:]):ring(a,b,opal,True)
    m.tube(NODE,opal,(X,Y,2.446),(X,Y,2.448),.014,15)
    for dx in (-.11,0,.11):
        frac=math.sqrt(max(.01,1-(dx/.177)**2));half=.093*frac
        knots=[]
        for i in range(7):
            q=math.pi*i/6
            knots.append((X+dx,Y+half*math.cos(q),2.521-(.083 if dx==0 else .064)*math.sin(q)))
        for a,b in zip(knots,knots[1:]):m.tube(NODE,wire,a,b,.0028,6)
    for dx in (-.173,.173):
        m.tube(NODE,wire,(X+dx,Y,2.518),(X+dx,Y,2.538),.008,6)
    # A short surface flex, clipped to sheet metal rather than a loose tie.
    m.tube(NODE,wire,(X+.165,Y,2.546),(X+.40,Y,2.546),.006,8)
    m.box(NODE,shell,(X+.374,Y,2.55),(.018,.031,.023))
    return m

def fit(source,target):
    with TemporaryDirectory(prefix='p52-e08-opal-') as name:
        f=Path(name)/'part.glb';body().emit(f);combine_static(f,Path(source));raw=f.read_bytes();s=int.from_bytes(raw[12:16],'little');g=json.loads(raw[20:20+s]);tail=raw[20+s:]
        assert sum(o['name']==NODE for o in g['nodes'])==1
        lamp=next(o for o in g['nodes'] if o['name']==KEY)
        lights=g['extensions']['KHR_lights_punctual']['lights'];light=lights[lamp['extensions']['KHR_lights_punctual']['light']]
        assert len(lights)==2 and light['range']==4.85 and lamp['translation']==[-.12,2.49,-4.62] and light['intensity']==8.2
        light.update(intensity=11.4,color=[1,.815,.665])
        shade=next(m for m in g['materials'] if m['name']=='court_porch_opal');shade['emissiveFactor']=[.64,.42,.245]
        j=align(js(g),b' ');Path(target).write_bytes(struct.pack('<III',0x46546c67,2,20+len(j)+len(tail))+struct.pack('<II',len(j),0x4e4f534a)+j+tail)
if __name__=='__main__':
    import sys
    fit(*sys.argv[1:3])
