"""Independent authored relationship variants in the same fixed 20-second office framing."""
from math import cos, sin, pi, radians
from pathlib import Path
from e02_street_reels import MODELS, hand, tr, write
from e04_balance import bake
from e04_reels import at
from e06_relief_walk import bounded_linear
from e10_printer_return import ROOT,V,LOCK,TIMES,PAPER,actors,h,layer,pose,register,C,S
from e10_printer_variants import LIP,leaf_props,mug
from e10_printer_tray import ROOM,tray


def keyed(rig,arm,rows,grips):
    hand(rig,arm,rows,grips);rig['hands'][arm]['pad']='palm_locked'


def dwell(t,from_s,to_s,done_s):
    return at([[0,0],[from_s,0],[from_s+.5,1],[to_s,1],[done_s,0],[20,0]],t)[0]


def plant_early(d):
    # Keep the story's same contact and release edge; no invisible hand after the cue.
    for row in d['hands']['l']['keys']:
        row[-1]*=1-h(row[0],.14,.28)


def unchanged_leaf(t):return pose(min(t,4.35))


def shift_pose(c, root, neck, spine, drop):
    if root:c['root']=root
    if neck:c['neck']=neck
    if spine:c['spine']=spine
    if drop:c['drop']=drop
    if root or drop:
        bake(c,20)
        c['feet']={k:bounded_linear(v)for k,v in c['feet'].items()}


def staged_friends():
    cast=actors();d,v=cast['denis'],cast['vera'];plant_early(d);v.pop('hands',None)
    shift_pose(d,
               [[0,-1.80,1.02,16],[.27,-1.795,1.02,16],[2.5,-1.78,1.032,22],[4.7,-1.747,1.028,31],
                [7.6,-1.684,1.047,45],[8.65,-1.682,1.050,47],[11.3,-1.748,1.102,46],[15.4,-1.777,1.141,51],[20,-1.78,1.15,51]],
               [[0,21,0,0],[1.40,13,9,0],[4.3,9,14,0],[7.2,12,10,1],[8.40,12,6,0],[11.3,4,19,1],[16,5,12,0],[20,5,12,0]],
               [[0,20,3,0],[.4,15,2,0],[5.3,12,5,0],[7.6,15,5,1],[9.2,10,3,1],[12,7,2,0],[20,5,1,0]],
               [[0,-.142],[.4,-.14],[1.4,-.095],[4.5,-.106],[7.3,-.155],[8.55,-.149],[10,-.063],[15,-.045],[20,-.041]])
    shift_pose(v,
               [[0,-.52,1.04,-43],[2.7,-.58,1.065,-47],[4.6,-.72,1.072,-60],[6.9,-.972,1.07,-65],[8.1,-.988,1.069,-69],
                [9.5,-.972,1.064,-69],[11.4,-.933,1.065,-71],[15,-.916,1.102,-67],[20,-.911,1.108,-66]],
               [[0,4,0,0],[2.6,12,-2,0],[5.4,15,-9,0],[7.4,11,-4,0],[8.6,5,-12,1],[11.4,15,-2,0],[16,6,-14,0],[20,6,-9,0]],
               [[0,8,-2,0],[4.6,11,-2,0],[6.9,17,-4,0],[8.6,14,-4,1],[10.4,13,-2,1],[14.5,9,-2,0],[20,7,-1,0]],
               [[0,-.020],[4.35,-.061],[6.9,-.151],[8.6,-.148],[9.9,-.130],[11.6,-.125],[14.5,-.041],[20,-.035]])
    props=leaf_props(unchanged_leaf);cup=[];right=[];left=[]
    path=[[0,-1.623,.731,.900],[2.4,-1.588,.722,.921],[5.3,-1.49,.750,1.003],
          [7.45,-1.368,.768,1.055],[8.62,-1.324,.772,1.050],
          [10.26,-1.159,.771,.970],[11.75,-1.096,.747,.803],[20,-1.096,.747,.803]]
    for t in TIMES:
        x,y,z=at(path,t);cup.append([t,x,y,z])
        right.append([t,x+.063,y,z+.049,1-h(t,8.62,9.3)])
        left.append([t,x-.034,y,z+.043,h(t,6.85,7.60)*(1-h(t,11.75,12.25))])
    keyed(d,'r',right,[[0,.54],[8.62,.49],[9.3,.04],[20,.04]])
    keyed(v,'l',left,[[0,.02],[7.6,.37],[11.75,.39],[12.25,.04],[20,.04]])
    props['return_blue_cup']=tr(*cup)
    return cast,props


def staged_distant():
    cast=actors();d,v=cast['denis'],cast['vera'];plant_early(d);v.pop('hands',None)
    shift_pose(d,[[0,-1.80,1.02,16],[.27,-1.795,1.02,16],[1.4,-1.785,1.04,15],[3.3,-1.821,1.075,7],[6.5,-1.875,1.145,-9],[11.3,-1.907,1.176,-19],[16,-1.912,1.176,-20],[20,-1.910,1.174,-22]],
               [[0,21,0,0],[1.40,9,2,0],[3.3,14,4,0],[6.7,5,-17,-1],[10.6,3,-23,0],[17,7,-18,0],[20,8,-17,0]],
               [[0,20,3,0],[1.4,9,0,1],[3.9,12,-4,-1],[7.5,4,-7,-2],[13,3,-8,0],[20,3,-7,0]],
               [[0,-.142],[.4,-.14],[1.4,-.095],[5.5,-.066],[8.0,-.019],[20,-.013]])
    shift_pose(v,[[0,-.52,1.04,-43],[2.4,-.514,1.06,-45],[5.0,-.474,1.101,-36],[8.4,-.435,1.135,-25],[13,-.39,1.168,-20],[20,-.378,1.175,-18]],
               [[0,5,0,0],[2.7,9,-10,0],[5.0,12,7,0],[8.4,6,16,1],[13,7,21,0],[20,6,25,0]],
               [[0,8,-2,0],[2.7,11,0,0],[5.0,15,3,0],[8.4,6,7,1],[13,5,9,0],[20,5,8,0]],
               [[0,-.02],[4.0,-.057],[7.0,-.021],[11.0,-.041],[20,-.025]])
    return cast,leaf_props(unchanged_leaf)


BOOK=(-1.343,.767,.827)


def record_leaf(t):
    x,y,z,_=unchanged_leaf(t)
    lift=h(t,7.72,11.1);down=h(t,11.25,14.4)
    bx,by,bz=BOOK
    x+=.147*lift;y+=.209*lift;z+=.195*lift
    return (x+(bx-x)*down,y+(by-y)*down,z+(.846-z)*down,19*lift*(1-down))


def contact_leaf(t,x,y,z):
    a,b,p,tilt=record_leaf(t);q=radians(tilt);u=x*C-y*S;v=x*S+y*C
    return (a+u,b+v*cos(q)-z*sin(q),p+v*sin(q)+z*cos(q))


def staged_record():
    cast=actors();d,v=cast['denis'],cast['vera']
    props=leaf_props(record_leaf);kl=[];rv=[]
    book_frames=[];stamp_frames=[];book_hand=[];stamp_hand=[]
    book_path=[[0,-.932,.699,1.055],[3,-.923,.699,1.058],[6.4,-1.004,.692,1.080],
               [9.5,-1.174,.724,1.001],[11.5,-1.267,.745,.905],[13.2,*BOOK],[20,*BOOK]]
    stamp_path=[[0,-1.038,.917,.814],[13,-1.038,.917,.814],[14.1,-1.032,.897,.893],
                [15.2,-1.181,.816,.941],[15.8,-1.267,.794,.848],[16.27,-1.267,.794,.848],
                [17,-1.162,.890,.941],[18.6,-1.035,.909,.814],[20,-1.035,.909,.814]]
    d['drop']=[[0,-.142],[.4,-.14],[1.4,-.095],[4.35,-.125],[6.8,-.165],[7.72,-.177],[8.9,-.148],[11.38,-.085],[13.4,-.19],[14.4,-.215],[15.4,-.171],[20,-.023]]
    v['drop']=[[0,-.02],[5.3,-.056],[7.2,-.091],[10.4,-.160],[12.6,-.212],[13.2,-.213],[14.9,-.176],[16,-.205],[18,-.143],[20,-.04]]
    for t in TIMES:
        e=h(t,.28,4.1);q=contact_leaf(t,-.005,-.132,.005);g=[a+(b-a)*e for a,b in zip(LIP,q)]
        kl.append([t,*g,at([[0,1],[.12,1],[.27,0],[3.3,0],[6.6,.89],[7.24,1],[14.4,1],[14.8,0],[20,0]],t)[0]])
        bx,by,bz=at(book_path,t);book_frames.append([t,bx,by,bz])
        book_hand.append([t,bx+.086,by+.028,bz,1-h(t,13.2,13.68)])
        x,y,z=at(stamp_path,t);stamp_frames.append([t,x,y,z])
        stamp_hand.append([t,x,y,z+.090,dwell(t,12.8,18.6,19.1)])
    keyed(d,'l',kl,[[0,.25],[7.24,.25],[14.4,.25],[14.8,.0],[20,.0]])
    keyed(v,'r',book_hand,[[0,.4],[13.2,.36],[13.68,.04],[20,.04]])
    keyed(v,'l',stamp_hand,[[0,.03],[13.3,.61],[18.6,.58],[19.1,.04],[20,.04]])
    props['return_case_ledger']=tr(*book_frames)
    props['return_work_stamp']=tr(*stamp_frames)
    props['return_work_date']={'visible':[[0,0],[16.0,0],[16.04,1],[20,1]]}
    return cast,props


def stamp_set(w):
    w.mat('record_book_board','49475b',.86)
    w.mat('record_book_leaf','aea78c',.91)
    w.mat('record_stamp_wood','635039',.56)
    w.mat('record_stamp_rubber','38383c',.81)
    w.mat('record_stamp_ink','734e4a',.91)
    n='return_case_ledger'
    w.box(n,'record_book_board',(0,0,-.013),(.345,.339,.007))
    w.box(n,'record_book_leaf',(0,0,.001),(.327,.322,.022))
    w.box(n,'record_book_board',(0,0,.013),(.345,.339,.006))
    n='return_work_stamp'
    w.box(n,'record_stamp_rubber',(0,0,.007),(.072,.048,.014))
    w.box(n,'record_stamp_wood',(0,0,.022),(.08,.053,.019))
    w.tube(n,'record_stamp_wood',(0,0,.030),(0,0,.061),.018,16)
    w.tube(n,'record_stamp_wood',(0,0,.061),(0,0,.103),.029,16,r2=.024)
    # It is a receiving stamp, not a narrated text overlay.
    n='return_work_date'
    x,y,z=-1.267,.794,.848
    w.box(n,'record_stamp_ink',(x,y-.016,z),(.066,.0015,.0006))
    w.box(n,'record_stamp_ink',(x,y+.016,z),(.066,.0015,.0006))
    for k,i in enumerate((.016,.005,.009,.013,.004,.012,.008,.012)):
        w.box(n,'record_stamp_ink',(x+(k-4)*.006,y,z),(.003,i,.0008))


def create(root=ROOT):
    root=Path(root);rows={}
    for kind,func,dress in [('F',staged_friends,mug),('X',staged_distant,None),('P',staged_record,stamp_set)]:
        cast,props=func()
        clip=V+f'clips/e10_final_printer_{kind.lower()}.json'
        write(root/clip,dict(version=1,clock='shot',baked=True,duration=20,camera=[[0,*LOCK],[20,*LOCK]],actors=cast,props=props))
        for e in PAPER:
            w=layer(e);tray(w)
            if dress:dress(w)
            mod=V+f'e10_return_printer_{kind.lower()}{e.lower()}.glb';w.emit(root/mod)
            rows['E10.PR.'+kind+e]=dict(set='office',setup='return-printer',model=ROOM,
                    cast=[dict(role=r,model=V+MODELS[r]+'.glb') for r in cast],dressing={'model':mod},clip=clip)
    register(root,rows)


if __name__=='__main__':create()
