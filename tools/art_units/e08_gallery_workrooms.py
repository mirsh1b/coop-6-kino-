"""The far layer behind the E08 courtyard side windows. A laundry and a small
caretaker's store, not facade cards. Near cloth/linens and clear aisle remain.
All visuals are original, local and meter-scaled; no audio/route/actor changes.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from math import sin,cos,pi
import io,struct,json
from PIL import Image
import numpy as np
from e03_court_model import Model,Surface,align,js
from e07_key_return import combine_static

WEST='court_west_back_laundry';EAST='court_east_back_store'
AT='court_workroom_tactile_atlas'
NAMES=['cream','milk','seal','glass','pine','kraft','ochre','chalk','oldgreen','rust','tin','paper','rag','ink','clay','moss']
COL=['bfbfb0','ddd7bd','3f4843','53666c','ad9677','998466','b3a373','d3c5a6','748b80','9b7966','9ca49a','cfbea0','858fa0','424c4d','a57f69','97a486']
METAL={0,1,3,8,9,10,13}

def atlas():
    w=160;y,x=np.mgrid[0:w,0:w].astype('f');rng=np.random.default_rng(10872)
    full=np.empty((4*w,4*w,3),dtype='uint8');nm=full.copy();mr=full.copy()
    for i,c in enumerate(COL):
        color=np.array([int(c[j:j+2],16) for j in (0,2,4)],dtype='f')
        noise=rng.normal(0,1,(w,w));broad=2.4*np.sin(x*.041+1.9*np.sin(y*.025+i))+1.8*np.cos(y*.11-.06*x+i)
        if i==4:
            bump=4.5*np.sin(x*.42+1.6*np.sin(y*.047)+.8*np.cos(x*.11)) + 2.8*np.sin(x*1.32+.04*y)
        elif i in (5,7,11,12,15):bump=2.8*np.cos(x*1.31)*np.sin(y*1.16)+2.2*noise
        else:bump=.8*np.sin(y*2.08)+noise*.88
        if i in (8,9,10):
            # Feather oxidation, confined to worn metal. No photographic objects.
            broad+=-5*np.maximum(0,np.sin(x*.13+y*.066)-.34)
        d=broad+bump;gy,gx=np.gradient(bump)
        v=np.stack((128-gx*1.7,128+gy*1.7,np.ones_like(d)*254),2)
        r=(.55 if i in METAL else .84)*255+np.clip(broad*1.4+bump,-15,15)
        rr=np.stack([np.ones_like(d)*255,r,np.ones_like(d)*(205 if i==10 else 98 if i==8 else 45 if i in METAL else 0)],axis=2)
        yy=(i//4)*w;xx=(i%4)*w
        for arr,val in [(full,color+d[:,:,None]),(nm,v),(mr,rr)]:
            arr[yy:yy+w,xx:xx+w]=np.uint8(np.rint(np.clip(val,0,255)))
    result=[]
    for im in [full,nm,mr]:
        f=io.BytesIO();Image.fromarray(im,'RGB').save(f,'JPEG',quality=87,optimize=True,subsampling=0);result.append(f.getvalue())
    return result

def kit(albedo):
    m=Model();m.maps[AT]=('image/jpeg',albedo)
    # Rich surface types share one UV atlas and one draw per room. BRDF
    # roughness/metal are mapped too; no dozens of calls for little objects.
    m.mat(AT,'ffffff',1.,1.,AT)
    b=m.box;t=m.tube
    def panel(n,k,a,b1,c,d):m.quad(n,k,a,b1,c,d)
    def ring(n,k,x0,rad0,x1,rad1,y,z):
        for j in range(32):
            a=2*pi*j/32;b1=2*pi*(j+1)/32
            P=lambda x,r,q:(x,y+r*cos(q),z+r*sin(q))
            panel(n,k,P(x0,rad0,a),P(x0,rad0,b1),P(x1,rad1,b1),P(x1,rad1,a))
    def washer(y,z,top):
        n=WEST;xc=-9.61;front=-9.326
        b(n,'cream',(xc,y,z+.402),(.553,.591,.796));b(n,'milk',(xc,y,z+.807),(.573,.610,.035))
        b(n,'seal',(front-.002,y,z+.111),(.009,.551,.024))
        b(n,'milk',(front+.002,y,z+.711),(.014,.56,.135))
        # Rip-top detergent drawer with actual pull and inset program control.
        b(n,'cream',(front+.013,y-.169,z+.720),(.019,.171,.096))
        b(n,'seal',(front+.028,y-.169,z+.711),(.009,.110,.017))
        t(n,'seal',(front+.008,y+.160,z+.717),(front+.027,y+.160,z+.717),.054,22)
        t(n,'milk',(front+.026,y+.160,z+.717),(front+.042,y+.160,z+.717),.040,18)
        b(n,'rust',(front+.044,y+.158,z+.740),(.004,.006,.014))
        for jj in range(5):b(n,'ink',(front+.016,y-.027+jj*.026,z+.729),(.007,.013,.028 if jj==4 else .005))
        zz=z+.405
        ring(n,'seal',front,.213,front+.011,.218,y,zz)
        ring(n,'tin',front+.010,.216,front+.031,.197,y,zz)
        ring(n,'milk',front+.030,.197,front+.041,.175,y,zz)
        ring(n,'seal',front+.041,.177,front+.029,.150,y,zz)
        ring(n,'glass',front+.029,.151,front+.018,.107,y,zz)
        ring(n,'glass',front+.018,.108,front+.014,.008,y,zz)
        t(n,'glass',(front+.010,y,zz),(front+.015,y,zz),.009,10)
        # Recessed handle meets the frame, no protruding open door.
        b(n,'seal',(front+.032,y-.190,zz),(.029,.033,.116))
        if not top:
            for yy in (-.202,.202):
                for xx in (-.199,.199):b(n,'seal',(xc+xx,y+yy,z-.018),(.081,.081,.039))
    washer(3.256,.309,False);b(WEST,'seal',(-9.61,3.256,1.150),(.524,.560,.048));washer(3.256,1.175,True)
    # Rack uprights are angle sections with edge flanges rather than cubes.
    def rack(n,cx,cy,dx,dy,zs,painting='oldgreen'):
        for xx in (-1,1):
            for yy in (-1,1):
                x=cx+xx*dx/2;y=cy+yy*dy/2
                b(n,painting,(x,y,1.411),(.027,.037,2.284))
                b(n,painting,(x-xx*.012,y+yy*.013,1.411),(.039,.011,2.284))
                b(n,'seal',(x,y,.279),(.061,.061,.022))
        for z in zs:
            b(n,'pine',(cx,cy,z),(dx+.028,dy+.052,.036))
            for xx in (-1,1):b(n,painting,(cx+xx*dx*.5,cy,z-.034),(.019,dy+.041,.044))
        t(n,painting,(cx+.012,cy-dy*.48,.504),(cx+.012,cy+dy*.48,2.481),.010,6)
    def carton(n,x,y,z,dx,dy,dz,k='kraft'):
        b(n,k,(x,y,z+dz*.5),(dx,dy,dz))
        b(n,'ochre',(x,y+.018,z+dz+.0015),(dx*.973,.032,.003))
        b(n,'paper',(x-dx/2-.0015,y+.040,z+dz*.59),(.003,.071,.047))
    def tin(n,x,y,z,r,h,k):
        t(n,k,(x,y,z+.003),(x,y,z+h-.007),r,16)
        for z0 in (z+.009,z+h-.014):t(n,'tin',(x,y,z0),(x,y,z0+.012),r+.004,16)
        for j in range(7):
            a=j*pi/7;a1=(j+1)*pi/7
            t(n,'tin',(x,y+r*cos(a),z+h*.64+r*.75*sin(a)),(x,y+r*cos(a1),z+h*.64+r*.75*sin(a1)),.0033,5)
    rack(WEST,-9.60,2.407,.36,.78,[.52,1.08,1.56,2.065])
    for y,h in ((2.20,.29),(2.49,.21)):carton(WEST,-9.57,y,2.084,.294,.218,h,'chalk' if y<2.3 else 'kraft')
    for j,k in enumerate(['cream','oldgreen','rust']):tin(WEST,-9.51,2.17+j*.201,1.581,.066,.153+.031*(j%2),k)
    for z in [1.102,1.152,1.210]:b(WEST,'rag',(-9.55,2.48,z),(.273,.36,.044))
    # A true exposed copper/rubber service line at the rear, with valves.
    for y in (3.027,3.485):
        t(WEST,'rust',(-9.862,y,.35),(-9.862,y,2.164),.012,8)
        t(WEST,'tin',(-9.861,y,2.121),(-9.772,y,2.121),.013,8)
    # The opposite window reads as caretaker maintenance, not another laundry.
    # This layer is behind the first wicker cart; the centre remains an aisle.
    rack(EAST,9.615,3.040,.412,1.254,[.49,1.092,1.643,2.155],painting='oldgreen')
    carton(EAST,9.60,2.69,2.177,.306,.335,.268);carton(EAST,9.57,3.048,2.177,.269,.292,.177,'chalk')
    for jj,(yy,r,h,k) in enumerate([(2.61,.102,.244,'rust'),(2.881,.122,.292,'oldgreen'),(3.163,.098,.212,'ochre'),(3.425,.095,.179,'cream')]):
        tin(EAST,9.54,yy,1.663,r,h,k)
    for yy in (2.782,3.218):
        carton(EAST,9.58,yy,1.114,.330,.34,.248,'chalk' if yy>3 else 'kraft')
    # Distinct hand-watering can on the upper end of a shelf, with spout,
    # rolled rim, a full arched grip, and floor-space under its neighbour.
    x=9.58;y=3.472;z=2.177
    t(EAST,'oldgreen',(x,y,z),(x,y,z+.177),.083,16,.097)
    t(EAST,'tin',(x,y,z+.170),(x,y,z+.185),.101,16)
    t(EAST,'seal',(x,y,z+.182),(x,y,z+.186),.074,14)
    t(EAST,'oldgreen',(x,y-.068,z+.070),(x-.025,y-.18,z+.19),.030,9,.014)
    t(EAST,'tin',(x-.025,y-.18,z+.19),(x-.032,y-.201,z+.209),.026,10)
    grip=[(x+.032*mathq,y+.098*cos(a),z+.143+.095*sin(a)) for a,mathq in [(pi*i/8,sin(pi*i/8)) for i in range(9)]]
    for a,c in zip(grip,grip[1:]):t(EAST,'oldgreen',a,c,.009,7)
    # Folded wooden step-ladder rests on the floor and leans on the side wall.
    for y0 in (4.454,4.822):
        t(EAST,'pine',(9.04,y0,.281),(9.73,y0,2.273),.026,7)
        t(EAST,'oldgreen',(9.34,y0,.282),(9.68,y0,2.13),.017,7)
    for f in (.15,.31,.47,.63,.79,.90):
        xx=9.04+.69*f;zz=.281+1.992*f;b(EAST,'pine',(xx,4.639,zz),(.071,.420,.038))
    for j in range(2):
        yy=4.982+j*.097
        t(EAST,'pine',(9.248,yy,.435),(9.72,yy+.063,2.286-j*.165),.012,9)
        b(EAST,'rust' if not j else 'oldgreen',(9.24,yy,.405),(.154,.055,.063))
        for u in range(8):
            b(EAST,'ochre',(9.169+u*.020,yy,.337),(.015,.048,.077))
    # Consolidate nodes/materials. Original metre-scale UVs address a guarded
    # local atlas cell, so no colour/interpolation bleeds between finishes.
    for node,surfs in list(m.mesh.items()):
        packed=Surface()
        for mat,s in surfs.items():
            idx=NAMES.index(mat);o=len(packed.p)
            for u,v in s.uv:
                a=.5+.46*sin(u*1.87+.34);d=.5+.46*sin(v*1.49+.51)
                packed.uv.append(((idx%4+a)/4,(idx//4+d)/4))
            packed.p.extend(s.p);packed.n.extend(s.n);packed.i.extend(o+j for j in s.i)
        m.mesh[node]={AT:packed}
    return m

def fit(source,target):
    imgs=atlas()
    with TemporaryDirectory(prefix='p52-e08-back-rooms-') as name:
        f=Path(name)/'part.glb';kit(imgs[0]).emit(f);combine_static(f,Path(source))
        data=f.read_bytes();s=int.from_bytes(data[12:16],'little');g=json.loads(data[20:20+s]);b=bytearray(data[28+s:])
        assert all(sum(n['name']==v for n in g['nodes'])==1 for v in (WEST,EAST))
        m=next(m for m in g['materials'] if m['name']==AT)
        for i,k in ((1,'surface-normal'),(2,'packed-rough-metal')):
            raw=imgs[i];v=len(g['bufferViews']);im=len(g['images']);tx=len(g['textures'])
            g['bufferViews'].append(dict(buffer=0,byteOffset=len(b),byteLength=len(raw)));b.extend(align(raw));g['images'].append(dict(name=AT+'-'+k,mimeType='image/jpeg',bufferView=v));g['textures'].append(dict(source=im))
            if i==1:m['normalTexture']={'index':tx,'scale':.45}
            else:m['pbrMetallicRoughness']['metallicRoughnessTexture']={'index':tx}
        g['buffers'][0]['byteLength']=len(b);j=align(js(g),b' ')
        Path(target).write_bytes(struct.pack('<III',0x46546c67,2,28+len(j)+len(b))+struct.pack('<II',len(j),0x4e4f534a)+j+struct.pack('<II',len(b),0x004e4942)+b)
if __name__=='__main__':
    import sys
    fit(*sys.argv[1:3])
