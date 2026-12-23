"""Preserve the public moving bed, cargo floor and three actual passenger seats across the E02.S03 location cut.

Offline input: the in-repository scene meshes, and the project's existing licensed
wooden table scan. No network, private props, or changes to characters/cameras.
Run from project root: python tools/art_support/e02_vehicle_continuity.py
"""
from copy import deepcopy
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import random, struct
from PIL import Image, ImageDraw
from e02_street_depth import ROOT,Model,unpack,align,js
from e02_transit_finish import seat_geometry


class Graft:
    """Copy only the selected neutral mesh and referenced data, not its neighbours."""
    def __init__(self,path):
        self.path=path; self.d,raw=unpack(path); self.bin=bytearray(raw)
    def has(self,name):return any(n['name']==name for n in self.d['nodes'])
    def graft(self,src,raw,names,parents=None):
        d=self.d; parents=parents or {}; tables={}
        def clone(key,i):
            cache=tables.setdefault(key,{})
            if i in cache:return cache[i]
            q=deepcopy(src[key][i])
            if key=='bufferViews':
                assert q['buffer']==0
                offset=q.get('byteOffset',0);data=raw[offset:offset+q['byteLength']]
                self.bin.extend(b'\0'*(-len(self.bin)%4));q['byteOffset']=len(self.bin);self.bin.extend(data)
            elif key=='accessors':
                assert 'sparse' not in q;q['bufferView']=clone('bufferViews',q['bufferView'])
            elif key=='images':
                assert 'uri' not in q;q['bufferView']=clone('bufferViews',q['bufferView'])
            elif key=='textures':
                q['source']=clone('images',q['source'])
                if 'sampler' in q:q['sampler']=clone('samplers',q['sampler'])
            elif key=='materials':
                for desc in [q,q.get('pbrMetallicRoughness',{})]:
                    for k,v in desc.items():
                        if k.endswith('Texture') and isinstance(v,dict):v['index']=clone('textures',v['index'])
            elif key=='meshes':
                for p in q['primitives']:
                    p['indices']=clone('accessors',p['indices']);p['attributes']={k:clone('accessors',v) for k,v in p['attributes'].items()};p['material']=clone('materials',p['material'])
            elif key=='nodes':
                assert 'children' not in q;q['mesh']=clone('meshes',q['mesh'])
            elif key!='samplers':raise ValueError(key)
            bucket=d.setdefault(key,[]);cache[i]=len(bucket);bucket.append(q);return cache[i]
        for name in names:
            if self.has(name):raise ValueError('duplicate local node: '+name)
            idx=next(i for i,n in enumerate(src['nodes']) if n['name']==name)
            dest=clone('nodes',idx);parent=parents.get(name)
            siblings=next(n for n in d['nodes'] if n['name']==parent).setdefault('children',[]) if parent else d['scenes'][d.get('scene',0)]['nodes']
            siblings.append(dest)
    def refit(self,src,data,name):
        node=next(n for n in self.d['nodes'] if n['name']==name)
        if node.get('extras',{}).get('seatFit')==2:return False
        prim=self.d['meshes'][node['mesh']]['primitives']
        after=src['meshes'][next(n for n in src['nodes'] if n['name']==name)['mesh']]['primitives']
        for left,right in zip(prim,after,strict=True):
            for key in ('POSITION','NORMAL'):
                a,b=self.d['accessors'][left['attributes'][key]],src['accessors'][right['attributes'][key]]
                v,w=self.d['bufferViews'][a['bufferView']],src['bufferViews'][b['bufferView']]
                assert a['count']==b['count'] and v['byteLength']==w['byteLength'] and not (v.get('byteStride') or w.get('byteStride'))
                i,j,size=v.get('byteOffset',0),w.get('byteOffset',0),w['byteLength']
                self.bin[i:i+size]=data[j:j+size]
                for k in ('min','max'):
                    if k in b:a[k]=b[k]
        node.setdefault('extras',{})['seatFit']=2
        return True
    def save(self):
        self.bin.extend(b'\0'*(-len(self.bin)%4));self.d['buffers'][0]['byteLength']=len(self.bin)
        h=align(js(self.d),b' ');self.path.write_bytes(struct.pack('<5I',0x46546c67,2,28+len(h)+len(self.bin),len(h),0x4e4f534a)+h+struct.pack('<2I',len(self.bin),0x004e4942)+self.bin)


def pngdata(im, key):
    o=BytesIO(); im.save(o,format='JPEG',quality=84,optimize=True,subsampling=0);return 'image/jpeg',o.getvalue()

def scanned_wood():
    g,b=unpack(ROOT/'assets/visual/set01.glb')
    v=g['bufferViews'][next(im['bufferView'] for im in g['images'] if im['name']=='oak-albedo')];off=v.get('byteOffset',0)
    im=Image.open(BytesIO(b[off:off+v['byteLength']])).convert('RGB');im.thumbnail((512,512))
    return pngdata(im,'deck_oak')

def paint():
    # Tileable worn enamel, with irregular sub-centimetre chips at edges
    # (geometry carries real folds/ribs; this texture is only surface wear).
    import numpy as np
    sz=384
    r=np.random.RandomState(95071);field=np.zeros((sz,sz),dtype=float)
    for k,amp in [(6,3.8),(15,2.4),(38,1.9),(96,.85)]:
        noise=r.normal(0,1,(k,k));t=np.arange(sz)*k/sz;j=np.floor(t).astype(int);f=t-j;f=f*f*(3-2*f)
        v=noise[j[:,None],j[None,:]]*(1-f[:,None])*(1-f[None,:])+noise[(j[:,None]+1)%k,j[None,:]]*f[:,None]*(1-f[None,:])+noise[j[:,None],(j[None,:]+1)%k]*(1-f[:,None])*f[None,:]+noise[(j[:,None]+1)%k,(j[None,:]+1)%k]*f[:,None]*f[None,:]
        field+=v*amp
    field+=r.normal(0,1,(sz,sz))*2.2
    im=Image.fromarray(np.uint8(np.clip(np.array([177,144,82])[None,None,:]+field[:,:,None],0,255)));draw=ImageDraw.Draw(im);rng=random.Random(92033)
    for _ in range(400):
        x=rng.randrange(sz);y=rng.randrange(sz);l=rng.choices([1,2,3,7,10],[22,13,5,1,1])[0]
        if x+l<sz and y+2<sz:draw.line((x,y,x+l,y+rng.randint(-1,1)),fill=rng.choice([(139,115,74),(148,130,89),(170,151,108),(178,158,103)]))
    return pngdata(im,'bodycoat')

def bodywork():
    w=Model();w.maps.update(e02_bodycoat=paint(),e02_deck_oak=scanned_wood())
    # No extra tone pass: worn enamel, folded zinc and timber are local materials.
    for n,h,r,m,t in [('e02_van_paint','ffffff',.71,.12,'e02_bodycoat'),('e02_forged','4e514d',.54,.48,None),('e02_zinc_fold','9c9d8b',.46,.67,None),('e02_rail_edge','bbb6a1',.41,.63,None),('e02_wood_deck','b5a98d',.83,0,'e02_deck_oak'),('e02_red_reflector','914737',.24,.08,None),('e02_sidelight','bea45f',.22,.11,None)]:
        w.mat(n,h,r,m,t)
    n='e02_public_bodywork'
    # All local vertices use the existing street_cover pivot (2.78,2.05,2.12).
    # Our input x is relative to vehicle axle frame at x=2.85; y from centre;
    # z is absolute off the road. No reimplementation of vehicle movements.
    p=lambda x,y,z:(x+.07,y,z-2.12)
    box=lambda m,x,y,z,dx,dy,dz:w.box(n,m,p(x,y,z),(dx,dy,dz))
    tube=lambda m,a,b,r,num=8:w.tube(n,m,p(*a),p(*b),r,num)
    for s in (-1,1):
        for inner,ys in [(True,.672),(False,.752)]:
            # One stamped outer and inner skin with chamfering near corners.
            y=s*ys; xs=(-1.382,-.616,.183,.980);zlo=.753;zhi=1.374
            for i,(l,r) in enumerate(zip(xs,xs[1:])):
                L,R=l+.009,r-.009; cut=.028; zz=zlo+.008*i
                outline=[(L+cut,zz),(R-cut,zz),(R,zz+cut),(R,zhi-cut),(R-cut,zhi),(L+cut,zhi),(L,zhi-cut),(L,zz+cut)]
                face=[p(x,y,z) for x,z in outline];uv=[(x/1.3+.5*i,z/.82) for x,z in outline]
                if (s==1)==inner:w.mesh[n]['e02_van_paint'].face(face,uv)
                else:w.mesh[n]['e02_van_paint'].face(face[::-1],uv[::-1])
                # Shallow trapezoidal expansion ribs: four folded facets catch real specular.
                for zh in (.927,1.195):
                    rz=.019; d=.011*s*(-1 if inner else 1); a=L+.080;b=R-.080
                    front=[p(a,y,zh-rz),p(b,y,zh-rz),p(b-.027,y+d,zh-.006),p(a+.027,y+d,zh-.006)]
                    middle=[p(a+.027,y+d,zh-.006),p(b-.027,y+d,zh-.006),p(b-.027,y+d,zh+.006),p(a+.027,y+d,zh+.006)]
                    back=[p(a+.027,y+d,zh+.006),p(b-.027,y+d,zh+.006),p(b,y,zh+rz),p(a,y,zh+rz)]
                    for vs in (front,middle,back):
                        v=vs if (s==1)==inner else vs[::-1];w.mesh[n]['e02_van_paint'].face(v)
            for x in (-1.36,-.62,.18,.96):
                for z in (.80,1.317):
                    tube('e02_zinc_fold',(x,y,z),(x,y+s*(-.004 if inner else .004),z),.009,8)
        # 21mm rolled upper lip and profile at the threshold; corners end with closures.
        tube('e02_zinc_fold',(-1.381,s*.712,1.409),(.985,s*.712,1.409),.012,10)
        for x in (-1.18,.66):
            box('e02_forged',x,s*.766,.765,.127,.013,.082)
            tube('e02_zinc_fold',(x-.073,s*.781,.773),(x+.073,s*.781,.773),.012)
            for dx in (-.039,.039):tube('e02_rail_edge',(x+dx,s*.775,.748),(x+dx,s*.784,.748),.007,8)
        for x,h in [(-1.27,'e02_red_reflector'),(.85,'e02_sidelight')]:
            box('e02_forged',x,s*.761,.815,.102,.016,.047)
            box(h,x,s*.773,.815,.083,.012,.030)
    # The cargo bed previously showed a regular unbroken repeated stripe.
    # Split the true wooden surface into separate staggered wear strips, keeping
    # sole/foot height within 1.4mm and all physical vehicle bounds intact.
    lo,hi=-1.411,.996;wpl=.136;gap=.004
    for i in range(10):
        y0=-.70+i*(wpl+gap); y1=y0+wpl; seam=lo+.51+((i*97)%109)/100
        for j,(a,b) in enumerate(((lo,seam-.002),(seam+.002,hi))):
            z=.72925;offset=(i*.417+j*.267)%1
            q=[(a,y0,z),(b,y0,z),(b,y1,z),(a,y1,z)];uv=[(x*.61+offset,y*1.7+i*.193) for x,y,z in q]
            w.mesh[n]['e02_wood_deck'].face([p(*v) for v in q],uv)
        for x in (-1.35,seam-.027,seam+.027,.932):
            tube('e02_forged',(x,y0+wpl*.48,.7292),(x,y0+wpl*.48,.730),.006,6)
    return w


def build(root=ROOT):
    visual=Path(root)/'assets/visual'
    with TemporaryDirectory() as td:
        tmp=Path(td)/'public.glb';bodywork().emit(tmp);body,br=unpack(tmp)
        seat_geometry(with_crowns=False).emit(tmp);seat_model,sb=unpack(tmp)
        for seat in 'dv':
            street=visual/f'e02_s03_street_{seat}.glb';square=visual/f'e02_s03_square_{seat}.glb'
            # The passenger support is PUBLIC, identical for these seats. Copy only its specific subtree.
            street_g,street_b=unpack(street)
            for path in (street,square):
                merged=Graft(path);changed=False
                for name,src,raw in [('city_transit_seats',street_g,street_b),('e02_public_bodywork',body,br)]:
                    if not merged.has(name):merged.graft(src,raw,[name],{name:'street_cover'});changed=True
                changed=merged.refit(seat_model,sb,'city_transit_seats') or changed
                if changed:merged.save()
if __name__=='__main__':build()
