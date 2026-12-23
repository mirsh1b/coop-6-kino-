"""E02.S03. Two seats share a street departure and one continuous receiving-square take.
Authoring coordinates are Blender metres. The new location starts with a cut to the
same vehicle, load, riders and wheel orientation in its own local coordinate frame.
"""
import math
from pathlib import Path
from e02_street_reels import direct_free_arms, ROOT, MODELS, load, rows, rig, tr, hand, write
from e04_balance import bake, vector
from e04_reels import at, window
from merge_unit import write as merge_unit

V = 'assets/visual/'
SEATS = ('denis', 'vera')
RIDERS = ('portera', 'porterc', 'porterd')
WHEELS = tuple('street_hub_' + suffix for suffix in ('lf','lr','rf','rr'))
BED = ('truck', 'street_driver', 'street_cover')
BASE = {'chair':(-1.85,3.72,.43),'trolley':(-2.75,1.06,0)}
LIMIT = 48


def tail(row, channel):
    return row[channel][-1][1:]


def anchor(actor, side, keys, grip):
    hand(actor, side, rows(*keys), rows(*grip))


def turn(x, y, angle):
    cs, ss = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    return cs*x-ss*y, ss*x+cs*y


def xyz(name, row):
    return [v+b for v,b in zip(row[:3],BASE.get(name,(0,0,0)))]


def transform_at(name, points, pivot=None):
    """Absolute XYZ authoring, offsets in the shipped clip."""
    base = pivot if pivot is not None else BASE.get(name, (0,0,0))
    return tr(*[(t,x-base[0],y-base[1],z-base[2],*rot) for t,x,y,z,*rot in points])


def rider(clip, name, motion, lane):
    old=clip['actors'][name]
    root=tail(old,'root')
    # Loaded bed rails are only waist-high. Plant both shoes as before, but let
    # the pelvis settle toward the rail, otherwise a straight-legged passenger
    # gestures 25–40cm above the metal. The initial pose is the previous cut.
    lean,depth={'portera':(.13,-.34),'porterc':(-.18,-.43),'porterd':(.12,-.29)}[name]
    settle=rows((0,0),(.33,.73),(.85,1),(19,1))
    def key(t):
        dx, dz = at(motion,t)
        return dx, lane, dz
    times = sorted({q[0] for q in motion}|{i/8 for i in range(153)})
    a = rig([(t,root[0]+key(t)[0],root[1]+lean*at(settle,t)[0],root[2]) for t in sorted({q[0] for q in motion}|{q[0] for q in settle})],
            [(0,*tail(old,'neck')),(3.2,0,-13,1),(8.6,4,8,-2),
             (13.7,1,7,0),(16.4,6,-6,1),(19,1,-7,0)],
            [(0,*tail(old,'spine')),(3.4,3,-2,0),(9.0,1,-1,0),
             (15,-4,1,0),(17.4,0,0,0),(19,0,0,0)])
    a['drop']=[[t,depth*u] for t,u in settle];a['elevation']=[[t,.728+key(t)[2]] for t in times]
    a['feet']={s:[[t,f[-1][1]+key(t)[0],f[-1][2],f[-1][3]+key(t)[2]] for t in times] for s,f in old['feet'].items()}
    for side, h in old['hands'].items():
        x,y,z,w=tail(h,'keys')
        anchor(a,side,[(t,x+key(t)[0],y,z+key(t)[2],w) for t in times],
               [(0,h['grip'][-1][-1]),(3.2,.53),(14.6,.59),(17.8,.34),(19,.34)])
    return a


def street(old):
    motion=rows((0,0,0),(1.6,0,0),(3.1,.36,.008),(6.1,1.90,0),(10.2,3.67,.008),
                (13.8,4.87,0),(15.9,5.21,-.006),(16.5,5.23,.004),(17.2,5.24,0),(19,5.24,0))
    p={k:window({k:v},old['duration'],old['duration'])[k] for k,v in old['props'].items()}
    for name in (*BED,*WHEELS,'chair','trolley'):
        x,y,z,rx,ry,rz,_=tail(old['props'][name],'transform')
        p[name]=tr(*[(t,x+dx,y,z+dz,rx,ry+(math.degrees(dx/.366) if name in WHEELS else 0),rz)
                     for t,dx,dz in motion])
    a={r:rider(old,r,motion,0) for r in RIDERS}
    marks={
        'denis':[(3.0,.90,1.12,-67),(7.7,.98,.92,52),(12.3,1.61,1.03,85),(16.5,2.38,1.34,77),(19,2.50,1.39,75)],
        'vera':[(2.8,.48,-.59,-60),(5.6,-.01,-.87,-72),(8.0,-.58,-.88,-83),(10.4,-1.03,-.68,-124),(13.4,-1.44,.15,144),(16.8,-1.25,.78,91),(19,-.84,.93,76)],
        'asya':[(2.,-1.22,-.11,14),(6.2,-1.45,.29,146),(9.3,-1.52,.83,123),(13.3,-1.12,1.19,90),(16.9,-.38,1.30,79),(19,-.10,1.37,80)],
        'timur':[(2.4,-.17,.23,-42),(5.3,-.24,.47,-17),(9.5,.04,.77,69),(14,.78,.85,82),(17.3,1.19,.86,84),(19,1.52,.90,81)],
        'porterb':[(4.6,.57,3.18,89),(11.3,1.59,3.33,91),(17.5,2.44,3.35,87),(19,2.52,3.36,88)],
        'portere':[(5.3,5.58,2.91,81),(10.8,6.42,2.98,85),(16.6,7.35,3.10,78),(19,7.58,3.08,84)]}
    for i,(r,route) in enumerate(marks.items()):
        prior=old['actors'][r];previous={k:f[-1][1:] for k,f in prior['feet'].items()}
        body=rig([(0,*tail(prior,'root')),*route],
                 [(0,*tail(prior,'neck')),(2.3+i*.16,3+i%3,-6+i*2,0),(6.5+i*.3,9+i*2,12-i*3,-1),
                  (11.4+i*.23,-1,-9+i*3,2),(15.2+i*.2,7,5-i,0),(19,2,7-i,0)],
                 [(0,*prior.get('spine',[[0,0,0,0]])[-1][1:]),(4.5,3,-2,0),(11.2,2,3,1),(19,0,0,0)])
        bake(body,19,previous);a[r]=body
    # Keep the actual portable receiver in the left hand while crossing the street.
    old_dev=tail(old['props']['street_reader'],'transform')
    device=[];hw=[];last=old_dev[5]
    for j in range(153):
        t=j/8
        x,y,az=vector(a['denis']['root'],t)
        xx,yy=turn(.105,-.313,az);dx=x+xx;dy=y+yy
        z=at([[0,1.03],[2.5,1.17],[5.4,1.20],[9.2,1.08],[14.5,1.14],[19,1.02]],t)[0]
        rz=last+((az-25-last+180)%360-180);last=rz
        device.append([t,dx,dy,z,-51,0,rz]);c=math.cos(math.radians(-51));s=math.sin(math.radians(-51))
        xx,yy=turn(.062,.015*c+.044*s,rz);hw.append([t,dx+xx,dy+yy,z+.015*s-.044*c,1])
    p['street_reader']=tr(*device);anchor(a['denis'],'l',hw,[(0,.4),(8,.37),(15,.43),(19,.36)])
    # Cargo was not the roadside rain screen. Cloth belongs on the chair arm;
    # all of these are siblings in the GLB and therefore move in the same frame.
    wrapped=[]
    for q in p['chair']['transform']:
        t=q[0];xc,yc,zc=xyz('chair',q[1:]);xx,yy=turn(-.385,.012,q[6]);wrapped.append((t,xc+xx,yc+yy,zc+.696,0,0,q[6]))
    p['sq_wrap']=tr(*wrapped);p['sq_buckle']=tr(*[(t,x-.026,y+.042,z+.037,16,0,rz) for t,x,y,z,_,__,rz in wrapped])
    p['street_red_echo']={'visible':rows((0,0),(.72,0),(1.00,1),(4.32,1),(5.2,0),(19,0))}
    return a,p



def square(prior_actors,prior):
    # The truck stops at a second door. Use the same bed attachment offsets,
    # wheel angle and three people; only the origin of the new set changes.
    props={}; actors={}
    bank=1.04
    truck=tail(prior['truck'],'transform')
    for n in (*BED,*WHEELS):
        q=tail(prior[n],'transform')
        props[n]=tr((0,bank,0,0,*q[3:6]),(29,bank,0,0,*q[3:6]))
    init={n:xyz(n,tail(prior[n],'transform')) for n in ('chair','trolley')}
    oldbed=(2.85+truck[0],2.05+truck[1])
    rel=(init['trolley'][0]-oldbed[0],init['trolley'][1]-oldbed[1])
    start=(2.85+bank+rel[0],2.05+rel[1])
    # Ride the bed, roll straight back onto the raised lift, descend while
    # supported, then clear the passage along the floor; never cut through bed.
    cargo=rows((0,*start,.728),(1.0,*start,.728),(3.1,2.38,1.98,.728),
               (3.9,1.87,1.87,.728),(4.2,1.87,1.87,.728),(5.85,1.87,1.87,.155),
               (9.5,1.87,1.87,.155),(10.7,1.87,1.87,.041),(12,1.87,1.87,.041),
               (13,1.87,1.87,.041),(15.1,1.39,1.94,.041),(16.4,.91,2.12,.011),
               (19.8,.74,2.34,0),(22.9,.76,2.80,0),(24,.77,2.85,0),(29,.77,2.85,0))
    cartangle=tail(prior['trolley'],'transform')[5]
    chairangle=tail(prior['chair'],'transform')[5]
    # At the lift the chair is turned on top of the cart so its near arm
    # faces downstage and the small tape can land in the prescribed close-up.
    chair_yaw=rows((0,chairangle),(2.8,chairangle),(4.9,-80),(5.6,-93),(9.5,-93),(13,-93),(19.8,-93),(24,-91),(29,-91))
    # Rotate via the projecting handtruck grip, not a spin on the spot.
    cart_yaw=rows((0,cartangle),(13,cartangle),(15.1,cartangle),(19.8,cartangle+24),(22.9,cartangle+70),(24,cartangle+78),(29,cartangle+78))
    times=sorted({*range(30),*[q[0] for seq in (cargo,chair_yaw,cart_yaw) for q in seq],*[i/8 for i in range(233)]})
    chair=[];cart=[];wrap=[];buckle=[];tape=[];handle=[]
    for t in times:
        x,y,z=at(cargo,t); yw=at(chair_yaw,t)[0]; cw=at(cart_yaw,t)[0]
        ch=(x+init['chair'][0]-init['trolley'][0],y+init['chair'][1]-init['trolley'][1],z+init['chair'][2]-init['trolley'][2])
        chair.append((t,*ch,0,0,yw));cart.append((t,x,y,z,0,0,cw))
        # A directional strip is stuck to the actual cloth, not the air.
        ox,oy=turn(-.385,.012,yw);wx,wy,wz=ch[0]+ox,ch[1]+oy,ch[2]+.696
        wrap.append((t,wx,wy,wz,0,0,yw))
        bx,by=turn(-.026,.042,yw);swivel=at([[0,16],[4.9,16],[6.1,36],[7.3,96],[8.6,110],[9.4,105],[29,105]],t)[0]
        buckle.append((t,wx+bx,wy+by,wz+.037,16,0,yw+swivel-16))
        ax,ay=turn(.035,-.054,yw);tape.append((t,wx+ax,wy+ay,wz+.014,0,0,yw))
        hx,hy=turn(0,.46,cw);handle.append([t,x+hx,y+hy,z+.85])
    props['chair']=transform_at('chair',chair);props['trolley']=transform_at('trolley',cart)
    for n,vals in [('sq_wrap',wrap),('sq_buckle',buckle),('sq_arrow',tape)]:props[n]=tr(*vals)
    props['sq_lift']=tr(*[(t,0,0,at(cargo,min(13,t))[2]-.728) for t in times])
    # The door opens toward the outside with the two hands already clear;
    # all square viewpoints see a single closing motion.
    props['sq_hatch']=tr((0,0,0,0,0,0,-75),(10.3,0,0,0,0,0,-75),(11.3,0,0,0,0,0,-49),
                         (12.0,0,0,0,0,0,-5),(12.16,0,0,0,0,0,2),(12.39,0,0,0),(29,0,0,0))
    # This sign stayed behind at the puddle; it is independently grouped in the common GLB.
    props['fallen']={'visible':[[0,0],[29,0]]}
    routes={
      'denis':[(0,.88,1.29,105),(3,.99,1.43,138),(5.9,1.29,1.57,136),(8.3,1.32,1.60,136),(10.4,1.19,1.53,100),(13,1.03,1.61,71),(15.6,1.05,1.68,49),(18.1,1.06,1.68,37),(21.2,1.07,1.70,21),(24.4,1.11,1.74,30),(29,1.14,1.77,27)],
      'vera':[(0,-.52,1.10,143),(3,.02,1.35,179),(7,.53,1.43,167),(9,.66,1.42,154),(13,1.73,1.13,112),(16,2.16,1.48,130),(19.8,2.22,1.56,141),(23,2.24,1.51,153),(25.8,2.17,1.53,156),(29,2.06,1.58,-143)],
      'asya':[(0,1.69,2.90,47),(3.3,1.77,2.93,24),(5.4,1.85,2.70,-1),(7.7,1.92,2.70,-7),(9.6,1.85,2.72,-8),(12.9,1.65,2.99,13),(16,1.64,3.01,17),(21,1.73,3.04,-4),(25.3,1.74,3.05,9),(29,1.75,3.08,14)],
      'timur':[(0,2.21,1.35,164),(3.3,1.83,1.55,168),(5.8,1.68,1.77,149),(7.4,1.73,1.79,147),(9.6,1.72,1.76,154),(12.4,1.36,1.84,129),(15.1,1.00,1.78,143),(17.2,.36,1.86,148),(19.8,.17,2.02,148),(22.9,.20,2.54,126),(24,.27,2.57,123),(29,.27,2.57,123)],
      'porterb':[(0,.67,2.82,-93),(3,.55,2.77,-88),(6.4,.30,2.66,-72),(9.7,.06,2.76,-111),(12.3,.07,2.81,-93),(16,.21,2.89,66),(21,.34,2.94,68),(29,.40,2.95,62)],
      'portere':[(0,2.04,3.05,-85),(3,1.80,3.05,-77),(6.4,1.28,3.02,-79),(9.7,1.24,3.05,-99),(12.3,1.28,3.05,-91),(16,1.24,3.03,29),(21,1.25,3.01,36),(29,1.26,3.04,40)]}
    for i,(name,locs) in enumerate(routes.items()):
        a=rig(locs,[(0,3,-5+i,0),(3.0+i*.1,6,6+i,1),(5.8,12,-9,1),(8.7,16,4,-2),(10.6,5,-11,0),
                     (13,2,7,-1),(16.2,9,-14,2),(20.8,7,5,-1),(24.7,2,13,0),(29,3,7,0)],
                 [(0,0,0,0),(4.3,4,0,0),(6.4,11,-4,2),(9.4,8,-2,1),(13,0,2,0),(19.3,4,-2,0),(24,1,1,0),(29,0,0,0)])
        if name=='timur':a['drop']=[[0,0],[10.4,0],[12.9,-.10],[15.4,-.23],[18.5,-.20],[24,-.235],[25,-.20],[26.5,0],[29,0]]
        if name=='asya':a['drop']=[[0,0],[4.4,0],[5.8,-.095],[9.4,-.11],[11.3,0],[29,0]]
        bake(a,29);actors[name]=a
    # Passengers remain on deck, with their weight on the same pair of shoes
    # and hands on the same rail; only glances and shoulders respond at the stop.
    for j,name in enumerate(RIDERS):
        old=prior_actors[name];dx,dy=bank-truck[0],-truck[1]
        x,y,yaw=tail(old,'root');a=rig([(0,x+dx,y+dy,yaw),(29,x+dx,y+dy,yaw)],
              [(0,*tail(old,'neck')),(4,4,-15,2),(10,-2,6,0),(14,6,2,1),(22.4,1,10,1),(29,3,0,0)])
        a['elevation']=[[0,.728],[29,.728]];a['drop']=[[0,tail(old,'drop')[0]],[29,tail(old,'drop')[0]]]
        a['feet']={}
        for side,marks in old['feet'].items():
            _,fx,fy,fz=marks[-1];a['feet'][side]=[[t,fx+dx,fy+dy,fz] for t in (0,29)]
        for side,h in old['hands'].items():
            x,y,z,w=tail(h,'keys');anchor(a,side,[(t,x+dx,y+dy,z,w) for t in (0,29)],
                                           [(0,h['grip'][-1][-1]),(9,.41),(23,.38),(29,.38)])
        actors[name]=a
    board=rows((0,1.21,2.92,.98),(2,1.19,2.89,1.11),(5.3,.97,2.92,1.17),
               (8,.73,2.97,1.18),(9.7,.66,3.01,1.11),(10.6,.64,3.04,1.04),(11.4,.64,3.04,1.00),(29,.64,3.04,1.00))
    props['sq_board']=transform_at('sq_board',[(t,x,y,z,0,0,4) for t,x,y,z in board],(1.21,2.92,.98))
    # Without a modeled shelf, both carriers keep hold beneath the awning.
    for nm,side,off in [('porterb','r',-.36),('portere','l',.36)]:
        anchor(actors[nm],side,[(t,x+off,y,z-.015,1) for t,x,y,z in [[t,*at(board,t)] for t in times]],
               [(0,.62),(11,.60),(13,.55),(29,.55)])
    for name,side,track,reach,grip in [
        ('asya','r',buckle,[[0,0],[4.6,0],[5.8,1],[9.2,1],[10.3,0],[29,0]],.60),
        ('timur','l',tape,[[0,0],[3.6,0],[5.4,.94],[8.1,.94],[9.7,0],[29,0]],.25),
        ('timur','r',handle,[[0,0],[11.1,0],[12.9,1],[24.6,1],[26.5,.1],[29,.1]],.70)]:
        anchor(actors[name],side,[(q[0],*q[1:4],at(reach,q[0])[0]) for q in track],[(q[0],q[1]*grip) for q in reach])
    # The viewer sees the phone backs, not a copy of the other seat's content.
    devices={'sq_phone_d':('denis','l',(.11,-.23),1.31,(.97,1.41,1.13)),
             'sq_phone_v':('vera','l',(.12,-.22),1.38,(2.36,1.70,1.15)),
             'sq_pen':('denis','r',(-.13,-.23),1.245,(.98,1.41,1.0)),
             'sq_wipe':('vera','r',(-.13,-.21),1.37,(2.39,1.72,1.12))}
    for n,(name,side,offset,height,pivot) in devices.items():
        vals=[];h=[]
        for t in times:
            x,y,yaw=vector(actors[name]['root'],t);dx,dy=turn(*offset,yaw)
            z=height+at([[0,-.25],[12,-.24],[14,-.06],[15.4,0],[20.6,0],[22.7,-.02],[25.7,-.25],[29,-.25]],t)[0]
            if n=='sq_pen':z+=at([[0,0],[20,0],[22.8,-.060],[29,-.060]],t)[0]
            if n=='sq_wipe':
                # Surface follows the opposite supported hand for three wiping arcs.
                phase=math.pi*(t-14.2);extent=at([[0,0],[13.2,0],[15,1],[19.1,1],[20.9,0],[29,0]],t)[0]
                dx0,dy0=turn(.12+math.sin(phase)*.046,-.233,yaw)
                dx,dy=dx+(dx0-dx)*extent,dy+(dy0-dy)*extent;z+=.033*math.cos(phase)*extent
            vals.append((t,x+dx,y+dy,z,0,0,(yaw+180 if n in ('sq_phone_d','sq_phone_v') else yaw)));h.append((t,x+dx,y+dy,z-.022,1))
        props[n]=transform_at(n,vals,pivot)
        anchor(actors[name],side,h,[(0,.30),(14,.47),(22,.40),(29,.28)])
    props['sq_display']=transform_at('sq_display',[(0,3.02,2.72,1.47,0,0,0),(29,3.02,2.72,1.47,0,0,0)],(.45,3.53,1.83))
    return actors,props


def align_rider_soles(clip,opening):
    """Shoe mesh toes, not ankle markers, must land on the moving wood deck."""
    for role,offsets in {'portera':(.034,.028),'porterc':(.035,.036),'porterd':(.027,.023)}.items():
        a=clip['actors'][role]
        for side,extra in zip(('l','r'),offsets):
            rows_=a['feet'][side]
            if abs(rows_[-1][3]-(.803+extra))<1e-5:continue
            if abs(rows_[-1][3]-.803)>1e-5:raise ValueError('re-measure changed shoe root')
            for q in rows_:
                # Match original last frame of previous scene, then unload the
                # forefoot gently as the passenger sits. All XY marks stay fixed.
                t=min(1.,q[0]/.45) if opening else 1.
                q[3]=round(q[3]+extra*(t*t*(3-2*t)),6)

def make(root=ROOT):
    root=Path(root);incoming=load(root/(V+'clips/ce02s02p06.json'))
    street_actors,street_props=street(incoming)
    square_actors,square_props=square(street_actors,street_props)
    optics=load(root/'tests/client/authoring/e02_s03_cameras.json')['tracks']
    unit={'schema':1,'shots':{}};reels={}
    for i in range(1,7):
        place='street' if i<=2 else 'square';seat=SEATS[(i-1)%2]
        sid='E02.S03.P%02d'%i;t0,t1=((0,19),(0,13),(13,29))[(i-1)//2]
        acts,gear=(street_actors,street_props) if i<=2 else (square_actors,square_props)
        excluded={'street_red_echo','street_prints','sq_phone_v','sq_wipe'} if seat=='denis' else {'sq_arrow','sq_phone_d'}
        if place=='square':
            # Real common neutral handset in the other actor's hand. No hidden private
            # asset URL, material or information is pulled into the opposite seat.
            other='sq_phone_v' if seat=='denis' else 'sq_phone_d'
            pivot=(2.36,1.70,1.15) if seat=='denis' else (.97,1.41,1.13)
            points=[[q[0],*[q[j+1]+p for j,p in enumerate(pivot)],*q[4:7]] for q in gear[other]['transform']]
            gear={**gear,'phone':transform_at('phone',points,(-2.87,2.83,1.11))}
        if seat=='denis':excluded.add('sq_display')
        gear={n:v for n,v in gear.items() if n not in excluded}
        file=V+'clips/ce02s03p%02d.json'%i
        unit['shots'][sid]={'set':'courtyard','setup':'measured','model':V+'e02_s03_neutral_yard.glb','dressing':{'model':V+'e02_s03_'+place+'_'+seat[0]+'.glb'},
                      'cast':[{'role':n,'model':V+MODELS[n]+'.glb'} for n in acts],'clip':file}
        reels[file]={'version':1,'baked':True,'clock':'shot','duration':t1-t0,'camera':optics[sid]['camera'],'actors':window(acts,t0,t1),'props':window(gear,t0,t1)}
    for name,film in reels.items():
        direct_free_arms(name,film)
        align_rider_soles(film,name.endswith(('p01.json','p02.json')))
    return unit,reels


if __name__=='__main__':
    unit,reels=make()
    for path,clip in reels.items():write(ROOT/path,clip)
    merge_unit(ROOT,'E02',unit,unit['shots'])
    print('6 camera grants; 48 seconds shared physical time; visual QA still required')
