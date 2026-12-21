"""E06.S02 R1 primary views only: original civilian shelter and dry entrance."""
from math import cos, sin, radians, degrees, hypot, pi
from pathlib import Path

from e02_street_reels import MODELS, hand, load, rig, tr, write
from e04_balance import bake, vector
from e04_reels import at
from e06_relief_square import ROOT, V, drizzle
from e06_relief_walk import bounded_linear, dressing
from merge_unit import write as merge

DURATION = 18
LABELS = {'d':('denis', '05', '01'), 'v':('vera', '06', '02')}
PATH = [(0,3.54,2.52,-174),(6.3,3.54,2.52,-174),(7.35,3.51,2.74,-172),
        (9.1,3.45,3.27,-175),(11.3,3.46,4.14,-181),(13.7,3.47,5.08,-181),
        (15.8,3.47,5.77,-180),(16.4,3.47,5.81,-180),(18,3.47,5.81,-180)]
TIMES = sorted({round(k/8,5) for k in range(145)} | {p[0] for p in PATH} |
               {.3,.45,1.52,2.38,4.02,4.68,5.34,6.12,12.05,16.75,17.35})
# The same chair, occupant and group positions are compiled once for both cameras.
def angle(a,b):
    return (b-a+180)%360-180

def chair(t):
    return at(PATH,t)

def along(x,y,a,i,j):
    q=radians(a)
    return x+i*cos(q)-j*sin(q),y+i*sin(q)+j*cos(q)

def layer(seat):
    m=dressing(seat)
    m.mat('sled_fabric','5d777b',.90,0)
    m.mat('sled_welt','92a4a1',.84,0)
    m.mat('sled_reflector','d3a763',.39,.19)
    m.mat('dry_mat','52685f',.94,0)
    n='relief_transfer_seat'
    for x in (-.265,.265):
        m.tube(n,'steel',(x,-.31,.119),(x,.29,.115),.020,14)
        m.tube(n,'steel',(x,-.22,.119),(x,-.11,.491),.019,14)
        m.tube(n,'steel',(x,.18,.116),(x,.26,.945),.020,14)
        m.tube(n,'rubber',(x,.25,.945),(x,.335,.952),.024,14)
        m.tube(n,'steel',(x,-.196,.509),(x,.215,.509),.018,14)
        m.tube(n,'rubber',(x,-.127,.70),(x,.198,.72),.024,15)
        m.tube(n,'steel',(x,-.143,.686),(x,-.177,.482),.012,10)
        m.tube(n,'steel',(x,-.23,.12),(x,-.368,.136),.011,12)
        m.box(n,'sled_reflector',(x,.269,.77),(.031,.012,.066))
    m.tube(n,'rail',(-.269,.207,.445),(.269,.207,.445),.019,14)
    m.tube(n,'rail',(-.268,-.195,.402),(.268,-.195,.402),.014,12)
    m.box(n,'rubber',(0,-.339,.119),(.378,.190,.034))
    for k in range(8):
        m.box(n,'black',(-.171+.049*k,-.350,.140),(.008,.142,.006))
    # Lift the sewn edge very slightly around the padded seat and seat back.
    for j in range(12):
        x0=-.245+j*.041; x1=x0+.041
        for k in range(10):
            y0=-.184+k*.037; y1=y0+.037
            def sat(x,y):return .499+.010*((x/.25)**2+(y/.19)**2)*.5
            m.quad(n,'sled_fabric',(x0,y0,sat(x0,y0)),(x1,y0,sat(x1,y0)),(x1,y1,sat(x1,y1)),(x0,y1,sat(x0,y1)))
        for k in range(12):
            z=.527+k*.032;zt=z+.032
            def back(x,z):return .186+.081*(z-.527)-.014*cos(pi*x/.489)
            m.quad(n,'sled_fabric',(x0,back(x0,z),z),(x1,back(x1,z),z),(x1,back(x1,zt),zt),(x0,back(x0,zt),zt))
    for y in (-.183,.183):
        m.tube(n,'sled_welt',(-.242,y,.507),(.242,y,.507),.005,10)
    for x in (-.245,.245):
        m.tube(n,'sled_welt',(x,.186,.529),(x,.217,.913),.005,10)
    for axle,radius in [('f',.079),('r',.115)]:
        for sign,label in [(-1,'l'),(1,'r')]:
            w='relief_transfer_'+axle+label
            m.tube(w,'rubber',(-.021,0,0),(.021,0,0),radius,28)
            m.tube(w,'steel',(-.022,0,0),(.022,0,0),radius*.69,24)
            m.tube(w,'rail',(-.029,0,0),(.029,0,0),.043,14)
            # Uneven dull edges and real rotating markers, not wheels sliding with the chassis.
            for j in range(6):
                a=pi*j/3; dy=sin(a)*radius*.48;dz=cos(a)*radius*.48
                m.tube(w,'black',(sign*.024,dy,dz),(sign*.025,dy,dz),.007,8)
    pad='relief_entry_mat'
    m.box(pad,'dry_mat',(3.47,5.944,.008),(1.12,.73,.015))
    for j in range(21):
        m.box(pad,'sled_welt',(3.47,5.605+.033*j,.016),(1.061,.007,.003))
    return m

def end(track):
    return [0,*track[-1][1:]]

def prop_start(p):
    q={k:[end(p[k])] for k in ('visible','transform') if p.get(k)}
    if p.get('morph'):
        q['morph']={k:[end(v)] for k,v in p['morph'].items()}
    return q

def score(previous):
    old=previous['actors']
    def route(name,*keys):
        start=end(old[name]['root'])
        return [start,*keys,[18,*keys[-1][1:]]] if keys[-1][0]<18 else [start,*keys]
    move={
      'denis':route('denis',(1.0,-.067,2.26,152),(3.1,-.28,2.79,155),(6.1,-.37,3.36,134),
        (8.5,-.35,3.68,116),(10.9,.05,4.13,106),(13.65,.53,4.38,111),(16.6,1.28,4.44,126),(18,1.30,4.46,106)),
      'vera':route('vera',(1.75,1.81,1.94,-167),(3.8,1.87,2.39,-170),(6.1,1.88,2.91,-160),
        (8.75,2.10,3.00,-139),(11.1,2.38,3.43,-148),(13.9,2.65,4.15,-164),(16.8,2.61,4.63,156),(18,2.63,4.64,142)),
      'major':route('major',(3.6,-.90,.51,90),(7.2,-1.03,.86,140),(12.2,-1.1,1.24,138),(18,-1.16,1.33,158)),
      'timur':route('timur',(2.2,-.55,2.64,86),(4.1,-.87,3.02,161),(6.9,-.98,3.59,155),
        (9.7,-.48,4.50,124),(13.15,.18,4.83,108),(16.8,.66,4.96,68),(18,.70,4.98,112)),
      'asya':route('asya',(1.7,1.26,3.57,-82),(4.1,1.53,3.72,91),(6.3,1.65,4.07,80),
        (9.2,1.74,4.68,105),(12.4,1.99,5.23,91),(15.9,2.36,5.58,78),(18,2.39,5.60,96)),
      'older':route('older',(1.6,2.45,4.96,-74),(4.3,1.66,4.87,-75),(6.65,.72,4.84,-77),
        (8.4,.51,4.75,-95),(10.2,.39,4.80,105),(12.85,.94,5.03,85),(16.3,1.76,5.83,75),(18,1.80,5.86,82)),
      'archivist':route('archivist',(2.2,1.65,4.45,-85),(5.4,.77,4.36,-91),(7.5,.15,4.28,-123),
        (9.4,.21,4.43,-165),(11.7,.50,4.82,153),(14.6,.99,5.20,138),(18,1.25,5.64,171)),
      'porterc':route('porterc',(2.0,-3.89,6.02,2),(4.35,-3.33,5.28,64),(6.9,-1.94,5.10,74),
        (8.6,-.75,5.11,102),(11.2,-.16,5.05,95),(14.2,.68,5.51,120),(18,1.43,5.51,104)),
      'porterd':route('porterd',(2.2,-3.12,6.12,-6),(4.1,-2.80,5.66,46),(7.4,-1.65,5.57,84),
        (9.6,-.84,5.44,81),(12.3,.01,5.56,116),(15.4,.69,5.89,118),(18,1.19,5.88,97)),
      'porterb':route('porterb',(2.1,1.03,3.12,-61),(5.7,1.07,3.04,132),(8.2,1.43,3.10,140),
        (12.6,1.38,3.35,-74),(18,1.04,3.34,-64)),
      'anton':[(0,-.84,4.38,129),(3.4,-.54,4.28,124),(6.8,-.25,4.09,113),(10.7,.31,3.96,110),
        (14.2,.53,3.93,170),(16.65,.71,3.76,172),(18,.73,3.69,168)]
    }
    px,py,az=chair(0)
    arrive=along(px,py,az,0,.64)
    seat_prog=route('adultb',(1.1,3.28,2.03,-135),(2.62,3.60,2.15,168),
                   (3.82,3.61,2.40,-168),(5.34,*along(px,py,az,0,.057),az))
    push_prog=route('worker',(.35,.03,2.74,177),(1.5,.23,2.53,123),
                    (2.65,1.18,2.39,84),(4.1,2.42,2.36,96),(5.24,3.38,2.01,-120),(6.12,*arrive,az))
    lead_prog=route('adulta',(.45,.87,2.74,-177),(1.63,1.06,2.78,103),
                    (2.92,1.91,2.84,89),(4.75,2.60,3.14,-139),(6.12,*along(px,py,az,.55,-.96),az))
    move['adultb']=[];move['worker']=[];move['adulta']=[]
    for t in TIMES:
        x,y,yaw=chair(t)
        for name,prog,gate,ox,oy in [
            ('adultb',seat_prog,5.34,0,.057),('worker',push_prog,6.12,0,.64),('adulta',lead_prog,6.12,.55,-.96)]:
            if t<gate:
                q=vector(prog,t)
            else:
                q=(*along(x,y,yaw,ox,oy),yaw)
            move[name].append([t,*q])
    # Small, distinctive pauses and glances; do not loop one identical walk on all performers.
    a={}
    for i,(name,track) in enumerate(move.items()):
        prior=old.get(name,{})
        n0=end(prior['neck'])[1:] if prior.get('neck') else (2,-6,0)
        s0=end(prior['spine'])[1:] if prior.get('spine') else (0,0,0)
        n=[(0,*n0),(2.0+i%4*.19,5+(i*3)%11,8-i%9,-1),
           (5.0+(i%3)*.33,4+i%9,-5+2*(i%7),2),(8.25-i%4*.22,10-i%7,10-i%8,1),
           (11.7+i%3*.45,3+i%5,7+i%9,-1),(15.9+i%3*.18,4+i%8,-9+i%7,2),(18,6+i%5,-2,0)]
        s=[(0,*s0),(3.3,3+i%4,-1,1),(6.7,2,-1-i%3,0),(11.7,4,0,1),(15.7,2,2,0),(18,3,0,0)]
        dr=None
        if name=='adultb':
            dr=[(0,0),(3.7,0),(4.16,-.098),(4.68,-.229),(5.34,-.324),(7.3,-.332),(11.7,-.328),(16.4,-.323),(18,-.324)]
            s=[(0,*s0),(3.82,4,0,0),(4.68,23,-2,2),(5.34,11,0,1),(7.15,2,-1,0),(12.2,4,2,0),(18,3,0,0)]
        elif name=='anton':
            dr=[(0,0),(15.8,0),(16.65,-.058),(17.2,-.123),(18,-.137)]
            s=[(0,0,0,0),(14.2,1,1,0),(16.4,9,-3,1),(17.2,20,-2,0),(18,21,-4,2)]
        a[name]=rig(track,n,s,dr)
        prev={k:tuple(v[-1][1:]) for k,v in prior.get('feet',{}).items()} or None
        bake(a[name],DURATION,prev)
    # From the last rise of each heel into the two physical footplates; use the actual previous print.
    for i,(side,keys) in enumerate(a['adultb']['feet'].items()):
        start=4.68+.12*i;x0,y0,z0=at(keys,start)
        seatFoot=[]
        for t in [start,*[t for t in TIMES if t>start]]:
            cx,cy,q=chair(t);xx,yy=along(cx,cy,q,.126 if side=='l' else -.126,-.292)
            f=at([(start,0),(5.55+.1*i,1),(18,1)],t)[0]
            z=.213
            seatFoot.append([t,x0+(xx-x0)*f,y0+(yy-y0)*f,z0+(z-z0)*f+.047*sin(pi*f)])
        a['adultb']['feet'][side]=[k for k in keys if k[0]<start]+seatFoot
    for actor in a.values():
        for side,track in actor['feet'].items():actor['feet'][side]=bounded_linear(track)

    p={k:prop_start(v) for k,v in previous['props'].items()}
    px,py,pa=chair(0); prev_pos=None;dist=0
    wheels={k:[] for k in ('fl','fr','rl','rr')}
    rails={}
    for t in TIMES:
        x,y,yaw=chair(t)
        if prev_pos is not None:dist+=hypot(x-prev_pos[0],y-prev_pos[1])
        prev_pos=(x,y)
        for tag,values in wheels.items():
            r=.079 if tag[0]=='f' else .115;x1,y1=along(x,y,yaw,.265 if tag[1]=='l' else -.265,-.276 if tag[0]=='f' else .235)
            values.append([t,x1,y1,r,-degrees(dist/r),0,yaw])
        for side,s in [('l',1),('r',-1)]:
            xg,yg=along(x,y,yaw,s*.265,.308)
            bn=old['worker'].get('hands',{}).get(side)
            start=bn['keys'][-1][1:] if bn else (0,0,0,0)
            amount=at([(0,start[3]),(.3,start[3]),(1.52,0),(3.9,0),(6.12,1),(16.75,1),(18,.82)],t)[0]
            spot=[xg,yg,.960]
            if t<=1.52:
                spot=[start[0],start[1],start[2]]
            rails.setdefault(('worker',side),[]).append([t,*spot,amount])
            # The passenger rests hands on the outside tops of the arm pads, not under the frame.
            xp,yp=along(x,y,yaw,s*.251,-.051)
            strength=at([(0,0),(3.82,0),(4.68,.74),(5.34,1),(16.75,1),(18,.77)],t)[0]
            rails.setdefault(('adultb',side),[]).append([t,xp,yp,.743,strength])
    for (r,side),track in rails.items():
        hand(a[r],side,track,[(0,.20),(1.52,.04),(5.34,.42),(6.12,.54),(15.8,.55),(18,.29)])
        a[r]['hands'][side]['pad']='palm_locked'
    p['relief_transfer_seat']=tr(*[(t,x,y,0,0,0,yaw) for t in TIMES for x,y,yaw in [chair(t)]])
    for tag,keys in wheels.items():p['relief_transfer_'+tag]=tr(*keys)
    for role,prop in [('older','wool_bundle_a'),('archivist','wool_bundle_b'),('asya','wool_bundle_c')]:
        start=p[prop]['transform'][0];ox,oy,oyaw=old[role]['root'][-1][1:]
        pb=[];grips={k:[] for k in old[role].get('hands',{})}
        for t in TIMES:
            x,y,yaw=vector(move[role],t);d=angle(oyaw,yaw);nx,ny=along(x,y,d,start[1]-ox,start[2]-oy)
            bob=.010*sin(t*4.1)*min(1,t/.5)
            pb.append([t,nx,ny,start[3]+bob,0,0,oyaw+d])
            for side,out in grips.items():
                hx,hy,hz,h=old[role]['hands'][side]['keys'][-1][1:]
                u,v=along(x,y,d,hx-ox,hy-oy);out.append([t,u,v,hz+bob,h])
        p[prop]=tr(*pb)
        for side,g in grips.items():hand(a[role],side,g,[(0,.55),(18,.55)])
    for tag,role,side in [('d','denis','l'),('v','vera','r')]:
        n='shelter_tablet_'+tag; badge='shelter_tab_'+tag; ox,oy,oyaw=old[role]['root'][-1][1:]
        orig=p[n]['transform'][0][1:]; badge0=p[badge]['transform'][0][1:]; h0=old[role]['hands'][side]['keys'][-1][1:]
        tab=[]; rank=[]; fingers=[]
        for t in TIMES:
            x,y,yaw=vector(move[role],t);d=angle(oyaw,yaw)
            dx,dy=along(x,y,d,orig[0]-ox,orig[1]-oy);k=at([(0,0),(2,.009),(5,-.043),(18,-.057)],t)[0]
            tab.append([t,dx,dy,orig[2]+k,0,0,d])
            bx,by=along(x,y,d,badge0[0]-ox,badge0[1]-oy);rank.append([t,bx,by,badge0[2],*badge0[3:5],badge0[5]+d])
            ux,uy=along(x,y,d,h0[0]-ox,h0[1]-oy);fingers.append([t,ux,uy,h0[2]+k,1])
        p[n]=tr(*tab);p[badge]=tr(*rank);hand(a[role],side,fingers,[(0,.55),(18,.46)])
        if tag=='d' and 'd_call_card' in p:
            p['d_call_card']=tr(*[row[:3]+[row[3]+.011,*row[4:]] for row in tab])
            p['d_call_card']['visible']=[[0,1],[1.0,1],[1.16,0],[18,0]]
        if tag=='v' and 'v_private_return' in p:p['v_private_return']['visible']=[[0,0],[18,0]]
    p.update(drizzle(42,DURATION))
    return a,p

FOCUS={
    'd':[(0,1.12,3.60,1.21,23),(1.40,.73,4.38,1.21,24),(3.1,-2.04,5.24,1.32,25),
         (5.1,.60,4.41,1.21,23),(6.4,2.89,2.77,.91,24),(8.3,3.44,3.13,.91,24),
         (11.65,3.47,4.26,1.05,28),(14.9,3.47,5.54,1.08,26),(16.65,2.85,5.58,1.30,23),(18,.74,3.69,.67,25)],
    'v':[(0,3.47,6.45,1.37,23),(1.23,2.91,4.87,1.24,24),(3.7,.02,4.47,1.14,27),
         (5.8,3.41,2.57,.82,25),(8.15,3.51,3.01,.90,23),(10.7,3.66,3.82,.78,27),
         (13.55,3.51,4.94,.97,26),(16.45,3.55,5.79,1.02,26),(18,1.14,3.39,.50,26)]}
def lens(tag,actor,last):
    keys=FOCUS[tag];out=[]
    for t in sorted({r[0] for r in keys}|{i/2 for i in range(37)}):
        if t==0:
            out.append([0,*last[1:]]);continue
        x,y,yaw=at(actor['root'],t);u,v,h,f=at(keys,t);r=max(.001,hypot(u-x,v-y));z=(1.552 if tag=='d' else 1.515)+.009*sin(t*1.72)
        out.append([t,x+.19*(u-x)/r,y+.19*(v-y)/r,z,u,v,h,f])
    return out

def create(root=ROOT):
    root=Path(root);gr={}
    for tag,(role,prev,num) in LABELS.items():
        source=load(root/(V+'clips/ce06s01p'+prev+'.json'))
        a,p=score(source)
        clip=V+'clips/ce06s02p'+num+'.json';detail=V+'e06_transfer_'+tag+'.glb'
        layer(tag).emit(root/detail)
        write(root/clip,dict(version=1,clock='shot',baked=True,duration=DURATION,camera=lens(tag,a[role],source['camera'][-1]),actors=a,props=p))
        gr['E06.S02.P'+num]=dict(set='courtyard',setup='measured',model=V+'e06_shelter.glb',dressing={'model':detail},
                                  cast=[dict(role=r,model=V+MODELS[r]+'.glb') for r in a],clip=clip)
    merge(root,'E06',dict(schema=1,shots=gr),gr)

if __name__=='__main__':create()

