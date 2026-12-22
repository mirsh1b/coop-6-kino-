"""Remote/office endings of E10.S07: voices and absent seats reflect the save."""
from pathlib import Path
from math import cos, sin, pi, radians
from e02_street_reels import MODELS, hand, tr, write
from e04_balance import bake
from e04_reels import at
from e06_relief_walk import bounded_linear
from e10_printer_return import ROOT,V,PAPER,LOCK,TIMES,actors,h,layer,pose,register
from e10_printer_tray import ROOM,tray
from e10_printer_variants import leaf_props,stage_loss


def resting_leaf(t):
    # In a remote-only room the driven rollers stop at the very same half-tray pause.
    # No invisible performer lifts the sheet.
    return pose(min(4.35,t))


def headset(w,node,x,colour):
    w.mat(node+'_case',colour,.53,.20)
    w.mat(node+'_pad','313c3b',.86,.02)
    w.mat(node+'_active','62a4aa',.33,.16)
    def pt(i):
        t=i*pi/16
        return (x+.090*cos(t),1.710,.900+.088*sin(t))
    # Headband straddles the crest of the backrest; pads rest on the two sides.
    for i in range(16):
        w.tube(node,node+'_case',pt(i),pt(i+1),.012,8)
    for dx in (-.087,.087):
        w.tube(node,node+'_pad',(x+dx,1.688,.902),(x+dx,1.736,.902),.028,14)
    # A pulse travels on a small actual diode immediately adjacent to the band.
    w.box(node+'_led',node+'_active',(x-.086,1.680,.915),(.017,.010,.009))


def terminal(w,name,colour,folder=False):
    w.mat(name+'_case',colour,.57,.11)
    w.mat(name+'_glass','2c4144',.21,.23)
    w.mat(name+'_ink','91cac4',.36,.1)
    w.mat(name+'_trim','81918b',.48,.20)
    w.box(name,name+'_case',(0,0,0),(.080,.151,.016))
    w.box(name,name+'_trim',(0,0,.009),(.076,.147,.002))
    w.box(name,name+'_glass',(0,.008,.0105),(.068,.110,.0018))
    w.box(name,name+'_case',(0,-.059,.010),(.048,.014,.002))
    for k in range(13):
        peak=(.006,.011,.021,.015,.025,.018,.009,.023,.013,.018,.025,.012,.008)[k]
        x=(k-6)*.0042
        w.box(name,name+'_ink',(x,.013,.012),(.0018,peak,.0008))
    if folder:
        w.mat('return_folder_cloth','363b51',.88)
        w.mat('return_folder_paper','afa999',.79)
        w.box(name,'return_folder_cloth',(0,-.014,-.027),(.242,.303,.010))
        w.box(name,'return_folder_paper',(0,-.014,-.019),(.224,.286,.008))


def set_hold(rig,side,keys,grip):
    hand(rig,side,keys,grip);rig['hands'][side]['pad']='palm_locked'


def phone_position(z, p0, p1, settle=(5.0,12.5)):
    for t in TIMES:
        w=h(t,*settle)
        p=[x+(y-x)*w for x,y in zip(p0,p1)]
        yield t,p[0],p[1],p[2]+z*sin(pi*w),p[3]


def attach_phone(props,rig,name,side,positions,arm,weights,grip):
    props[name]=tr(*positions)
    track=[]
    a,b,c=arm
    for t,x,y,z,rx in positions:
        q=radians(rx)
        track.append([t,x+a,y+b*cos(q)-c*sin(q),z+b*sin(q)+c*cos(q),at(weights,t)[0]])
    set_hold(rig,side,track,grip)


def stage_hospital(kind):
    if kind=='HH':
        pp=leaf_props(resting_leaf)
        pp['return_headset_d_led']={'visible':[[0,0],[1.45,0],[1.46,1],[2.98,1],[2.99,0],[20,0]]}
        pp['return_headset_v_led']={'visible':[[0,0],[13.2,0],[13.35,1],[13.72,1],[13.85,0],[20,0]]}
        return {},pp
    if kind=='HD':
        solo,props=stage_loss('D')
        vera=solo['vera']
        # The left-seat line stays with the on-duty partner, not a reskinned
        # substitute. Right hand executes the original printer release.
        phone=list(phone_position(.066,(-1.065,.666,1.120,45),(-1.041,.748,1.174,36),(3.1,14.4)))
        attach_phone(props,vera,'return_hospital_phone_d','l',phone,(.036,0,-.010),[[0,1],[20,1]],[[0,.40],[20,.36]])
        return solo,props
    if kind=='HV':
        denis=actors()['denis'];props=leaf_props(resting_leaf)
        # Keep the original lip release. Withdraw that hand afterwards: the
        # office partner brings the folder and remote receiver to the right seat.
        keys=denis['hands']['l']['keys']
        for k in keys:k[-1]*=1-h(k[0],.14,.28)
        denis['root']=[[0,-1.80,1.02,16],[.27,-1.795,1.02,16],[2.4,-1.78,1.035,25],[4.3,-1.59,1.073,38],[6.4,-1.365,1.097,54],[9.1,-.994,1.095,62],[11,-.639,1.102,59],[13,-.30,1.23,39],[14.4,-.199,1.50,-30],[15.2,-.18,1.73,-70],[17,-.163,1.749,-73],[20,-.177,1.748,-73]]
        denis['neck']=[[0,21,0,0],[1.4,11,-8,0],[3.3,9,-14,0],[6.4,13,-4,0],[9.1,14,7,0],[13.2,22,10,1],[15.9,13,7,1],[20,9,3,0]]
        denis['spine']=[[0,20,3,0],[1.4,12,4,0],[4.4,10,2,0],[6.4,6,-1,0],[9.1,9,2,0],[13.2,22,2,0],[15.9,19,4,0],[20,12,1,0]]
        denis['drop']=[[0,-.142],[1.4,-.085],[4.3,-.03],[6.4,-.045],[10.6,-.04],[13.9,-.085],[15.3,-.09],[20,-.03]]
        bake(denis,20)
        denis['feet']={k:bounded_linear(v)for k,v in denis['feet'].items()}
        # Coordinate a true physical telephone folder with the support hand;
        # it is docked on the catch of the right-hand chair, never floating.
        path=[[0,-1.57,.733,1.158,44],[1.4,-1.569,.746,1.176,46],[3,-1.552,.760,1.162,43],
              [6,-1.245,.782,1.201,42],[9,-.805,.842,1.183,39],[11,-.557,.923,1.144,37],
              [13,-.371,1.158,1.106,33],[14.4,-.463,1.447,1.054,20],
              [15.2,-.570,1.657,.943,0],[20,-.570,1.657,.943,0]]
        attrs=[[t,*at(path,t)]for t in TIMES]
        attach_phone(props,denis,'return_hospital_phone_v','r',attrs,(.055,0,-.024),
                     [[0,1],[15.2,1],[15.6,0],[20,0]],[[0,.29],[15.2,.25],[15.6,.01],[20,.01]])
        return {'denis':denis},props
    raise ValueError('not a remote print')


def create(root=ROOT):
    root=Path(root);rows={}
    for kind in ('HH','HD','HV'):
        cast,props=stage_hospital(kind)
        clip=V+f'clips/e10_final_printer_{kind.lower()}.json'
        write(root/clip,dict(version=1,clock='shot',baked=True,duration=20,camera=[[0,*LOCK],[20,*LOCK]],actors=cast,props=props))
        for e in PAPER:
            w=layer(e);tray(w)
            if kind=='HH':
                headset(w,'return_headset_d',-1.28,'58777a')
                headset(w,'return_headset_v',-.47,'6b5b54')
            if kind=='HD':terminal(w,'return_hospital_phone_d','435a5d')
            if kind=='HV':
                terminal(w,'return_hospital_phone_v','526174',True)
                w.mat('empty_chair_support','425552',.67,.16)
                n='return_chair_dock'
                for x in (-.659,-.493):
                    w.tube(n,'empty_chair_support',(x,1.701,.858),(x,1.68,.908),.012,8)
                w.box(n,'empty_chair_support',(-.570,1.657,.904),(.254,.314,.014))
            mod=V+f'e10_return_printer_{kind.lower()}{e.lower()}.glb';w.emit(root/mod)
            # Empty acting cast is legal only for an explicitly measured object insert.
            rows['E10.PR.'+kind+e]=dict(set='office',setup='measured' if kind=='HH' else 'return-printer',model=ROOM,
                    cast=[dict(role=r,model=V+MODELS[r]+'.glb') for r in cast],dressing={'model':mod},clip=clip)
    register(root,rows)


if __name__=='__main__':create()
