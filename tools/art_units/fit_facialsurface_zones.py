"""Bake compact facial skin response into existing UVs of 3 licensed cast models.

Original skin colour, eyes, brows, actor mesh, rig, clothes and embedded image
bytes are unchanged. Only two new compact maps on the existing skin material.
Female/male or complexion are not used to select roughness; the facial zones
come from the actual eye centres, head scale, normals and original UV triangles.
The rest of the skin retains the High stage's original 0.64 roughness.
"""
from pathlib import Path
import argparse, hashlib, io, json, os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, distance_transform_edt
from real_groom_fit import Glb, named, arr

EXPECTED={'actor03':'8e5fa179e66d839e73552473e3df6a98df9f751aa3f6de0f7c53276e583cc864',
          'actor04':'58360add4e9c1ec5327aaeed4a2afa08f44c0e35dc738d83fcc536bf115c13fb',
          'actor05':'b6f17856b4c4040780ebeb68e3d050a0192d040d0e8c7554a2b484ef47cfe3c4'}
D=384; SM=192; REST=.64
def sat(a):return np.clip(a,0,1)
def smooth(a,l,h):
    t=sat((a-l)/(h-l));return t*t*(3-2*t)
def gauss(x,y,cx,cy,dx,dy):
    return np.exp(-.5*((x-cx)/dx)**2-.5*((y-cy)/dy)**2)
def masks(g,key):
    _,_,p=named(g,key+'_face');_,_,ep=named(g,key+'_eyes')
    A=p['attributes']
    P,N,UV=[arr(g,A[k]).astype('f') for k in ('POSITION','NORMAL','TEXCOORD_0')]
    E=arr(g,ep['attributes']['POSITION'])
    # Actual optical centers, not the top of an actor's hair/prop or world origin.
    mid=(E.max(0)+E.min(0))/2; half=(E[:,0].max()-E[:,0].min())*.5
    scale=half/.045
    x=np.abs((P[:,0]-mid[0])/scale);y=(P[:,1]-mid[1])/scale;z=(P[:,2]-mid[2])/scale
    face=smooth(y,-.145,-.113)*(1-smooth(y,.117,.148))*(1-smooth(x,.077,.102))
    face*=smooth(N[:,2],-.025,.39)*smooth(z,-.080,-.043)
    forehead=gauss(x,y,0,.056,.046,.026)
    nose=gauss(x,y,0,-.026,.018,.034)
    cheek=gauss(x,y,.055,-.036,.022,.028)
    lid=gauss(x,y,.034,.002,.013,.011)
    lip=gauss(x,y,0,-.075,.026,.008)
    # Derive low-, medium- and high-frequency carriers independently. Suppress
    # cheek grain on the eyelids and lips rather than adding random sand there.
    weights=np.stack([face,face*forehead,face*nose,face*cheek,face*lid,face*lip],axis=-1)
    tri=arr(g,p['indices']).reshape(-1,3)
    tri=tri[(weights[tri,0].max(1)>.0005)&(P[tri,1].min(1)>mid[1]-.175*scale)]
    uv=np.stack([UV[:,0]*D-.5,UV[:,1]*D-.5],1)
    output=np.zeros((D,D,weights.shape[1]),np.float32)
    n=0
    for f in tri:
        a,b,c=uv[f];dx=b-a;dy=c-a;det=dx[0]*dy[1]-dx[1]*dy[0]
        if abs(det)<.001:continue
        lo=np.maximum(0,np.ceil(np.min(uv[f],axis=0)).astype(int))
        hi=np.minimum(D-1,np.floor(np.max(uv[f],axis=0)).astype(int))
        if (hi<lo).any():continue
        xx=np.arange(lo[0],hi[0]+1)[None,:]-a[0];yy=np.arange(lo[1],hi[1]+1)[:,None]-a[1]
        u=(xx*dy[1]-yy*dy[0])/det;v=(dx[0]*yy-dx[1]*xx)/det;w=1-u-v
        use=(u>=-.00001)&(v>=-.00001)&(w>=-.00001)
        new=w[:,:,None]*weights[f[0]]+u[:,:,None]*weights[f[1]]+v[:,:,None]*weights[f[2]]
        tile=output[lo[1]:hi[1]+1,lo[0]:hi[0]+1]
        ok=use&(new[:,:,0]>tile[:,:,0]);tile[ok]=new[ok]
        n+=int(use.any())
    occupied=output[:,:,0]>.0001
    assert occupied.sum()>1500,(key,int(occupied.sum()),len(tri))
    # A small inactive gutter around existing UV seams prevents dark straight
    # lines in mipmaps. The extension cannot paint another disconnected body
    # island: apparel is another material and all roles outside our head retain
    # nearly flat normals/roughness as checked from the actual original mesh.
    dist,indices=distance_transform_edt(~occupied,return_indices=True)
    near=(dist<=2.25)&~occupied
    padded=output[indices[0],indices[1]]
    output[near]=padded[near]*(1-smooth(dist[near],.77,2.25))[:,None]
    return np.moveaxis(output,2,0),p,{'headTrianglesRasterized':n,'occupiedFaceTexels':int(occupied.sum())}
def png(a):
    im=Image.fromarray(np.uint8(np.rint(sat(a)*255)));b=io.BytesIO()
    im.save(b,'PNG',optimize=True);return b.getvalue()
def bake(key,src):
    assert hashlib.sha256(src).hexdigest()==EXPECTED[key],key
    g=Glb(src);(face,fore,nose,cheek,lid,lip),prim,rep=masks(g,key)
    m=g.doc['materials'][prim['material']];P=m['pbrMetallicRoughness']
    assert m['name']==key+'_skin' and 'normalTexture' not in m and 'metallicRoughnessTexture' not in P
    base=P['baseColorTexture']['index']
    source=g.source_for(base).convert('RGB');assert min(source.size)>=1024
    rgb=np.asarray(source.resize((D,D),Image.Resampling.LANCZOS),dtype='f')/255
    l=rgb@np.array([.2126,.7152,.0722],dtype='f')
    # The photo is pigment, not height. Its finest low-contrast structures can
    # direct a restrained relief signal; large shadows, pigmentation and the
    # actual eyebrow outlines are never extruded into ridges.
    high=l-gaussian_filter(l,1.02)
    trust=1-smooth(np.abs(high),.028,.085)
    rng=np.random.default_rng(62520+int(key[-2:]))
    noise=rng.normal(size=(D,D)).astype('f')
    micro=gaussian_filter(noise,.43)-gaussian_filter(noise,1.65)
    fine=np.clip(high,-.030,.030)*trust
    local=(.28*face+.54*cheek+.23*nose)*(1-.96*lid)*(1-.93*lip)
    height=(.030*micro+fine*.48)*local
    sy,sx=np.gradient(height);nx=-sx;ny=sy
    nz=np.sqrt(np.maximum(0,1-nx*nx-ny*ny))
    normal=np.stack([nx,ny,nz],2)*.5+.5
    variation=gaussian_filter(noise,2.9)*.020*face
    rough=np.clip(REST-.085*fore-.127*nose+.054*cheek-.034*lid-.062*lip+variation,.455,.707)
    # PNG keeps B exactly zero for the dielectric material, not stray JPEG metals.
    image=np.asarray(Image.fromarray(rough.astype('f')).resize((SM,SM),Image.Resampling.LANCZOS))
    packed=np.zeros((SM,SM,3),dtype='f');packed[:,:,0]=1;packed[:,:,1]=np.clip(image,.45,.71)
    n0=g.texture(png(normal),'image/png',key+' | facial microrelief',base)
    r0=g.texture(png(packed),'image/png',key+' | mapped skin response',base)
    m['normalTexture']={'index':n0,'scale':.72}
    P['metallicRoughnessTexture']={'index':r0};P['roughnessFactor']=1;P['metallicFactor']=0.
    # Measure output in encoded bytes actually sampled from the material, with
    # regional tests inside restored original facial UVs and neutral body field.
    live=g.source_for(r0);actual=np.asarray(live.resize((D,D),Image.Resampling.BILINEAR))[:,:,1]/255.
    def region(x):
        field=x>.62;assert field.sum()>18,(key,int(field.sum()))
        return round(float(np.median(actual[field])),4)
    coat=face<.00001
    rep.update(mappedMaterial=m['name'],cheekMedianRoughness=region(cheek),noseMedianRoughness=region(nose),foreheadMedianRoughness=region(fore),
        outerAtlasMedianRoughness=round(float(np.median(actual[coat])),4),normalSide=D,roughnessSide=SM,
        appliedNormalScale=.72,unchangedBaseImageSize=list(source.size),changedNonFaceMaterials=0)
    # Verify the generated maps from the actual body UVs instead of relying
    # only on a blank-area median. No intentional poke-through onto shoulders,
    # hands, torso or other exposed polygons outside the head patch.
    _,_,eye=named(g,key+'_eyes')
    e=arr(g,eye['attributes']['POSITION']);po=arr(g,prim['attributes']['POSITION'])
    tex=arr(g,prim['attributes']['TEXCOORD_0'])
    outside=po[:,1]<e[:,1].mean()-.195
    xy=np.clip((tex[outside]*D).astype('i'),0,D-1)
    body=actual[xy[:,1],xy[:,0]]
    rep.update(bodyVertexProbes=int(len(body)),bodyP99Difference=round(float(np.quantile(np.abs(body-REST),.99)),5),
               bodyMaxDifference=round(float(np.max(np.abs(body-REST))),5))
    assert len(body)>750 and rep['bodyP99Difference']<.008 and rep['bodyMaxDifference']<.035,rep
    assert rep['cheekMedianRoughness']-rep['noseMedianRoughness']>.094,rep
    assert abs(rep['outerAtlasMedianRoughness']-REST)<.005
    b=g.finish();verify(src,b,prim['material']);rep.update(asset=key,addedBytes=len(b)-len(src),extraRGBA8MipEstimate=(D*D+SM*SM)*4*4//3)
    assert 500<len(b)-len(src)<110000,rep
    return b,rep
def verify(src,new,mi):
    a=Glb(src);b=Glb(new);j=a.doc;q=b.doc
    assert b.raw[:len(a.raw)]==a.raw # includes every original map, geometry and morph byte
    for k in ('nodes','scenes','scene','skins','meshes','animations','accessors','samplers','extensionsUsed'):
        assert j.get(k)==q.get(k),k
    for k in ('bufferViews','textures','images'):
        assert q[k][:len(j[k])]==j[k] and len(q[k])==len(j[k])+2,k
    assert len(j['materials'])==len(q['materials'])
    for i,(old,now) in enumerate(zip(j['materials'],q['materials'])):
        if i!=mi:assert old==now
        else:
            assert old['pbrMetallicRoughness']['baseColorTexture']==now['pbrMetallicRoughness']['baseColorTexture']
            assert old['extensions']==now['extensions']
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('output',type=Path);p.add_argument('--check',action='store_true');u=p.parse_args()
    if u.output.resolve()==u.source.resolve():raise ValueError('do not overwrite the baseline')
    if not u.check:u.output.mkdir(exist_ok=True,parents=True)
    rows=[]
    for k in EXPECTED:
        dest=u.output/(k+'.glb');raw,rep=bake(k,(u.source/(k+'.glb')).read_bytes());rows.append(rep)
        if u.check: assert dest.read_bytes()==raw,k
        else:
            tmp=dest.with_name(dest.name+'.rebuild');tmp.write_bytes(raw);os.replace(tmp,dest)
    print(json.dumps(rows,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
