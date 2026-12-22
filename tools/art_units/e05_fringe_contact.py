"""Remove residual scalp crossings under the already identified E05.S06 fringe.

Usage: python tools/art_units/e05_fringe_contact.py --source BEFORE.glb --output AFTER.glb
The output is exactly the original GLB except for coordinates of existing hair
card vertices. Authoring/verification only; no extra shipping asset or runtime work.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import numpy as np
from e05_hair_refine import array, glb, norm, primitive, rays

# Twelve subdivided triangles each, in the checked actor22 asset. These are
# the original twenty camera-identified cards from e05_hair_local_fit.PATCH.
CARD_STARTS = (16,28,343,355,376,624,636,956,982,1269,1281,1293,1402,
               1761,1806,2057,2229,2333,2413,2441)
PROBES = np.array(((1/3,1/3,1/3),(.5,.25,.25),(.25,.25,.5),(.25,.5,.25),
                   (.8,.1,.1),(.1,.8,.1),(.1,.1,.8)))
SOURCE_SHA = '74141e3fedbd8fa89245dd14c2afe4ecef517392186bd95ef9d8cfdffa402633'

def geometry(path):
    g,b = glb(path); _,h = primitive(g,'actor22_hair'); _,face = primitive(g,'actor22_face')
    idx=h['attributes']['POSITION']; p=array(g,b,idx); f=array(g,b,h['indices']).reshape(-1,3)
    skin=array(g,b,face['attributes']['POSITION']); triangles=skin[array(g,b,face['indices']).reshape(-1,3)]
    top=skin[:,1].max(); skull=triangles[triangles[:,:,1].min(axis=1)>top-.234]
    origin=np.array([0,top-.092,.059]); cards=f[[i+j for i in CARD_STARTS for j in range(12)]]
    a=g['accessors'][idx]; v=g['bufferViews'][a['bufferView']]; assert a['componentType']==5126 and not v.get('byteStride')
    offset=28+struct.unpack_from('<I',path.read_bytes(),12)[0]+v.get('byteOffset',0)+a.get('byteOffset',0)
    return p,f,cards,skull,origin,offset

def gaps(p,cards,probe,origin,skull):
    samples=np.einsum('mi,fij->fmj',probe,p[cards]).reshape(-1,3)
    return rays(samples,origin,skull).reshape(len(cards),-1)

def fit(source,output):
    data=bytearray(source.read_bytes()); assert hashlib.sha256(data).hexdigest()==SOURCE_SHA,'unexpected source geometry'
    p,f,cards,skull,origin,offset=geometry(source); radial=norm(p.astype(float)-origin)
    before=gaps(p,cards,PROBES,origin,skull); shifts=np.zeros(len(p))
    # Just enough physical clearance at sampled interior points to prevent
    # the curved skin from clipping across a triangle with clear corners.
    margin=np.repeat([.00170 if k in (343,2413) else .00060 for k in CARD_STARTS],12)
    # Two cards lie over the brow morph: a bind-pose-only fit still crossed
    # deformed skin at 0.9 s during the real nod. Reserve 1.7 mm there only.
    np.maximum.at(shifts,cards.ravel(),np.repeat(np.maximum(0,margin-before.min(axis=1)),3))
    assert shifts.max()<.003 and (before<0).sum()==34
    # Spread displacement over connected geometry instead of leaving a sharp
    # crease. Twin seam vertices keep the same displacement, not just close UVs.
    edges=np.vstack((f[:,:2],f[:,1:],f[:,[2,0]])); i,j=edges.T; dist=np.linalg.norm(p[i]-p[j],axis=1)
    groups={}
    for k,pos in enumerate(p):groups.setdefault(tuple(np.round(pos,6)),[]).append(k)
    twins=[v for v in groups.values() if len(v)>1]
    for _ in range(256):
        prev=shifts.copy(); np.maximum.at(shifts,i,prev[j]-.08*dist); np.maximum.at(shifts,j,prev[i]-.08*dist)
        for group in twins:shifts[group]=shifts[group].max()
        if np.max(shifts-prev)<1e-8:break
    else:raise ValueError('surface smoothing did not converge')
    q=np.asarray(p+radial*shifts[:,None],dtype='<f4'); assert np.array_equal(q.min(0),p.min(0)) and np.array_equal(q.max(0),p.max(0))
    active=(q!=p).any(1); assert active.sum()<180
    area=lambda x:np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]); affected=active[f].any(1); n0=area(p[f[affected]]); n1=area(q[f[affected]])
    assert np.min(np.einsum('ij,ij->i',norm(n0),norm(n1)))>.80,'hair triangle inverted or folded'
    end=offset+q.nbytes; assert data[offset:end]==p.tobytes();data[offset:end]=q.tobytes();output.write_bytes(data)
    return {'changedVertices':int(active.sum()),'peakOffsetMm':round(float(shifts.max())*1000,3),'assetBytes':len(data)}

def check(path):
    p,_,cards,skull,origin,_=geometry(path); train=gaps(p,cards,PROBES,origin,skull)
    # Different interior barycentric points: not the seven points used by fit.
    extra=np.random.default_rng(26).dirichlet(np.array([1.5]*3),size=24)
    unseen=gaps(p,cards,extra,origin,skull)
    return {'fixedProbes':int(train.size),'fixedInside':int((train<0).sum()),'unseenProbes':int(unseen.size),
            'unseenInside':int((unseen<0).sum()),'minUnseenMm':round(float(unseen.min())*1000,3)}

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__);cli.add_argument('--source',type=Path,required=True);cli.add_argument('--output',type=Path)
    opts=cli.parse_args();results=fit(opts.source,opts.output) if opts.output else {};results.update(check(opts.output or opts.source));print(json.dumps(results))
