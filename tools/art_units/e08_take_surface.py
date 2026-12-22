"""E08 take-only hair and cornea finish. Existing identity, hairline, pixels'
coverage and rig are preserved. No catchlight painted in the eye texture."""
import io, math, sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'art'))
from glb_material_io import Glb, packet

def blur(a,r):
    a=np.pad(a,((r,r),(r,r)),mode='edge')
    b=np.pad(a.astype('float64').cumsum(0).cumsum(1),((1,0),(1,0)))
    s=2*r+1
    return ((b[s:,s:]-b[:-s,s:]-b[s:,:-s]+b[:-s,:-s])/(s*s)).astype('float32')

def finish(source,output):
    g=Glb(Path(source).read_bytes());d=g.doc
    hair=next(m for m in d['materials'] if m['name']=='actor07_short03');eye=next(m for m in d['materials'] if m['name']=='actor07_low-poly')
    if hair.get('extras',{}).get('p52E08Fiber')==1:
        if Path(source)!=Path(output):Path(output).write_bytes(Path(source).read_bytes())
        return
    pbr=hair['pbrMetallicRoughness'];idx=pbr['baseColorTexture']['index']
    tex=np.asarray(g.source_for(idx).convert('RGBA'));rgb=tex[:,:,:3].astype('float32');a=tex[:,:,3].astype('float32')/255
    h,w=a.shape;assert min(h,w)>=512
    y,x=np.mgrid[0:h,0:w].astype('float32')
    l=rgb@np.array([.213,.715,.072],dtype='f')
    # Resolve the fibre tangent from the actual artist's labelled hair island,
    # separately from blank alpha. This avoids applying an unrelated pattern to
    # scalp, skin, brow or eyes; register the original locks before adding detail.
    a0=blur(a,2);smooth=blur(l*a,2)/np.maximum(.001,a0)
    gy,gx=np.gradient(smooth);weight=(a0>.985).astype('f')
    Jxx=blur(gx*gx*weight,8);Jyy=blur(gy*gy*weight,8);Jxy=blur(gx*gy*weight,8)
    angle=.5*np.arctan2(2*Jxy,Jxx-Jyy)+math.pi/2
    tx,ty=np.cos(angle),np.sin(angle)
    noise=np.random.default_rng(81527).normal(0,1,(h,w)).astype('f')
    def flow(scale):
        out=np.zeros_like(l);total=0.
        for u in range(-10,11):
            ww=1.-abs(u)/12.;i=np.clip(np.rint(y+u*scale*ty).astype('i'),0,h-1);j=np.clip(np.rint(x+u*scale*tx).astype('i'),0,w-1)
            out+=ww*noise[i,j];total+=ww
        return out/total
    fibers=flow(1.11);secondary=flow(.38)
    # Almost black locks still catch the rig light through the clear sky/porch.
    # Preserve dark separation and avoid white, glittering synthetic fibres.
    imprint=np.clip(fibers*2.7+secondary*.72,-1.45,1.45)
    broad=np.clip((l-blur(l,6))*.165,-3.3,4.0)
    detail=imprint*4.25 + broad
    pix=rgb*(1.105+.030*np.clip((l-24)/54,0,1))[:,:,None]+(2.40+detail)[:,:,None]*np.array([1.13,.97,.82])
    pix=np.where((a>.01)[:,:,None],pix,rgb)/255
    blob,mime=packet(pix,a);pbr['baseColorTexture']['index']=g.replace_albedo(idx,blob,mime,'actor07 local original fibre colour')
    # The tangent-space groove goes across, not along, its computed lock. Small
    # zero-mean slope gives a broad travelling highlight, not painted streaks.
    ih=blur(imprint,1)+.042*(l-smooth);dy,dx=np.gradient(ih)
    vx=np.clip(-dx*.65,-.34,.34);vy=np.clip(dy*.65,-.34,.34);vz=np.sqrt(np.clip(1-vx*vx-vy*vy,.1,1))
    nn=np.stack([vx*.5+.5,vy*.5+.5,vz*.5+.5],axis=2)
    occ=np.clip(.745-.039*imprint-.045*np.clip((l-37)/35,-1,1),.59,.88)
    rr=np.stack([np.ones_like(a),occ,np.zeros_like(a)],axis=2)
    for data,tag in [(nn,'tangent relief'),(rr,'lock roughness')]:
        im=Image.fromarray(np.uint8(np.rint(np.clip(data,0,1)*255)),'RGB');im.thumbnail((512,512),Image.Resampling.LANCZOS)
        f=io.BytesIO();im.save(f,'JPEG',quality=90,subsampling=0,optimize=True)
        ti=g.texture(f.getvalue(),'image/jpeg','actor07 local '+tag,idx)
        if tag=='tangent relief':hair['normalTexture']={'index':ti,'scale':.50}
        else:pbr['metallicRoughnessTexture']={'index':ti}
    pbr['roughnessFactor']=1.
    hair.setdefault('extensions',{})['KHR_materials_anisotropy']={'anisotropyStrength':.31,'anisotropyRotation':1.32}
    hair['extensions'].setdefault('KHR_materials_specular',{})['specularFactor']=.30
    hair.setdefault('extras',{})['p52E08Fiber']=1
    # The existing brown iris/sclera image remains exactly the same bytes.
    ee=eye.setdefault('extensions',{})
    ee['KHR_materials_ior']={'ior':1.376}
    ee['KHR_materials_clearcoat']={'clearcoatFactor':.72,'clearcoatRoughnessFactor':.095}
    for ext in ['KHR_materials_anisotropy','KHR_materials_clearcoat','KHR_materials_ior']:
        if ext not in d.setdefault('extensionsUsed',[]):d['extensionsUsed'].append(ext)
    Path(output).write_bytes(g.finish())
if __name__=='__main__':finish(*sys.argv[1:3])
