"""Optional QA: real static GLB opaque triangles vs artistic optical axis in metric space.
Does not see skinned actors/moving grant-only props; never a test of final motion, lighting or sound.
Run with NumPy on a workstation. Library only, not a dependency of the shipped host/client."""
from pathlib import Path
import math, json, struct
from functools import lru_cache

@lru_cache(maxsize=3)
def geometry(source):
    import numpy as np
    raw=Path(source).read_bytes();n=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+n]);data=memoryview(raw)[28+n:]
    dt={5121:'<u1',5123:'<u2',5125:'<u4',5126:'<f4',5120:'<i1',5122:'<i2'};channels={'VEC3':3,'VEC4':4,'VEC2':2,'SCALAR':1}
    def access(i):
        a=g['accessors'][i];b=g['bufferViews'][a['bufferView']];c=channels[a['type']];typ=np.dtype(dt[a['componentType']])
        return np.ndarray((a['count'],c),dtype=typ,buffer=data,offset=b.get('byteOffset',0)+a.get('byteOffset',0),strides=(b.get('byteStride',typ.itemsize*c),typ.itemsize))
    def mx(nd):
        if 'matrix'in nd:return np.array(nd['matrix']).reshape(4,4).T
        x,y,z,w=nd.get('rotation',(0,0,0,1));m=np.eye(4);m[:3,:3]=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])@np.diag(nd.get('scale',(1,1,1)));m[:3,3]=nd.get('translation',(0,0,0));return m
    alltri=[];names=[];indices=[]
    def visit(i,p):
        nd=g['nodes'][i];m=p@mx(nd);name=nd.get('name','')
        if nd.get('extras',{}).get('stageGrantOnly'):return
        if 'mesh'in nd:
            mesh=g['meshes'][nd['mesh']]
            for prim in mesh['primitives']:
                if prim.get('mode',4)!=4:continue
                mat=g['materials'][prim.get('material',0)];mname=mat.get('name','')
                if mat.get('alphaMode','OPAQUE')=='BLEND' or ('clear_glass' in mname.lower()):continue
                a=access(prim['attributes']['POSITION']);xyz=a@m[:3,:3].T+m[:3,3];xyz=xyz[:,[0,2,1]];xyz[:,1]*=-1
                ix=access(prim['indices']).reshape(-1,3) if 'indices'in prim else np.arange(len(a)).reshape(-1,3)
                alltri.append(xyz[ix]);index=len(names);names.append((name,mname));indices.append(np.full(len(ix),index,dtype=np.int32))
        for child in nd.get('children',[]):visit(child,m)
    for i in g['scenes'][g.get('scene',0)]['nodes']:visit(i,np.eye(4))
    tri=np.concatenate(alltri);id=np.concatenate(indices);return tri,names,id

def screen_hits(path,cam,rate=.25,required_clearance=.065):
    import numpy as np
    from e04_reels import at
    tri,names,idx=geometry(str(path));lo=tri.min(axis=1);hi=tri.max(axis=1);hits=[]
    for i in range(math.ceil(cam[-1][0]/rate)+1):
        t=min(i*rate,cam[-1][0]);k=at(cam,t);o=np.array(k[:3]);e=np.array(k[3:6]);direction=e-o;dist=np.linalg.norm(direction);d=direction/dist
        domain=(hi>=np.minimum(o,e)-.001).all(axis=1)&(lo<=np.maximum(o,e)+.001).all(axis=1)
        if not domain.any():continue
        qq=tri[domain];qid=idx[domain];a=qq[:,0];ab=qq[:,1]-a;ac=qq[:,2]-a;p=np.cross(d,ac);det=(ab*p).sum(axis=1);valid=np.abs(det)>1e-10
        inv=np.zeros_like(det);np.divide(1.,det,out=inv,where=valid);tv=o-a;u=(tv*p).sum(axis=1)*inv;q=np.cross(tv,ab);v=(q*d).sum(axis=1)*inv;tt=(q*ac).sum(axis=1)*inv
        inside=valid&(u>=0)&(v>=0)&(u+v<=1)&(tt>.007)&(tt<dist-required_clearance)
        if inside.any():
            j=np.flatnonzero(inside)[np.argmin(tt[inside])];hits.append((t,round(float(tt[j]),3),round(float(dist),3),names[qid[j]]))
    return hits

