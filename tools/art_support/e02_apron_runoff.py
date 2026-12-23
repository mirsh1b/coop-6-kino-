"""E02.S03: a shallow common runoff tongue over the actual scanned aggregate.

The coloured optical cue is still a separate, same-time Vera-only object in the
original position. No role identifiers, clues or timing go into the common bed.
All three maps are derived from the exact licensed textures in this local GLB.
"""
from copy import deepcopy
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from PIL import Image
from e02_street_depth import ROOT, Model, unpack, mapbytes
from e02_vehicle_continuity import Graft

X0,X1=-1.52,-.30;Y0,Y1=-1.34,.19
HEIGHT=-.0055 # dry road is at -.007m: 1.5mm optical film; other props unchanged
RUNOFF='city_e02_apron_runoff'; SHADE='e02_runoff_aggregate'

def channel(y):
    p=np.clip((y-Y0)/(Y1-Y0),0,1)
    width=.025+np.maximum(0,np.sin(np.pi*p))**.45*(.255+.049*np.sin(10.3*y+1.4)+.034*np.sin(19*y-2))
    centre=-.86+.069*np.sin(4.0*y-.06)+.027*np.sin(10.6*y+.061)
    jitter=.016*np.sin(48*y+1.27)+.009*np.sin(84*y+.32)+.0023*np.sin(207*y)
    return centre, width+jitter

def geometry():
    w=Model();w.mat(SHADE,'ffffff',.98,0);prev=None
    # Edge is an actual irregular shoreline; center/edge still preserve grain
    # and blend to the surrounding *same* aggregate, not a blue glossy board.
    for i in range(129):
        y=Y0+(Y1-Y0)*i/128;cx,width=channel(y);side=(cx-width,cx+width)
        if prev:
            y0,edges=prev;points=[(edges[0],y0,HEIGHT),(edges[1],y0,HEIGHT),(side[1],y,HEIGHT),(side[0],y,HEIGHT)]
            w.quad(RUNOFF,SHADE,*points,[((x-X0)/(X1-X0),(yy-Y0)/(Y1-Y0)) for x,yy,zz in points])
        prev=y,side
    return w

def local_maps(g,raw):
    old=next(m for m in g['materials'] if m['name']=='yard_aggregate');p=old['pbrMetallicRoughness'];N,M=384,480
    xx,yy=np.meshgrid(X0+(np.arange(N)+.5)*(X1-X0)/N,Y0+(np.arange(M)+.5)*(Y1-Y0)/M)
    # These are precisely the original metric UVs. Sample glTF top-to-bottom
    # with wrap and bilinear interpolation; keep source-map licence/attribution.
    u=(xx*.9689+yy*.2474)/3+.212;v=(yy*.9689-xx*.2474)/3+.351
    def fetch(index):
        tex=g['textures'][index];buf=g['bufferViews'][g['images'][tex['source']]['bufferView']];o=buf.get('byteOffset',0)
        a=np.array(Image.open(BytesIO(bytes(raw[o:o+buf['byteLength']]))).convert('RGB')).astype(np.float32)
        x=u*a.shape[1]-.5;y=v*a.shape[0]-.5;i=np.floor(x).astype('int32');j=np.floor(y).astype('int32');sx=(x-i)[...,None];sy=(y-j)[...,None]
        at=lambda di,dj:a[(j+dj)%a.shape[0],(i+di)%a.shape[1]]
        return (at(0,0)*(1-sx)+at(1,0)*sx)*(1-sy)+(at(0,1)*(1-sx)+at(1,1)*sx)*sy
    A=fetch(p['baseColorTexture']['index']);R=fetch(p['metallicRoughnessTexture']['index']);B=fetch(old['normalTexture']['index']);cx,w=channel(yy)
    depth=w-np.abs(xx-cx);small=.006*np.sin(xx*105+yy*13)+.005*np.cos(yy*173-xx*79)
    wet=np.clip((depth+small-.012)/.090,0,1);wet*=wet*(3-2*wet)
    # The dead ends taper. Wetting is constrained by individual surface peaks.
    end=np.clip(np.minimum(yy-Y0,Y1-yy)/.095,0,1);wet*=end*(.91+.09*np.clip((170-A.mean(axis=2))/100,0,1));wet=wet[...,None]
    # Slightly darker diffuse/body reflection, never a painted sky rectangle;
    # still varies with actual surface microstructure and normal/specular light.
    A*=1-wet*np.array([.34,.29,.25]);R[...,1:2]*=(1-.84*wet)
    nx=(B[...,0]-127.5);ny=(B[...,1]-127.5);B[...,0]=127.5+(.9689*nx-.2474*ny)*(1-.88*wet[...,0]);B[...,1]=127.5+(.2474*nx+.9689*ny)*(1-.88*wet[...,0]);B[...,2]+=(255-B[...,2])*.86*wet[...,0]
    def jpg(a):
        s=BytesIO();Image.fromarray(np.uint8(np.clip(a+.5,0,255)),'RGB').save(s,'JPEG',quality=92,optimize=True,subsampling=0);return s.getvalue()
    return old,[jpg(z) for z in (A,R,B)]

def build(root=ROOT):
    with TemporaryDirectory() as td:
        f=Path(td)/'runoff.glb';geometry().emit(f);model,body=unpack(f)
        for seat in 'dv':
            path=Path(root)/f'assets/visual/e02_s03_street_{seat}.glb';w=Graft(path)
            if w.has(RUNOFF):continue
            original,maps=local_maps(w.d,w.bin);w.graft(model,body,[RUNOFF]);mat=next(m for m in w.d['materials'] if m['name']==SHADE)
            material=deepcopy(original);material['name']=SHADE;pp=material['pbrMetallicRoughness'];refs=[mapbytes(w.d,w.bin,'e02_runoff_'+n,m,'image/jpeg') for n,m in zip(('albedo','roughness','normal'),maps)]
            pp['baseColorTexture']={'index':refs[0]};pp['metallicRoughnessTexture']={'index':refs[1]};material['normalTexture']['index']=refs[2];mat.clear();mat.update(material)
            if seat=='v':
                cue=next(n for n in w.d['nodes'] if n['name']=='street_red_echo');assert abs(cue['translation'][1]-.03)<1e-5
                # The lowest triangle is 0.7mm below the object's origin; place
                # it *on* the local surface, not 37mm above it. Keep XY, edition
                # transition, share boundaries and visibility curve untouched.
                cue['translation'][1]=HEIGHT+.00078
                cue_material=next(m for m in w.d['materials'] if m['name']=='wet_reflection');p=cue_material['pbrMetallicRoughness'];p.update(baseColorFactor=[.34,.047,.015,1],metallicFactor=.15,roughnessFactor=.31);cue_material['emissiveFactor']=[.26,.025,.008]
            else:assert not w.has('street_red_echo')
            w.save()
if __name__=='__main__':build()
