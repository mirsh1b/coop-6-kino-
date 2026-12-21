"""E06.S03 R1 alone. Real voluntary transfer at a public shelter; 27 seconds, two distinct body cameras.
Generate after E06.S02 P09/P10: each new cut inherits its own role's private dressing and terminal marks.
"""
from pathlib import Path
from math import sin,cos,radians,degrees,hypot,sqrt,pi
import json,struct
from e02_street_reels import hand,rig,tr,write,load
from e04_balance import bake,vector
from e04_reels import at
from e06_relief_square import ROOT,V,drizzle
from merge_unit import write as merge
D=27
def plate(base,out):
    """Append a small authored blue linen kerchief to the original role-private binary, no foreign ticket or environment duplication."""
    data=Path(base).read_bytes();jlen=struct.unpack_from('<I',data,12)[0];doc=json.loads(data[20:20+jlen])
    off=20+jlen;size=struct.unpack_from('<I',data,off)[0];blob=bytearray(data[off+8:off+8+size]);buf=doc['buffers'][0]
    del blob[buf['byteLength']:]
    def acc(vals,ftyp,typ,shape,limits=False):
        while len(blob)%4:blob.append(0)
        start=len(blob);fmt='<'+str(len(vals))+ftyp;blob.extend(struct.pack(fmt,*vals));v=len(doc['bufferViews']);doc['bufferViews'].append(dict(buffer=0,byteOffset=start,byteLength=len(blob)-start))
        a=dict(bufferView=v,componentType=typ,count=len(vals)//shape,type={1:'SCALAR',3:'VEC3'}[shape])
        if limits:a.update(min=[min(vals[k::shape]) for k in range(shape)],max=[max(vals[k::shape]) for k in range(shape)])
        doc['accessors'].append(a);return len(doc['accessors'])-1
    # New fourth relative target continues the released canvas from its exact final shape.
    # The helper's end goes onto the padded grip; the other folds lie on the boards.
    sling=next((m for m in doc['meshes'] if m.get('name')=='relief_wet_sling'),None)
    if sling is None:raise ValueError('requires the real outgoing wet-sling dressing')
    prims=sling['primitives'];sg=doc['accessors'][prims[0]['attributes']['POSITION']]
    assert sg['type']=='VEC3' and sg['count']==407
    view=doc['bufferViews'][sg['bufferView']];xx=struct.unpack_from('<'+str(3*sg['count'])+'f',blob,view.get('byteOffset',0)+sg.get('byteOffset',0))
    delta=[]
    for row in range(sg['count']):
        if row<345:
            patch,idx=divmod(row,115);j,i=divmod(idx,23);u=i/22.;v=[-1+j*.07/4,-.93+j*1.86/4,.93+j*.07/4][patch]
            x=.615+.255*u+v*(.038+.037*sin(pi*u));y=4.045-.415*u+.021*sin(3*pi*u)*v
            z=.327+.512*u**2.05+.054*sin(pi*u)*(.4+.6*cos(5.2*u+3.4*v))
        else:
            j,i=divmod(row-345,31);angle=i*2*pi/30
            x=.615+.020*cos(angle)+(j-.5)*.006;y=4.045+.038*sin(angle);z=.337+.017*(1-cos(angle))
        delta.extend([v-a for a,v in zip(xx[3*row:3*row+3],(x,z,-y))])
    sd=acc(delta,'f',5126,3,True);sling['weights'].append(0);sling['extras']['targetNames'].append('stowed')
    for pr in prims:pr['targets'].append({'POSITION':sd})
    # Gravity-draped, pinched upper corner; three folds converge at the grasp.
    vertices=[]; normals=[];tri=[[],[]];w,h=20,16
    def surf(s,t):
        x=(s-.5)*(.022+.24*t);y=-.206*t-.010*sin(pi*s)*t;z=(.017*sin(4*pi*s+t)+.010*cos(7*pi*s-2*t))*t+.010*sin(t*pi)+.013*t*t
        return (x,y,z)
    for j in range(h+1):
        for i in range(w+1):
            s=i/w;t=j/h;a=surf(s,t);b=surf(s+.001,t);c=surf(s,t+.001)
            u=[q-p for p,q in zip(a,b)];v=[q-p for p,q in zip(a,c)]
            nx=u[1]*v[2]-u[2]*v[1];ny=u[2]*v[0]-u[0]*v[2];nz=u[0]*v[1]-u[1]*v[0];L=sqrt(nx*nx+ny*ny+nz*nz)
            vertices.extend(a);normals.extend((nx/L,ny/L,nz/L))
            if i<w and j<h:
                ix=j*(w+1)+i;k=tri[int(i in (1,w-2) or j==h-2)];k.extend([ix,ix+1,ix+w+1,ix+1,ix+w+2,ix+w+1])
    pos=acc(vertices,'f',5126,3,True);norm=acc(normals,'f',5126,3);prim=[]
    for ids,col in zip(tri,([.049,.183,.326,1],[.138,.32,.479,1])):
        m=len(doc['materials']);doc['materials'].append(dict(name='indigo_twill_'+str(m),doubleSided=True,pbrMetallicRoughness=dict(baseColorFactor=col,metallicFactor=0,roughnessFactor=.94)))
        prim.append(dict(attributes=dict(POSITION=pos,NORMAL=norm),indices=acc(ids,'H',5123,1),material=m))
    mi=len(doc['meshes']);doc['meshes'].append(dict(name='folded_linen',primitives=prim));n=len(doc['nodes']);doc['nodes'].append(dict(name='relief_blue_kerchief',mesh=mi));doc['scenes'][doc.get('scene',0)]['nodes'].append(n);buf['byteLength']=len(blob)
    while len(blob)%4:blob.append(0)
    j=json.dumps(doc,separators=(',',':'),ensure_ascii=False).encode();j+=b' '*((-len(j))%4);out.write_bytes(b'glTF'+struct.pack('<II',2,28+len(j)+len(blob))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(blob),b'BIN\x00')+blob)

def spin(x,y,yaw,dx,dy):
    a=radians(yaw);return (x+dx*cos(a)-dy*sin(a),y+dx*sin(a)+dy*cos(a))
def last(z):return [0,*z[-1][1:]]
def freeze(a):
    if isinstance(a,dict):return {k:freeze(v) for k,v in a.items()}
    if isinstance(a,list) and a and isinstance(a[0],list):return [last(a)]
    return a
def route(old,keys):
    for i in range(len(keys)):
        yaw=old[-1] if i==0 else keys[i-1][-1];k=keys[i];keys[i]=[*k[:-1],yaw+(k[-1]-yaw+180)%360-180]
    return [[0,*old],*keys]
def roundrow(k):return [round(float(x),6) for x in k]
def packed(keys):return list(map(roundrow,keys))
def f(x,t):return at(x,t)[0]
def palm(actor,s,k,g=None):
    hand(actor,s,packed(k),g or [[0,.20],[D,.24]]);actor['hands'][s]['pad']='palm_locked'
def shape(actor,t,sx,sy,h):
    x,y,a=at(actor['root'],t);px,py=spin(x,y,a,sx,sy);return [px,py,h]
def build(source,seat):
    old=source['actors'];a=freeze(old);p=freeze(source['props'])
    n='shelter_folded_platform';q=p[n]['transform'][0];cx,cy,cz=q[1:4];yaw=q[6]
    # The chair with its previous passenger stays at the door; the folded platform rolls inboard separately.
    def cart(t):
        dx,dy=at([(0,0,0),(2.15,0,0),(3.25,.04,.055),(5.15,.20,.25),(7.25,.33,.51),(8.58,.355,.57),(D,.355,.57)],t)
        return cx+dx,cy+dy
    endx,endy=cart(9)
    # Room for a transfer at the side of the platform rather than walking through the boards.
    # Near edge on the initial Anton side, then the heel reaches floor outside the long frame.
    ox,oy,oa=old['anton']['root'][-1][1:];sx=1 if ox>=cx else -1
    # Toward the close side (Y minus) works for the physical wheelbase of this cart.
    astart=(ox,oy);seated=(endx+sx*.21,endy-.28);standing=(endx+sx*.22,endy-.69)
    asdest=(standing[0]+.62,standing[1]+.085)
    paths={'anton':[(2.15,ox,oy,oa),(4.8,ox+.105,oy+.16,oa-10),(7.4,seated[0],seated[1],15),(8.45,*seated,5),(10.05,*standing,-4),(11.7,*standing,-8),(15.4,*standing,25),(18.1,*standing,54),(22.05,*standing,42),(25.2,*standing,-5),(D,*standing,-10)],
           'asya':[(2.2,2.24,5.55,-63),(4.9,1.96,5.34,-41),(7.5,1.83,4.90,-20),(10.7,1.79,4.47,-17),(12.8,1.74,4.19,-21),(16.4,*asdest,-77),(18.7,*asdest,-84),(21.6,*asdest,-81),(25.0,asdest[0]+.14,asdest[1]+.16,-88),(D,asdest[0]+.14,asdest[1]+.16,-85)],
           'denis':[(.65,-.25,4.83,107),(2.2,-.26,4.92,96),(3.75,-.40,4.94,101),(5.25,-.69,4.79,-82),(6.6,-.91,4.03,85),(7.9,-.65,3.31,100),(9.05,-.33,2.76,118),(10.7,-.12,2.48,129),(13.5,.15,2.22,141),(16.4,.51,2.07,149),(18.7,.58,2.06,153),(21.5,.58,2.09,157),(D,.56,2.16,156)],
           'vera':[(2.2,2.64,4.17,-74),(4.6,2.52,3.54,-89),(7.0,2.24,3.13,-104),(10.5,1.97,2.81,-123),(14.6,1.80,2.68,-142),(18.8,1.67,2.63,-154),(22.3,1.56,2.67,-161),(D,1.56,2.67,-160)]}
    # Grip pair on the near/back-side handles of the same original dolly. The actors release in sequence.
    for role,side in [('porterb',1),('timur',-1)]:
        hx,hy=spin(cx,cy,yaw,.43*side,-.37);tx,ty=spin(cx,cy,yaw,.56*side,-.59)
        seq=([(0.65,cx-.76,cy+.43,-93),(1.2,cx-.79,cy-.10,-46),(1.9,tx,ty,yaw+side*152)] if role=='timur' else [(1.7,tx,ty,yaw+side*152)])
        for t in (2.15,3.25,5.15,7.25,8.58,10.05):
            x,y=cart(t);xx,yy=spin(x,y,yaw,.56*side,-.59);seq.append((t,xx,yy,yaw+side*152))
        x,y=cart(11);xx,yy=spin(x,y,yaw,.85*side,-.42);seq+= [(12.7,xx,yy,yaw+side*36),(15.7,xx+.065*side,yy+.09,yaw+side*55),(21,xx+.065*side,yy+.09,yaw+side*61),(D,xx+.065*side,yy+.09,yaw+side*51)]
        paths[role]=seq
    times=sorted({i/4 for i in range(D*4+1)}|{1.7,2.15,3.25,5.15,7.25,8.58,10.05,11.3,15.4,16.4,17.35,18.1,19.5,20.15,21.6,22.3,23.7,24.75})
    for i,(r,v) in enumerate(a.items()):
        orig=old[r];nr=orig['root'][-1][1:];base=orig.get('neck',[[0,0,0,0]])[-1][1:];sp=orig.get('spine',[[0,0,0,0]])[-1][1:];v['neck']=[[0,*base],[2.5+.22*(i%4),9,7-i%12,1],[7.2+i%4*.19,12,-9+i%13,-1],[11.3+i%3*.28,4,-3+i%7,0],[16.4+.22*(i%3),2,8-(i%10),1],[20.7+.3*(i%4),6,-7+i%9,0],[24+i%3*.27,-1,8-i%12,0],[D,3,0,0]]
        if r not in paths:continue
        v['root']=route(nr,paths[r]);v['spine']=[[0,*sp],[2.2,8,-1,1],[5.6,11,0,1],[9.1,8,1,1],[11.3,4,0,0],[16.4,7,-1,1],[21,4,1,0],[D,3,0,0]]
        if r=='anton':
            v['drop']=[[0,orig.get('drop',[[0,-.137]])[-1][1]],[2.25,-.16],[4.8,-.25],[7.4,-.548],[8.45,-.556],[9.25,-.389],[10.05,-.10],[11.3,-.055],[14.5,-.047],[19.1,-.027],[D,-.026]]
            v['spine']=[[0,*sp],[2.1,24,-3,3],[4.8,25,-5,2],[7.4,22,0,-1],[8.45,26,2,1],[9.25,31,2,2],[10.6,13,1,1],[12.4,6,0,0],[19.1,5,0,0],[22.3,3,-2,0],[24.75,-1,0,0],[D,5,0,0]]
        for k in ('hands','feet'):v.pop(k,None)
        grounded={s:tuple(k[-1][1:]) for s,k in orig['feet'].items()};bake(v,D,grounded)
        if r in ('timur','porterb'):
            v['drop']=[[0,orig.get('drop',[[0,0]])[-1][1]],[1.7,-.140],[2.15,-.167],[6.5,-.171],[8.58,-.161],[9.85,-.094],[11.3,-.025],[13.2,0],[D,0]]
            v['spine']=[[0,*sp],[1.7,15,2,1],[2.15,21,1,1],[6.5,23,1,1],[8.58,18,0,1],[11.3,8,1,0],[13.2,5,0,0],[D,3,0,0]]
    # Grounded, staggered heel-toe transfer, released sleeve then bare right palm raised of his own accord.
    ar=a['anton'];initial={k:old['anton']['feet'][k][-1][1:] for k in ('l','r')}
    for s,off,gate in [('l',.139,8.38),('r',-.139,9.21)]:
        # Keep both boots outside the board footprint, with ankle at .074 above the wet concrete.
        tx,ty=standing[0]+off,standing[1]+(.046 if s=='r' else .005)
        home=initial[s];edge=[seated[0]+off,endy-.440,.074];land=[tx,ty,.074]
        ar['feet'][s]=[[0,*home],[1.75,*home],[4.6,home[0]+.09,home[1]+.14,.11],[6.3,edge[0]-.04,edge[1]-.06,.124],[7.4,*edge],[gate,*edge],[gate+.36,(edge[0]+tx)/2,(edge[1]+ty)/2,.18],[gate+.82,*land],[D,*land]]
    for r,sign,hside in [('porterb',1,'r'),('timur',-1,'l')]:
        hh=[]
        for t in times:
            x,y=cart(t);hx,hy=spin(x,y,yaw,.43*sign,-.37);w=f([(0,0),(1.7,.96),(2.15,1),(8.58,1),(9.1+(.5 if sign<0 else 0),.74),(10.6,0),(D,0)],t)
            hh.append([t,hx,hy,.858+cz,w])
        palm(a[r],hside,hh,[[0,.03],[1.7,.40],[2.15,.62],[8.58,.62],[10.6,.04],[D,.06]])
    for tag in ('shelter_folded_platform','board_axle_f','board_axle_r','wash_mark','holder_pencil'):
        if tag not in p:continue
        st=p[tag]['transform'][0][1:7];rows=[]
        for t in times:
            x,y=cart(t);dx=x-cx;dy=y-cy;vals=st.copy();vals[0]+=dx;vals[1]+=dy
            if 'axle' in tag:vals[3]-=degrees(hypot(dx,dy)/.092)
            rows.append(roundrow([t,*vals]))
        p[tag].update(tr(*rows))
    # Relaxed linen passes between two living hands, with a short two-hand overlap, never teleporting onto the receiver.
    # Use the same physical seam for both views. The helpers' medical wheelchair is never claimed to be Anton's.
    scarf=[];ah=[];rh=[];wave=[];r=ar
    for t in times:
        orig=shape(a['asya'],t,-.246,-.235,.977);received=shape(r,t,.237,-.226,1.230)
        ax,ay=asdest;ex,ey=standing;offer=[.5*(ax+ex),.5*(ay+ey)-.170,1.190]
        reach=f([(0,0),(14.3,0),(16.4,.51),(17.35,1),(19.5,1),(20.15,0),(D,0)],t)
        src=[o+(g-o)*reach for o,g in zip(orig,offer)]
        take=f([(0,0),(18.1,0),(19.5,1),(D,1)],t);ret=f([(0,0),(19.5,0),(20.15,1),(D,1)],t)
        dst=[g+(o-g)*ret for o,g in zip(received,offer)];pt=[u*(1-take)+j*take for u,j in zip(src,dst)]
        scarf.append(roundrow([t,*pt,-4+4*sin(t*1.72),4,9+4*sin(t*.71)]))
        ah.append([t,*src,f([(0,1),(19.5,1),(20.15,0),(D,0)],t)])
        rh.append([t,*dst,f([(0,0),(16.4,0),(17.35,.20),(18.1,.92),(19.5,1),(D,1)],t)])
        # Free right hand (sleeve clears first; then a distinct, held greeting on the quoted reply).
        q=shape(r,t,-.266,-.250,.91);g=shape(r,t,-.33,-.19,1.52)
        u=f([(0,0),(21.6,0),(22.8,.85),(23.7,1),(24.75,.95),(25.9,.45),(D,0)],t)
        q=[q[k]+(g[k]-q[k])*u for k in range(3)];q[0]+=.032*u*sin((t-23)*4.5)
        wave.append([t,*q,f([(0,0),(2.15,.60),(4.8,.62),(7.4,0),(21.6,0),(22.8,1),(25.9,.80),(D,0)],t)])
    palm(a['asya'],'r',ah,[[0,.57],[16.4,.47],[19.5,.37],[20.15,.05],[D,.05]])
    palm(r,'l',rh,[[0,.02],[17.35,.06],[18.1,.33],[19.5,.53],[D,.48]])
    palm(r,'r',wave,[[0,.34],[5.5,.31],[8.4,.09],[21.6,.05],[23.25,0],[25.1,.02],[D,.13]])
    p['relief_blue_kerchief']=tr(*scarf)
    for k in p['relief_blue_kerchief']['transform']:
        k[7]=round(f([(0,.60),(13.4,.60),(15.1,.72),(16.4,.89),(17.35,1),(D,1)],k[0]),6)
    if 'relief_wet_sling' in p:
        # The previous shot leaves the sewn canvas released, still attached to this folded platform.
        sling=p['relief_wet_sling'];st=sling.get('transform',[[0,0,0,0,0,0,0,1]])[0]
        sling.update(tr(*[[t,st[1]+cart(t)[0]-cx,st[2]+cart(t)[1]-cy,*st[3:7]] for t in times]))
        switch=[[0,0],[.22,0],[1,.37],[1.7,.91],[2.15,1],[D,1]]
        sling['morph']['settle']=[[t,1-v] for t,v in switch];sling['morph']['stowed']=switch
    # Move carried packs and screens with their person; do not copy private labels into the other dressing.
    for who,names in [('asya',['wool_bundle_c']),('denis',['shelter_tablet_d','d_call_card','shelter_tab_d']),('vera',['shelter_tablet_v','shelter_tab_v'])]:
        before=old[who]['root'][-1][1:];after=a[who]['root']
        for name in names:
            if name not in p or 'transform' not in p[name]:continue
            st=p[name]['transform'][0][1:7];pp=[]
            for t in times:
                xx,yy,yyaw=at(after,t);rx,ry=spin(xx,yy,yyaw-before[2],st[0]-before[0],st[1]-before[1]);pp.append(roundrow([t,rx,ry,*st[2:5],st[5]+yyaw-before[2]]))
            p[name].update(tr(*pp))
        prevH=old[who].get('hands',{})
        for side,bb in prevH.items():
            if side in a[who].get('hands',{}):continue
            st=bb['keys'][-1][1:];ff=[]
            for t in times:
                xx,yy,yyaw=at(after,t);rx,ry=spin(xx,yy,yyaw-before[2],st[0]-before[0],st[1]-before[1]);ff.append([t,rx,ry,st[2],st[3]])
            palm(a[who],side,ff)
    # At the cut carry through the outgoing live palm positions, especially the
    # right hand on the dolly and the helper holding the loose end of the canvas.
    for role,which in [('anton','r'),('porterb','r'),('asya','r')]:
        h=a[role]['hands'][which];prev=old[role].get('hands',{}).get(which)
        if not prev:continue
        incoming=prev['keys'][-1][1:];previousGrip=prev.get('grip',[[0,0]])[-1][1]
        for k in h['keys']:
            if k[0]>2.15:break
            w=f([[0,0],[.22,0],[1,.37],[1.7,.91],[2.15,1]],k[0])
            k[1:]=[round(u*(1-w)+v*w,6) for u,v in zip(incoming,k[1:])]
            if role=='porterb':
                x,y=cart(k[0]);k[1:]=[round(incoming[0]*(1-w)+(.87+x-cx)*w,6),round(incoming[1]*(1-w)+(3.63+y-cy)*w,6),round(incoming[2]*(1-w)+.855*w,6),1]
        h['grip'][0][1]=previousGrip
    p['relief_blue_kerchief']['visible']=[[0,0],[1.05,0],[1.12,1],[D,1]]
    p.update(drizzle(42+56,D))
    
    tx,ty=standing
    if seat=='d':
        focus=[(0,cx,cy,.70,23),(2,cx+.22,cy,.88,24),(4.4,cx+.20,cy+.18,.78,25),(7.25,endx,endy-.18,.55,25),(9.21,tx,ty,.31,25),(10.7,tx,ty,.61,24),(12.6,tx,ty,1.32,27),(15.4,tx+.24,ty,.99,25),(18.3,tx+.31,ty-.1,1.09,31),(20.9,tx+.14,ty,1.27,29),(23.7,tx,ty,1.44,28),(D,tx,ty,1.37,26)]
    else:
        focus=[(0,cx+.15,cy,.98,24),(2.5,cx+.40,cy-.10,.94,25),(5.7,endx-.06,endy-.14,.75,25),(8.5,tx,ty,.68,25),(10.6,tx,ty,.99,25),(12.1,tx+.44,ty+.02,1.36,26),(15.3,tx+.44,ty+.03,1.34,27),(18.1,tx+.35,ty-.15,1.15,26),(20.7,tx+.21,ty+.03,1.26,26),(23.7,tx,ty,1.42,28),(D,tx+.24,ty,1.32,25)]
    camera=[];view=a['denis' if seat=='d' else 'vera']
    for t in sorted({i/2 for i in range(55)}|{k[0] for k in focus}):
        x,y,yaw=at(view['root'],t);qx,qy,h,l=at(focus,t);L=max(.001,hypot(qx-x,qy-y));ht=1.55 if seat=='d' else f([(0,1.50),(3,1.42),(6.1,1.17),(10.7,1.16),(14,1.38),(22.3,1.45),(D,1.48)],t)
        camera.append(roundrow([t,x+.21*(qx-x)/L,y+.21*(qy-y)/L,ht+.006*sin(t*1.8),qx,qy,h,l]))
    return dict(version=1,clock='shot',baked=True,duration=D,camera=camera,actors=a,props=p)
def write_pair(root,base=None,ids=('09','10'),sourceids=None):
    root=Path(root);base=Path(base or root);cat=load(base/'art/units/E06.json')['shots'];inc={}
    for i,tag in enumerate(('d','v')):
        ref=cat['E06.S02.P'+(sourceids or ids)[i]];prior=load(base/ref['clip']);cl=build(prior,tag);detail=V+'e06_safe_linen_'+tag+'.glb';plate(base/ref['dressing']['model'],root/detail)
        cp=V+'clips/ce06s03p0'+str(i+1)+'.json';write(root/cp,cl);inc['E06.S03.P0'+str(i+1)]={**ref,'clip':cp,'dressing':{'model':detail}}
    merge(root,'E06',dict(schema=1,shots=inc),inc)
if __name__=='__main__':write_pair(ROOT)
