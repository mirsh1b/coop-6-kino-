"""Deterministic E07 room material and texture preparation; no geometry or rendering."""
import io
import json
import math
import random
import struct

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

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
