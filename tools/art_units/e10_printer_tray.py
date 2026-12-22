"""E10-local service-tray pass on the existing office, with original props/camera.

The earlier GLB batches motionless geometry by material. Transform only the
legacy printer enclosure inside its authored local box; leave the writing
surface, furniture, lamps, floor and the physical movable leaf untouched.
"""
import json
from hashlib import sha256
from pathlib import Path
from struct import pack, pack_into, unpack_from
from math import sqrt, cos, sin, radians
from e10_printer_return import ROOT, V

ROOM=V+'e10_return_office.glb'
STOCK=V+'set01.glb'
ORIGINAL='f47cbe83790d0e133950a27b45ee57d4106489e92a9eb0c1e2dca08bceb58ece'
ENCLOSURE={'set_'+n for n in ('ink','trim','cream','rubber','black','darkmetal','steel','foil','screen','mint')}
X,Y=-1.85,.34
A=radians(138)
C,S=cos(A),sin(A)
TOP=.81
COMPRESS=.270


def shape(root=ROOT):
    root=Path(root);raw=(root/STOCK).read_bytes()
    if sha256(raw).hexdigest()!=ORIGINAL:
        raise ValueError('the matched source office changed; re-audit the service tray')
    length,=unpack_from('<I',raw,12);doc=json.loads(raw[20:20+length]);buf=bytearray(raw[28+length:])
    accessor=doc['accessors'];views=doc['bufferViews'];total=0
    def layout(i):
        a=accessor[i];v=views[a['bufferView']]
        assert a['componentType']==5126 and a['type']=='VEC3' and v.get('buffer',0)==0
        return a,v.get('byteOffset',0)+a.get('byteOffset',0),v.get('byteStride',12)
    for node in doc['nodes']:
        if node['name'] not in ENCLOSURE:
            continue
        rx,ry,rz,rw=node.get('rotation',(0,0,0,1));assert rx==rz==0
        cy,sy=1-2*ry*ry,2*ry*rw
        for primitive in doc['meshes'][node['mesh']]['primitives']:
            a,p,s=layout(primitive['attributes']['POSITION'])
            n,q,j=layout(primitive['attributes']['NORMAL'])
            assert a['count']==n['count']
            result=[];parts=[]
            for i in range(a['count']):
                x,z,y=unpack_from('<fff',buf,p+i*s);dx=cy*x+sy*y-X;dy=sy*x-cy*y-Y
                u,v=C*dx+S*dy,-S*dx+C*dy
                selected=abs(u)<=.334 and -.465<=v<=.250 and .800<=z<=1.174
                parts.append(selected)
                if selected:
                    z=TOP+(z-TOP)*COMPRESS
                    pack_into('<fff',buf,p+i*s,x,z,y)
                    nx,nz,ny=unpack_from('<fff',buf,q+i*j);nz/=COMPRESS
                    m=sqrt(nx*nx+nz*nz+ny*ny)
                    if m:pack_into('<fff',buf,q+i*j,nx/m,nz/m,ny/m)
                    total+=1
                result.append((x,z,y))
            ia=accessor[primitive['indices']];iv=views[ia['bufferView']]
            base=iv.get('byteOffset',0)+ia.get('byteOffset',0)
            fmt={5123:'H',5125:'I'}[ia['componentType']]
            indices=unpack_from('<'+str(ia['count'])+fmt,buf,base)
            assert all(len({parts[n]for n in indices[i:i+3]})==1 for i in range(0,len(indices),3))
            a['min']=list(map(min,zip(*result)));a['max']=list(map(max,zip(*result)))
    assert total==5424,total
    meta=json.dumps(doc,ensure_ascii=False,separators=(',',':')).encode()
    meta+=b' '*(-len(meta)%4)
    head=pack('<III',0x46546c67,2,len(meta)+len(buf)+28)
    (root/ROOM).write_bytes(head+pack('<II',len(meta),0x4e4f534a)+meta+pack('<II',len(buf),0x004e4942)+buf)
    # Keep the authored E01/E10 architecture identical without changing the
    # pinned stock source or swapping any ending-specific props.
    from office_enclosure import extend_return
    extend_return(root/ROOM,root)
    return total


def tray(w):
    # A true service tray supported by two brackets; the folded lip holds the page at its physical height.
    w.mat('return_tray_steel','546568',.44,.38)
    w.mat('return_tray_rubber','383e3c',.76,.04)
    w.mat('return_tray_felt','8a948a',.74,.06)
    n='return_output_tray'
    def v(u,y,z):return (X+C*u-S*y,Y+S*u+C*y,z)
    def plate(m,u0,y0,u1,y1,z):
        w.quad(n,m,v(u0,y0,z),v(u1,y0,z),v(u1,y1,z),v(u0,y1,z))
    plate('return_tray_steel',-.146,-.431,.146,-.099,.929)
    for x in (-.141,.141):
        w.tube(n,'return_tray_steel',v(x,-.433,.930),v(x,-.101,.930),.006,9)
        w.tube(n,'return_tray_steel',v(x,-.413,.836),v(x,-.299,.926),.007,9)
    for y in (-.357,-.309,-.257,-.194,-.144):
        w.tube(n,'return_tray_rubber',v(-.105,y,.929),v(.105,y,.929),.004,10)
    for x in (-.092,.092):
        w.tube(n,'return_tray_felt',v(x,-.409,.934),v(x,-.110,.934),.0025,8)


if __name__=='__main__':
    print('printer enclosure vertices:',shape())
