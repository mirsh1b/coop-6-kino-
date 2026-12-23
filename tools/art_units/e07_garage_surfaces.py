"""E07.S01, existing site only. Refinish the actual floor/wall visible to
both garage cameras; preserve the car, private dressing and performance.
Run after e07_garage_assembly.py: python tools/art_units/e07_garage_surfaces.py
Input a fresh assembly to rebuild the original PBR maps. No online resources.
The painted surfacer uses the already-attributed CC0 onsite plaster scan;
sealed concrete, slurry wear and response maps are authored here in metres.
"""
from pathlib import Path
import copy,io,json,struct
import numpy as np
from PIL import Image,ImageDraw
from e07_training_room import source_map,encoded,rgb8
ROOT=Path(__file__).resolve().parents[2]

def read(path):
    b=path.read_bytes();n=struct.unpack_from('<I',b,12)[0]
    return json.loads(b[20:20+n]),bytearray(b[28+n:])

def finish(g,buf):
    g['buffers'][0]['byteLength']=len(buf)
    s=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode('utf-8');s+=b' '*(-len(s)%4)
    buf+=b'\0'*(-len(buf)%4)
    return struct.pack('<4sII',b'glTF',2,28+len(s)+len(buf))+struct.pack('<I4s',len(s),b'JSON')+s+struct.pack('<I4s',len(buf),b'BIN\0')+buf

def texture_pack(root):
    # Period = 1.44 metres. Every broad aggregate / grain has one position
    # across albedo, its own physically small normal displacement and roughness.
    size=512;rng=np.random.default_rng(70519);yy,xx=np.mgrid[:size,:size]
    def low(n):
        seed=Image.fromarray(np.uint8(rng.integers(30,226,(n,n))))
        # Tile before resampling, then crop the centre period for wrapped edges.
        slab=Image.fromarray(np.tile(np.asarray(seed),(3,3))).resize((size*3,size*3),Image.Resampling.BICUBIC)
        return (np.asarray(slab.crop((size,size,2*size,2*size)),dtype=float)-128)/45.
    coarse=low(9);middle=low(43);grain=rng.normal(0,1.9,(size,size))
    components=np.uint8(np.clip(128+grain+middle*2.7,0,255));surf=Image.fromarray(components);dr=ImageDraw.Draw(surf)
    for n in range(5100):
        x,y=rng.integers(0,size,2);rx=rng.uniform(.28,2.1);ry=rx*rng.uniform(.5,1.18);v=int(rng.choice([108,117,127,136,149,160]))
        for ix in ((0,size) if x<4 else ((0,-size) if x>size-5 else (0,))):
            for iy in ((0,size) if y<4 else ((0,-size) if y>size-5 else (0,))):
                dr.ellipse((x+ix-rx,y+iy-ry,x+ix+rx,y+iy+ry),fill=v)
    grit=np.asarray(surf,dtype=float)-128
    damp=np.clip((.7*coarse+.32*middle-.54)/1.26,0,1)
    swirls=np.sin(xx*np.pi*2/size*5+2.6*np.cos(yy*np.pi*2/size)+.65*middle)
    col=np.array([155,153,141])+(6*coarse+2.6*middle+grit*.54+1.5*swirls)[:,:,None]-damp[:,:,None]*np.array([17,15,12])
    albedo=rgb8(col)
    dx=np.roll(grit,-1,1)-np.roll(grit,1,1);dy=np.roll(grit,-1,0)-np.roll(grit,1,0)
    norm=np.stack((-dx*.006,dy*.006,np.ones_like(dx)),axis=-1);norm/=np.linalg.norm(norm,axis=-1)[:,:,None]
    rough_floor=np.clip(192-47*damp+2.8*middle+grit*.37,122,221)
    pa=np.asarray(source_map(root,'plaster-albedo'),dtype=float)
    pa-=np.median(pa,axis=(0,1))
    wall=rgb8(np.array([157,155,145])+pa*.94+(2.5*coarse+grain*.50)[:,:,None])
    colour=rgb8(np.array([110,124,109])+pa*.53+(2.7*coarse+grain*.62)[:,:,None])
    return {'concrete_albedo':albedo,'concrete_normal':rgb8(127.5+127.5*norm),
      'concrete_orm':rgb8(np.stack((xx*0+255,rough_floor,xx*0),axis=-1)),
      'bay_plaster':wall,'bay_enamel':colour,'wall_normal':source_map(root,'painted_plaster_wall-normal'),
      'wall_orm':source_map(root,'painted_plaster_wall-rough')}

def refit(src,out,root=ROOT):
    g,b=read(src)
    if g.get('asset',{}).get('extras',{}).get('p52GarageSurfaces')==1:
        if src!=out:out.write_bytes(src.read_bytes())
        return
    def add(data,target=None):
        b.extend(b'\0'*(-len(b)%4));o=len(b);b.extend(data);v={'buffer':0,'byteOffset':o,'byteLength':len(data)}
        if target:v['target']=target
        g['bufferViews'].append(v);return len(g['bufferViews'])-1
    def newacc(data,component,count,typ,target):
        g['accessors'].append({'bufferView':add(data,target),'componentType':component,'count':count,'type':typ});return len(g['accessors'])-1
    def arr(acc):
        a=g['accessors'][acc];v=g['bufferViews'][a['bufferView']];dt={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        n={'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']]
        assert 'byteStride' not in v
        return np.frombuffer(b,dtype=dt,count=a['count']*n,offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,n).copy()
    tex={}
    for name,pic in texture_pack(root).items():
        typ,data=encoded(pic);idx=len(g['images']);g['images'].append({'name':name,'mimeType':typ,'bufferView':add(data)})
        tex[name]=len(g['textures']);g['textures'].append({'sampler':0,'source':idx})
    names={q['name']:i for i,q in enumerate(g['materials'])}
    def pbr(name,alb,nrm,orm,r=.92,c=(.80,.81,.80),sc=.6,m=0.):
        if name not in names:names[name]=len(g['materials']);g['materials'].append({'name':name})
        q=g['materials'][names[name]];q['pbrMetallicRoughness']={'baseColorFactor':[*c,1.0],'baseColorTexture':{'index':tex[alb]},
           'metallicFactor':m,'roughnessFactor':r,'metallicRoughnessTexture':{'index':tex[orm]}}
        q['normalTexture']={'index':tex[nrm],'scale':sc}
    pbr('garage_cement','bay_plaster','wall_normal','wall_orm',.99,(.82,.81,.78),.63)
    pbr('garage_green','bay_enamel','wall_normal','wall_orm',.78,(.78,.85,.77),.43)
    pbr('bay_floor_aggregate','concrete_albedo','concrete_normal','concrete_orm',.94,(.91,.92,.89),.66)
    pbr('bay_floor_repair','concrete_albedo','concrete_normal','concrete_orm',.9,(.67,.73,.68),.66)
    mesh=g['meshes'][next(n['mesh'] for n in g['nodes'] if n['name']=='garage_bay')]
    outpr=[];recess=0
    for p in mesh['primitives']:
        label=g['materials'][p['material']]['name']
        if label not in ('garage_cement','garage_green'):outpr.append(p);continue
        pos=arr(p['attributes']['POSITION']);normal=arr(p['attributes']['NORMAL']);indices=arr(p['indices']).reshape(-1,3)
        if label=='garage_cement':
            # Tile tops and the supporting 11.8x18.3m slab were exactly
            # coplanar (-0.5mm). Lower ONLY the slab top by 8mm under them.
            base=(abs(abs(pos[:,0])-5.9)<1e-4)&((abs(pos[:,2]+8.86)<1e-4)|(abs(pos[:,2]-9.44)<1e-4))&(abs(pos[:,1]+.0005)<1e-5)
            recess=int(np.count_nonzero(base));assert recess==12,recess
            pos[base,1]=-.0085
            old=g['accessors'][p['attributes']['POSITION']];idx=newacc(pos.astype('<f4').tobytes(),5126,len(pos),'VEC3',34962)
            g['accessors'][idx].update({k:old[k] for k in ('min','max') if k in old});p['attributes']['POSITION']=idx
        axis=np.abs(normal).argmax(axis=1);sg=np.sign(normal[np.arange(len(normal)),axis]);xx,yy,zz=pos.T
        uu=np.where(axis==1,xx,np.where(axis==0,-sg*zz,sg*xx));vv=np.where(axis==1,-sg*zz,yy)
        uv=np.stack((uu/1.44,vv/1.44),axis=-1).astype('<f4')
        p['attributes']['TEXCOORD_0']=newacc(uv.tobytes(),5126,len(pos),'VEC2',34962)
        floor=(normal[indices,1].mean(axis=1)>.97)&(pos[indices,1].max(axis=1)<.05)
        for mask,mat in ((~floor,label),(floor,'bay_floor_aggregate' if label=='garage_cement' else 'bay_floor_repair')):
            rows=indices[mask];assert len(rows)
            q=copy.deepcopy(p);q['material']=names[mat]
            q['indices']=newacc(rows.astype('<u2').tobytes(),5123,rows.size,'SCALAR',34963);outpr.append(q)
    mesh['primitives']=outpr;g['asset'].setdefault('extras',{})['p52GarageSurfaces']=1
    out.write_bytes(finish(g,b))
if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('source',type=Path,nargs='?',default=ROOT/'assets/visual/e07_garage.glb');parser.add_argument('output',type=Path,nargs='?')
    args=parser.parse_args();refit(args.source,args.output or args.source)
