"""Remote call: the caller's ward is real; the other seat sees the existing duty room.
Both viewers hear the original line on the original timeline. No visual route grants
another home, an unavailable performer or the other seat's ward take.
"""
from pathlib import Path
from math import sin,pi,hypot,sqrt,acos,degrees,atan2
from e07_open_corridor import annex
from e10_call_cable import continuous_azimuth
from e10_call_handlers import ROOT,V,hold,spin,weight,rnd,freeze,rv,D,CAM,tr,load,write,MODELS,rig,bake,window,at,install,source_cast,clean,body,OBS,T

WARD=V+'e10_call_ward_outpost.glb'
HQ=V+'e10_competition_hall.glb'
DRESS=V+'e10_call_duty_neutral.glb'
PHONE='call_phone_receiver'
P0=(0,.43,.981)
BASE=(.016,.402,.930)


def build_ward(root):
    w=annex()
    for name in list(w.mesh):
        if name!='ward_threshold_built':del w.mesh[name]
    # The reused room shell is complete behind both fixed viewing axes.
    for surf in w.mesh['ward_threshold_built'].values():
        surf.p=[(x,y+7.70,z) for x,y,z in surf.p]
    for n,c,r,m in [('outpost_enamel','84958a',.67,.11),('outpost_shell','323e41',.58,.22),
                    ('outpost_inset','283134',.61,.12),('outpost_textile','8f987e',.89,.04),
                    ('outpost_lamp','93cfb1',.37,.19),('outpost_warm','dbd9a8',.52,.04)]:
        w.mat(n,c,r,m)
    n='ward_outpost_table'
    w.box(n,'linen_maple',(.00,.38,.883),(1.05,.58,.066))
    w.box(n,'outpost_enamel',(.00,.38,.866),(1.07,.59,.028))
    for x in (-.43,.43):
        for y in (.16,.61):
            w.tube(n,'rail',(x,y,.089),(x,y,.834),.018,14)
            w.tube(n,'rubber',(x-.019,y,.06),(x+.019,y,.06),.053,18)
    # A real stand and layered dial keys, not a screen-filling fake interface.
    n='ward_line_base'
    w.box(n,'outpost_shell',BASE,(.235,.163,.049))
    w.box(n,'outpost_inset',(-.014,.375,.959),(.140,.065,.012))
    for x in (-.039,-.013,.013,.039):
        for y in (.350,.374,.401):w.box(n,'outpost_enamel',(x,y,.965),(.017,.013,.004))
    for x in (-.075,.075):w.box(n,'rubber',(x,.433,.970),(.037,.045,.009))
    w.box('ward_line_pulse','outpost_lamp',(.077,.366,.971),(.020,.014,.006))
    n=PHONE
    w.box(n,'outpost_shell',(0,0,0),(.205,.042,.030))
    for x in (-.091,.091):
        w.box(n,'outpost_shell',(x,.004,-.002),(.053,.054,.041))
        for k in range(5):w.box(n,'outpost_inset',(x-.014+.007*k,.006,-.023),(.002,.026,.004))
    for i in range(16):
        w.tube('call_cable_'+str(i),'rubber',(0,0,0),(0,0,1),.060,8)
    # Outpost side screen is a real translucent clerestory, with sill, mullions and fabric.
    n='ward_outpost_side'
    w.box(n,'greenboard',(-2.39,-1.47,.645),(1.14,.137,1.29))
    w.box(n,'matteglass',(-2.39,-1.47,1.411),(1.11,.087,.266))
    for x in (-2.91,-2.39,-1.86):w.box(n,'outpost_enamel',(x,-1.421,1.422),(.034,.031,.311))
    w.box(n,'outpost_warm',(-2.39,-1.397,1.258),(1.23,.118,.043))
    for i in range(15):
        y=-1.273+.028*sin(i*1.12)
        w.box(n,'outpost_textile',(1.26+i*.047,y,1.179),(.052,.026,1.683-i%2*.01))
    w.tube(n,'rail',(1.13,-1.28,2.027),(2.08,-1.28,2.027),.015,12)
    w.emit(root/WARD)


def seated_caller(who):
    left=who=='vera';sgn=1 if left else -1
    x=.163 if left else -.152
    a=rig([[0,x,-.126,-158 if left else 159],[2.5,x,-.125,-151 if left else 154],
           [6.30,x+.018*sgn,-.118,-148 if left else 147],[8.2,x+.030*sgn,-.096,-154 if left else 151],
           [11.8,x+.041*sgn,-.092,-160 if left else 159],[30,x+.040*sgn,-.090,-156 if left else 155],
           [36.3,x+.028*sgn,-.105,-152 if left else 151],[43.2,x+.008*sgn,-.102,-158 if left else 157],
           [D,x,-.126,-158 if left else 159]],
          [[0,3,-4*sgn,0],[1.40,6,-6*sgn,0],[4.30,9,7*sgn,0],[6.3,6,9*sgn,1],[9.3,12,-7*sgn,0],
           [12,7,-4*sgn,0],[30,7,5*sgn,0],[36.3,4,8*sgn,0],[42.1,10,-4*sgn,0],[D,3,2*sgn,0]],
          [[0,4,0,0],[4,6,2*sgn,0],[8.2,12,2*sgn,1],[9.3,14,2*sgn,1],[11.8,8,2*sgn,0],
           [30,8,1*sgn,0],[36.3,6,3*sgn,0],[42.1,10,2*sgn,1],[D,5,0,0]],
          [[0,-.071],[5.3,-.069],[8.2,-.146],[11.8,-.095],[30,-.089],[36.3,-.085],[42.1,-.123],[D,-.080]])
    bake(a,D)
    return a


def ward_clip(who):
    a=seated_caller(who);left=who=='vera';side='l' if left else 'r'
    hand=[];prop=[];cord={f'call_cable_{i}':[] for i in range(16)}
    for t in T:
        x,y,yaw=at(a['root'],t)
        gx,gy=spin(x,y,yaw,.175 if left else -.175,-.069)
        p=weight([(0,0),(8.2,0),(9.3,.09),(10.5,.57),(12,.95),(12.45,1),(40.5,1),(42.1,.64),(43.2,.115),(43.7,0),(D,0)],t)
        xx,yy,zz=[u+(v-u)*p for u,v in zip(P0,(gx,gy,1.428 if left else 1.479))]
        ry=-3+13*p;rz=5+(-58 if left else 59)*p
        prop.append([t,xx,yy,zz,ry,0,rz])
        hx,hy=spin(xx,yy,rz,-.019,.025)
        w=weight([(0,0),(7.63,0),(8.2,.46),(9.3,1),(43.2,1),(43.7,.78),(44.25,0),(D,0)],t)
        hand.append([t,hx,hy,zz-.004,w])
        ax,ay,az=BASE[0]+.112,BASE[1]+.045,BASE[2]+.025
        bx,by=spin(xx,yy,rz,.108,.004)
        def bent(k):
            return [ax+(bx-ax)*k+.051*sin(pi*k),ay+(by-ay)*k+.054*sin(2*pi*k),az+(zz-.015-az)*k-(.031+.105*p)*sin(pi*k)]
        for i,k in enumerate(cord):
            lo,hi=bent(i/16),bent((i+1)/16)
            dx,dy,dz=[yy-xx for xx,yy in zip(lo,hi)];norm=max(.001,sqrt(dx*dx+dy*dy+dz*dz))
            cord[k].append([t,*lo,degrees(acos(max(-1,min(1,dz/norm)))),0,degrees(atan2(dx,-dy)),norm+.0012])
    hold(a,side,hand,[[0,.03],[8.2,.3],[9.3,.60],[43.2,.58],[43.7,.35],[44.25,.04],[D,.04]])
    props={PHONE:tr(*rnd(prop)),'ward_line_pulse':{'visible':[[0,0],[8,0],[8.10,1],[12.25,1],[40.6,1],[43.85,0],[D,0]]}}
    for name,rows in cord.items():
        props[name]={'transform':rnd(continuous_azimuth(rows)),'visible':[[0,1],[D,1]]}
    if left:
        camera=[[0,.94,1.39,1.61,.20,-.11,1.36,33],[2.65,.907,1.392,1.605,.20,-.088,1.388,34],
                 [6.3,.865,1.381,1.598,.165,-.044,1.325,34],[9.3,.808,1.336,1.576,.125,.061,1.18,32],
                 [12,.815,1.328,1.557,.148,-.023,1.333,34],[30,.775,1.346,1.562,.151,-.017,1.404,35],
                 [36.3,.720,1.36,1.558,.14,-.024,1.390,36],[42.1,.701,1.355,1.549,.10,.060,1.242,34],
                 [D,.699,1.351,1.536,.075,.045,1.226,33]]
    else:
        camera=[[0,-.96,1.35,1.65,-.148,-.111,1.43,35],[2.3,-.945,1.348,1.631,-.176,-.068,1.430,36],
                 [6.3,-.895,1.339,1.615,-.153,-.048,1.375,34],[9.3,-.837,1.304,1.589,-.115,.096,1.25,32],
                 [12,-.815,1.297,1.577,-.141,-.021,1.423,34],[30,-.772,1.358,1.583,-.147,-.028,1.466,35],
                 [36.3,-.723,1.365,1.572,-.129,-.034,1.410,36],[42.1,-.709,1.361,1.561,-.081,.066,1.251,34],
                 [D,-.707,1.355,1.560,-.075,.053,1.219,33]]
    return {who:a},props,camera


def field_cut(pre,tag):
    a,_,_=rv(pre,tag)
    a,p=clean(a,freeze(pre['props']),pre)
    # This speaker is remote. The board remains at its real desk and its
    # receiver is docked throughout; nobody grabs a prop alongside an absent lead.
    for n in ('denis','vera','major'):
        a[n]=body(pre['actors'][n],OBS[n],False,0)
    # Remote callers are still their native seat and can be wounded; nobody can
    # share the missing spot. If the partner is the sole reserve they stay nearby.
    from e10_call_handlers import physical
    early,_,_=physical(pre,tag,'staff','major')
    a['timur']=early['timur']
    real,cast=source_cast(a,'staff','major')
    p[PHONE]=tr((0,*pre['props'][PHONE]['transform'][-1][1:7]),(D,*pre['props'][PHONE]['transform'][-1][1:7]))
    p['call_phone_coil']['visible']=[[0,1],[D,1]]
    p['call_display_glow']={'visible':[[0,0],[8,0],[8.1,1],[42.5,1],[44.5,0]]}
    times=sorted({0,1.5,3.8,6.3,8.2,12,30,36.3,40.5,44.5})
    staging=[]
    for t in times:
        if t==0:
            staging.append([0,*pre['camera'][-1][1:]])
            continue
        x,y,z=[4.81,5.02,1.575] if tag=='d' else [5.10,5.08,1.555]
        k=weight([(0,0),(5,0),(12,1),(30,1),(41,0),(D,0)],t)
        staging.append([t,x+.018*k,y+.025*k,z,4.87,5.37,1.105+.030*k,30+2*k])
    return real,p,rnd(staging),cast


def create(root=ROOT,activate=False):
    root=Path(root);gr={};sets=load(root/'art/units/E10.json')['shots'];build_ward(root)
    for who in ('denis','vera'):
        key=f'room/remote/{who}/{who}';label=key.replace('/','_')
        for seat,tag,n1,n2 in [('denis','d',1,5),('vera','v',2,6)]:
            if seat==who:
                actors,props,cam=ward_clip(who)
                cast=[dict(role=who,model=V+MODELS[who]+'.glb')]
                row=dict(set='reading_hall',setup='measured',model=WARD,cast=cast)
            else:
                prev=sets[f'E10.S03.P0{n2}'];p=load(root/prev['clip']);actors,props,cam,cast=field_cut(p,tag)
                row=dict(set='contest_hall',setup='measured',model=HQ,dressing={'model':DRESS},cast=cast)
            for n,b,e in ((n1,0,12),(n2,30,44.5)):
                clip=V+f'clips/e10_call_{label}_{n:02}.json'
                write(root/clip,dict(version=1,clock='shot',baked=True,duration=e-b,camera=window(cam,b,e),
                                    actors=window(actors,b,e),props=window(props,b,e)))
                gr.setdefault(f'E10.S04.P{n:02}',{})[key]={**row,'clip':clip}
    if activate:install(root,gr)
    return gr


if __name__=='__main__':
    import sys
    create(activate='--activate' in sys.argv)
