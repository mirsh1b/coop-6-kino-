"""E06.S03 27–53s: independent cart, blankets, medical path and branching handover.
No determined fate is revealed in these common shots. The optional Asya camera gets no private drawing.
"""
from pathlib import Path
from math import hypot,sin,cos,pi,degrees
from e02_street_reels import MODELS,rig,tr,write,load
from e04_balance import bake
from e04_reels import at,window
from e06_relief_square import ROOT,V,printed,drizzle
from e06_relief_transfer import layer
from e06_two_carriers import equipment,WHEELS
from e06_safe_shore import spin,freeze,route,palm
from merge_unit import write as merge
D=26
def detail(tag):
    m=layer('x');extra=equipment();m.mesh.update(extra.mesh);m.maps.update(extra.maps);m.mats.update(extra.mats)
    # Clear all historical private projector/card graphics (not just visibility) at the common edit.
    for n in list(m.mesh):
        if n.startswith(('d_','v_')):del m.mesh[n]
    m.mat('stow_canvas','506d75',.91,.01);m.mat('kerf','647a83',.87,.03);m.mat('vest','586766',.94,0);m.mat('vest_web','313e41',.86,.02)
    # Soft wet cover is folded over the rolling handle after the outgoing volunteer stowed it.
    n='stow_cover'
    def cp(u,v):
        x=.175+.255*u+v*(.038+.037*sin(pi*u));y=.045-.415*u+.021*sin(3*pi*u)*v
        z=.327+.512*u**2.05+.054*sin(pi*u)*(.4+.6*cos(5.2*u+3.4*v))
        return x,y,z
    for i in range(25):
        for j in range(10):
            u=i/25;v=2*j/10-1;m.quad(n,'kerf' if j in (0,9) else 'stow_canvas',cp(u,v),cp(u+.04,v),cp(u+.04,v+.2),cp(u,v+.2))
    # Two distinct dried equipment sets are waiting, not prematurely worn by either rank.
    for i in range(2):
        x=-.94+i*.60;y=6.42;z=1.38+i*.018;nm='civic_kit_wall'
        m.tube(nm,'steel',(x,y+.12,z+.30),(x,y-.035,z+.30),.014,12)
        for side in (-1,1):
            m.tube(nm,'vest_web',(x+.106*side,y,z+.04),(x+.10*side,y+.04,z+.29),.032,12)
        for j in range(10):
            zz=z-.26+j*.046;w=.163+.022*sin(pi*j/10);ww=.163+.022*sin(pi*(j+1)/10)
            m.quad(nm,'vest',(x-w,y-.06,zz),(x+w,y-.06,zz),(x+ww,y-.065,zz+.046),(x-ww,y-.065,zz+.046))
        for j in range(3):m.box(nm,'vest_web',(x,y-.068,z-.18+j*.085),(.30,.012,.018))
        for side in (-1,1):m.box(nm,'vest_web',(x+.096*side,y-.071,z+.07),(.06,.018,.079))
    # Rolled emergency cloth carried by the medic: two tails hang below the forearms.
    n='relief_team_throw';m.mat('coverteam','adab92',.96,0)
    for i in range(16):
        for j in range(10):
            def pv(x,y):return (x*.50-.25,(y-.5)*.32,.04+.019*sin(x*15)+.014*cos(y*14+x)-.126*abs(2*x-1)**2)
            u=i/16;v=j/10;ma='kerf' if j in (1,8) else 'coverteam';m.quad(n,ma,pv(u,v),pv(u+1/16,v),pv(u+1/16,v+.1),pv(u,v+.1))
    # A muted handset physically held by the civilian coordinator, without private writing.
    n='relief_handset';m.box(n,'rubber',(0,0,0),(.057,.042,.110));m.tube(n,'rubber',(.016,0,.052),(.017,.002,.123),.005,11)
    for j in range(4):m.box(n,'steel',(0,-.0215,j*.009),(.029,.002,.002))
    if tag=='d':
        # The notebook and the mark it matches are separate physical surfaces on the receiving side.
        n='relief_markbook';m.mat('pencilgraph','655d51',.96,0);m.box(n,'oak',(0,0,-.008),(.196,.146,.014));m.box(n,'paper',(0,0,0),(.189,.14,.006))
        for j in range(5):m.box(n,'seams',(0,-.05+j*.021,.0034),(.159,.001,.0008))
        for x,y,z in [(-.036,-.018,.0041),(-.031,-.018,.0052)]:
            m.tube(n,'pencilgraph',(x,y,z),(x+.06,y+.028,z),.0025,8);m.tube(n,'pencilgraph',(x+.06,y+.028,z),(x+.071,y+.026,z),.002,8)
    return m

def prop_path(name,src,actor,old):
    start=src[name]['transform'][0][1:];o=old['root'][-1][1:];out=[]
    for t in TIMES:
        x,y,a=at(actor['root'],t);px,py=spin(x,y,a-o[2],start[0]-o[0],start[1]-o[1]);out.append([t,px,py,start[2],*start[3:5],start[5]+a-o[2]])
    return tr(*out)
def along(tables,t):return at(tables,t)
TIMES=sorted({i/4 for i in range(105)}|{.8,1.3,1.7,2.1,3.8,4.4,6.6,7.3,8.6,9.7,10.4,12.6,14.4,16.3,17.4,18.3,20.2,21.8,23.5,24.5,25.4})
TROLLEY=[(0,-2.90,4.94),(14.6,-2.90,4.94),(16.3,-2.88,4.94),(18.3,-2.73,4.94),(20.2,-2.57,4.91),(22.5,-2.22,4.90),(23.5,-2.12,4.90),(24.5,-2.10,4.90),(D,-2.10,4.90)]
FIRST=[(0,.795,4.57),(1.3,.795,4.57),(3.8,1.10,4.75),(6.6,1.71,5.08),(9.7,2.55,5.21),(12.6,3.03,5.53),(15,3.26,6.12),(17.4,3.45,6.62),(D,3.45,6.62)]
def draw(source):
    old=source['actors'];prev=freeze(source['props'])
    beginnings={r:q['root'][-1][1:] for r,q in old.items()}
    coords={
      'denis':[(1.3,.43,2.31,143),(3.8,.30,2.96,145),(6,.13,3.59,112),(8.6,-.21,3.86,118),(11.3,-.67,4.12,121),(14.4,-1.31,4.12,83),(16.3,-1.71,4.09,118),(18.3,-2.11,4.12,174),(20.2,-2.28,4.18,-179),(22.5,-2.00,4.22,164),(24.5,-1.79,4.24,169),(D,-1.79,4.24,169)],
      'vera':[(1.7,1.53,2.88,-142),(4.4,1.26,3.1,-145),(7.3,.60,3.53,-130),(10.4,-.01,4.00,-123),(12.6,-.49,4.51,-125),(15,-.88,5.34,-90),(17.4,-1.36,5.57,-82),(19.8,-1.88,5.58,-36),(21.8,-1.97,5.59,-12),(24.5,-1.80,5.57,-9),(D,-1.80,5.57,-9)],
      'asya':[(1.3,1.78,4.16,100),(3.8,2.14,4.30,126),(7.3,2.18,4.34,151),(10.4,2.05,4.37,163),(11.8,2.05,4.78,162),(12.6,2.16,5.14,151),(13.5,2.37,5.53,-150),(17.4,2.39,5.61,137),(21.8,2.23,5.79,117),(D,2.25,5.85,132)],
      'older':[(2.1,1.23,5.95,-78),(6.6,-.09,6.07,-87),(9.7,-1.23,6.13,-104),(12.6,-2.28,6.21,-110),(16.3,-3.13,6.30,-132),(19.5,-3.50,6.63,-160),(23.5,-3.64,6.88,2),(D,-3.64,6.88,2)],
      'archivist':[(2.1,.69,5.42,-75),(6.6,-.52,5.63,-98),(9.7,-1.81,5.77,-100),(12.6,-2.60,6.04,-129),(16.3,-3.42,6.43,-145),(19.5,-3.65,7.14,-142),(23.5,-3.48,7.34,-5),(D,-3.48,7.34,-5)],
      'marina':[(2.1,-1.25,5.84,-19),(4.4,-1.32,5.76,-38),(7.3,-1.48,5.86,-100),(12.6,-2.26,5.97,-82),(16.3,-2.64,5.94,23),(21.8,-2.83,5.91,31),(D,-2.9065,5.837,31)],
      'gleb':[(2.1,-2.80,3.78,138),(5,-2.79,3.71,149),(10.4,-2.86,3.79,154),(16.3,-2.91,3.91,150),(21.8,-2.90,3.96,147),(D,-2.7823,4.0206,153)],
      'worker':[(3.8,3.24,5.41,-135),(6.6,3.03,5.81,95),(9.7,2.75,5.90,-69),(13.5,2.90,6.06,-42),(17.4,2.98,6.13,-35),(D,2.96,6.15,-38)],
    }
    beginnings.update(marina=(-1.19,6.13,-21),gleb=(-2.99,3.67,145))
    for role,local in [('porterc',(.43,-.65)),('porterd',(-.43,-.65))]:
        coords[role]=[(1.3,FIRST[0][1]+local[0],FIRST[0][2]+local[1],177),*[(q[0],q[1]+local[0],q[2]+local[1],177) for q in FIRST[2:]]]
    for role,oy in [('porterb',-.55),('adulta',.59)]:
        coords[role]=[(2.1,-.20 if oy<0 else 1.65,3.28 if oy<0 else 6.28,-83),(6.6,-1.52 if oy<0 else .2,3.43 if oy<0 else 6.17,-83),(11.3,-2.39 if oy<0 else -1.79,3.65 if oy<0 else 5.84,-107),(14.6,-3.08,4.94+oy,170 if oy<0 else -10),*[(q[0],q[1]-.18,q[2]+oy,170 if oy<0 else -10) for q in TROLLEY[2:]],(26,-2.12 if oy<0 else -2.35,4.03 if oy<0 else 6.12,116 if oy<0 else 32)]
        coords[role]=[q for k,q in enumerate(coords[role]) if k==len(coords[role])-1 or q[0]<26]
    active={};p={}
    for i,(r,keys) in enumerate(coords.items()):
        orig=old.get(r,{});yaw0=orig.get('neck',[[0,0,0,0]])[-1][1:];sp=orig.get('spine',[[0,0,0,0]])[-1][1:]
        neck=[[0,*yaw0],[1.3+i%3*.15,5,8-i%8,1],[4.4+i%4*.2,13,-12+i%13,0],[7.3,5,8-i%9,-1],[10.4+i%4*.2,8,-4+i%6,0],[14.4,4,10-i%15,1],[18.3,8,2-i%8,0],[21.8+i%3*.2,3,-4+i%8,-1],[D,3,0,0]]
        v=rig(route(beginnings[r],keys),neck,[[0,*sp],[2.1,4,2,1],[5,7,0,0],[10.4,5,0,0],[15,9,-2,0],[20.2,11,0,0],[24.5,7,0,0],[D,5,0,0]])
        if r in ('porterc','porterd'):v['drop']=[[0,0],[1.3,-.143],[4.4,-.151],[14.4,-.15],[17.4,-.147],[18.3,-.135],[20.2,-.028],[D,-.018]]
        active[r]=v;pf={k:tuple(v[-1][1:]) for k,v in orig.get('feet',{}).items()};bake(v,D,pf or None)
    # Right-hand aid route keeps to the east; separate people/blankets go through the west portal.
    for r,sign in [('porterc',1),('porterd',-1)]:
        hh=[]
        for t in TIMES:
            x,y=at(FIRST,t);hh.append([t,x+.43*sign,y-.37,.858,at([(0,0),(1.3,1),(17.4,1),(18.3,.93),(20.2,0),(D,0)],t)[0]])
        palm(active[r],'r' if sign==1 else 'l',hh,[[0,.08],[1.3,.56],[17.4,.56],[20.2,.06],[D,.06]])
    for n in ('stow_cover','shelter_folded_platform','board_axle_f','board_axle_r','wash_mark','holder_pencil'):
        if n not in prev and n!='stow_cover':continue
        st=prev.get(n,{'transform':[[0,FIRST[0][1],FIRST[0][2],0,0,0,0,1]]})['transform'][0][1:7];kk=[];dist=0;last=None
        for t in TIMES:
            x,y=at(FIRST,t);dist+=hypot(x-last[0],y-last[1]) if last else 0;last=x,y;v=st.copy();v[0]+=x-FIRST[0][1];v[1]+=y-FIRST[0][2]
            if 'axle' in n:v[3]-=degrees(dist/.092)
            kk.append([t,*v])
        p[n]=tr(*kk)
        if n=='holder_pencil':p[n]['visible']=[[0,0],[D,0]]
    keys={n:[] for n in ['handoff_dolly',*['handoff_wheel_'+k for k in WHEELS]]};last=None;d=0
    for t in TIMES:
        x,y=at(TROLLEY,t);d+=hypot(x-last[0],y-last[1]) if last else 0;last=x,y;keys['handoff_dolly'].append([t,x,y,0,0,0,0])
        for k,(dx,dy) in WHEELS.items():keys['handoff_wheel_'+k].append([t,x+dx,y+dy,.085,0,degrees(d/.085),0])
    p.update({k:tr(*v) for k,v in keys.items()})
    for r,sign,side in [('porterb',-1,'l'),('adulta',1,'r'),('denis',-1,'l'),('vera',1,'r')]:
        h=[];wgt=[(0,0),(12.6,0),(14.6,1),(22.5,1),(23.5,.71),(24.5,0),(D,0)] if r in ('porterb','adulta') else [(0,0),(21,0),(22.5,.40),(24.5,1),(D,1)]
        for t in TIMES:
            x,y=at(TROLLEY,t);h.append([t,x+(-.235 if r in ('porterb','adulta') else .285),y+sign*.299,1.056,at(wgt,t)[0]])
        palm(active[r],side,h,[[0,.07],[12.6,.10],[16.3,.43],[22.5,.45],[D,.39]])
    for r,n in [('older','wool_bundle_a'),('archivist','wool_bundle_b')]:
        p[n]=prop_path(n,prev,active[r],old[r])
        for side,h in old[r].get('hands',{}).items():
            st=h['keys'][-1][1:];o=beginnings[r];kk=[]
            for t in TIMES:
                x,y,a=at(active[r]['root'],t);px,py=spin(x,y,a-o[2],st[0]-o[0],st[1]-o[1]);kk.append([t,px,py,st[2],st[3]])
            palm(active[r],side,kk)
    # Medic and Asya share one blanket; no detached object follows an absent actor.
    k=[];hr=[];hl=[];asy=[]
    for t in TIMES:
        x,y,yaw=at(active['worker']['root'],t);x,y=spin(x,y,yaw,0,-.315);k.append([t,x,y,1.005,0,0,yaw]);lx,ly=spin(x,y,yaw,.16,.03);rx,ry=spin(x,y,yaw,-.16,.03)
        w=at([(0,0),(5,0),(7.3,.51),(10.4,1),(D,1)],t)[0];hr.append([t,rx,ry,1.009,w]);hl.append([t,lx,ly,1.009,w])
        ax,ay=spin(x,y,yaw,-.23,-.03);asy.append([t,ax,ay,.968,at([(0,0),(8.6,0),(12.6,.82),(13.5,1),(14.4,.79),(16.3,0),(D,0)],t)[0]])
    p['relief_team_throw']=tr(*k);p['relief_team_throw']['visible']=[[0,0],[4.9,0],[5.0,1],[D,1]]
    palm(active['worker'],'r',hr);palm(active['worker'],'l',hl);palm(active['asya'],'r',asy)
    radio=[];rh=[]
    for t in TIMES:
        x,y,a=at(active['marina']['root'],t);h=at([(0,.96),(3,.99),(5.5,1.30),(7,1.34),(10.4,1.19),(13.5,.98),(15,.97),(19,1.13),(22.6,.97),(D,.97)],t)[0];px,py=spin(x,y,a,-.21,-.205);radio.append([t,px,py,h,-5,2,a]);rh.append([t,px,py,h,1])
    p['relief_handset']=tr(*radio);palm(active['marina'],'r',rh)
    # Old wheelchair remains separate from the next trolley, occupied by the unrelated adult.
    for r in ('adultb',):
        active[r]=freeze(old[r])
    for n in [q for q in prev if q.startswith('relief_transfer_')]:p[n]=prev[n]
    for n in ['shelter_tablet_d','shelter_tablet_v','shelter_tab_d','shelter_tab_v','wool_bundle_c']:
        p[n]={'visible':[[0,0],[D,0]]}
    for r in ('denis','vera'):
        n='shelter_tab_'+r[0];p[n]=prop_path(n,prev,active[r],old[r])
    p.update(drizzle(120,D))
    return active,p
def book(a,p):
    k=[];h=[]
    for t in TIMES:
        r=a['denis'];x,y,az=at(r['root'],t);rise=at([(0,0),(2.1,0),(3.8,1),(8.6,1),(11.3,.48),(13.5,0),(D,0)],t)[0]
        xx,yy=spin(x,y,az,.015,-.385);zz=.98+.23*rise;k.append([t,xx,yy,zz,0,0,az])
        xx,yy=spin(xx,yy,az,-.058,-.023);h.append([t,xx,yy,zz-.008,rise])
    p['relief_markbook']=tr(*k);p['relief_markbook']['visible']=[[0,0],[2.1,0],[2.35,1],[11.3,1],[12.2,0],[D,0]]
    palm(a['denis'],'r',h)
def camera(a,p,s):
    foc={
     'd':[(0,.81,4.55,.93,25),(1.7,1.02,4.77,.79,25),(3.5,.25,3.18,1.1,27),(6,0,3.66,1.18,32),(8.6,1.83,5.18,.34,31),(12.6,1.62,5.82,.82,26),(15,-2.62,4.93,.75,26),(18.3,-2.51,4.68,.37,28),(22.5,-1.86,4.66,.35,29),(24.5,-1.70,4.66,.16,27),(D,-1.73,4.66,.14,28)],
     'v':[(0,1.34,4.74,1.07,24),(3.8,2.12,5.18,.94,24),(6.6,-.45,5.76,1.04,24),(10.4,-2.22,6.01,1.19,28),(13.5,3.34,6.61,1.12,24),(15,-.91,6.43,1.23,25),(18.3,-2.92,5.99,1.25,29),(21.8,-2.72,5.84,1.23,25),(24.5,-2.32,4.77,1.06,24),(D,-2.48,4.43,1.19,24)],
     'x':[(0,2.81,5.63,1.06,24),(3.8,3.53,5.33,1.1,24),(6.6,4.31,5.55,1.15,26),(10.4,4.50,5.61,1.05,27),(13.5,4.45,5.64,1.08,30),(16.3,4.40,5.85,1.16,28),(19.5,3.41,6.28,1.25,25),(23.5,-.88,4.77,1.34,26),(D,-1.76,4.84,1.22,26)]}[s]
    r={'d':'denis','v':'vera','x':'asya'}[s];rr=a[r]['root'];out=[]
    for t in sorted({i/2 for i in range(53)}|{q[0] for q in foc}|{2.1,2.35,5.8,7.1,7.5}):
        x,y,_=at(rr,t);u,v,z,f=at(foc,t)
        if s=='d' and 3.5<=t<=7.1:
            u,v,z=at(p['relief_markbook']['transform'],t)[:3];z+=.004
        if s=='v' and 2.5<=t<=5:
            cx,cy=at(FIRST,t);u,v,z,f=cx+.10,cy-.04,.48,24
        if s=='v' and t>=17.4:
            cx,cy=at(TROLLEY,t);u,v,z=cx+.10,cy+.18,1.05
            f=21 if t>=22.5 else 24
        if s=='x' and 9<=t<=15:
            u,v,z=at(p['relief_team_throw']['transform'],t)[:3];z+=.032
        dist=max(.001,hypot(u-x,v-y));h={'d':1.55,'v':1.515,'x':1.55}[s]+.006*sin(1.63*t)
        out.append([t,x+.205*(u-x)/dist,y+.205*(v-y)/dist,h,u,v,z,f])
    return out
def make(root=ROOT):
    root=Path(root);gr={};source=load(root/(V+'clips/ce06s03p01.json'))
    for tag in 'dvx':
        m=detail(tag);dr=V+'e06_common_doors_'+tag+'.glb';m.emit(root/dr);a,p=draw(source)
        if tag=='d':book(a,p)
        cam=camera(a,p,tag)
        for num,l,h in [('07',0,15),('09',15,26)] if tag=='d' else [('08',0,15),('10',15,26)] if tag=='v' else [('90',0,26)]:
            clip=V+'clips/ce06s03p'+num+'.json';write(root/clip,dict(version=1,clock='shot',baked=True,duration=h-l,camera=window(cam,l,h),actors=window(a,l,h),props=window(p,l,h)))
            cast=[dict(role=r,model=V+MODELS[r]+'.glb',**({'when':{'eq':['state.asya','healthy']}} if r=='asya' else {})) for r in a]
            gr['E06.S03.P'+num]=dict(set='courtyard',setup='measured',model=V+'e06_shelter.glb',dressing={'model':dr},cast=cast,clip=clip)
    merge(root,'E06',dict(schema=1,shots=gr),gr)
if __name__=='__main__':make()
