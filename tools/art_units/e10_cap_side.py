"""One physical removal at the right side of the cap in E10.S03; two cameras.
Apply to already segmented quiet-room clips, or call from their authoring source.
Leave the written card, cue times, hand on the folder and the parked cap alone.
"""
from math import sin,cos,pi,radians
from e04_reels import at
def smooth(t,a,b):
    f=max(0,min(1,(t-a)/(b-a)));return f*f*(3-2*f)
def lift_height(t):
    keys=((18.9,1.707),(19.65,1.796),(20.15,1.749),(20.7,1.535),(21.5,1.19),(22.3,.902))
    z=keys[0][1]
    for (a,x),(b,y) in zip(keys,keys[1:]):z+=(y-x)*smooth(t,a,b)
    return z

# Cap-local wrist marks, actor-local elbow guides, and finger closure sampled
# on the real paired grasp. The rim moves with the prop, not with the camera.
RIM=[
    (5.65, -0.17531, -0.03183, 0.13542, -0.2, 0.60216, 0.65795, 0.75123),
    (5.9, -0.17245, -0.03901, 0.12965, -0.22611, 0.38687, 0.35944, 0.78816),
    (6.15, -0.16618, -0.03575, 0.14187, -0.44032, 0.38, 0.34895, 0.69664),
    (6.4, -0.1171, -0.04547, 0.18229, -0.40926, 0.38, 0.4261, 0.74881),
    (6.65, -0.11772, -0.04963, 0.19484, -0.32956, 0.81066, 0.78787, 0.6544),
    (6.9, -0.11772, -0.04963, 0.19484, -0.32956, 0.81066, 0.78787, 0.6544),
    (7.15, -0.11772, -0.04963, 0.19484, -0.32956, 0.81066, 0.78787, 0.6544),
    (7.4, -0.12088, -0.04958, 0.19756, -0.2, 0.86911, 0.79898, 0.54029),
    (7.65, -0.11454, -0.03845, 0.20562, -0.80354, 0.38, 0.51323, 0.50694),
    (7.9, -0.09737, -0.04697, 0.19871, -0.65759, 0.38702, 0.01862, 0.69883),
    (8.15, -0.06245, -0.04727, 0.20921, -1.02719, 0.48597, -0.46801, 0.66894),
    (8.4, -0.07163, -0.04477, 0.20756, -0.6734, 0.44304, -0.50755, 0.59467),
    (8.65, -0.08633, -0.04027, 0.19694, -0.56424, 0.45963, -0.36881, 0.50917),
    (8.9, -0.0765, -0.04237, 0.19036, -0.48924, 0.41672, -0.50251, 0.49805),
    (9.15, -0.06402, -0.04283, 0.18865, -0.46633, 0.38, -0.55, 0.57281),
    (9.3, -0.06402, -0.04283, 0.18865, -0.46633, 0.38, -0.55, 0.57281),
]
def mix(a,b,w):return [x+(y-x)*w for x,y in zip(a,b)]
def place_rim(raw):
    a=raw['actors']['major'];h=a['hands']['r'];cap=raw['props']['call_officer_cap']['transform'];pole=a['elbows']['r']
    # Preserve the original events and add fine marks only across the physical
    # carriage; the production track limit is 192 per channel.
    marks=sorted({x[0]for x in h['keys']}|{round(5.1+i*.075,4)for i in range(65)}|{r[0]for r in RIM})
    hand=[];elbows=[];grips=[]
    for t in marks:
        old=at(h['keys'],t);oe=at(pole,t);og=at(h['grip'],t)[0]
        blend=smooth(t,4.85,5.65)*(1-smooth(t,9.55,11.3));px,py,pz,ex,ey,ez,closure=at(RIM,t);cx,cy,ch,roll,_,yaw,_=at(cap,t)
        ar=radians(roll);az=radians(yaw);alt=py*cos(ar)-pz*sin(ar);forward=py*sin(ar)+pz*cos(ar)
        aim=[cx+px*cos(az)+forward*sin(az),cy+px*sin(az)-forward*cos(az),ch+alt]
        rx,ry,heading=at(a['root'],t);rr=radians(heading)
        guide=[rx+ex*cos(rr)+ez*sin(rr),ry+ex*sin(rr)-ez*cos(rr),ey]
        hand.append([t,*[round(x,6)for x in mix(old[:3],aim,blend)],old[3]])
        elbows.append([t,*[round(x,6)for x in mix(oe,guide,blend)]])
        grips.append([t,round(og+(closure-og)*blend,6)])
    h['keys']=hand;h['grip']=grips;a['elbows']['r']=elbows
def reblock(raw,start):
    if start!=13:return raw
    cap=raw['props']['call_officer_cap']['transform'];right=raw['actors']['major']['hands']['r']['keys']
    assert [s[0]for s in cap]==[s[0]for s in right]
    pole=[]
    for prop,hand in zip(cap,right):
        t=start+prop[0]
        roots=raw['actors']['major']['root'];rx,ry,ryaw=at(roots,prop[0]);yaw=radians(ryaw)
        active=smooth(t,16.9,18.1)*(1-smooth(t,22.75,24.3))
        # Stay at the stock rest pole on either side of the lift. Between them guide
        # the upper arm outward in front of the shoulder instead of behind the ear.
        ex=-.49-.15*active;ey=.16-.51*active;ez=1.79*.58+.16*active
        pole.append([prop[0],round(rx+ex*cos(yaw)-ey*sin(yaw),6),round(ry+ex*sin(yaw)+ey*cos(yaw),6),round(ez,6)])
        if t<15:continue
        # The prop's original roll goes from zero to nine degrees on the desk;
        # it is a deterministic clock invariant under this idempotent reblock.
        phase=prop[4]/9
        if not 0<=phase<=1:raise ValueError('unexpected cap phase')
        yaw=radians(prop[6])
        # Reconstruct the unshifted center from its physical marks. Do not accumulate
        # offsets when baking a clip twice. Foot positions and body path are untouched.
        ox,oy=.027,-.091;cx=rx+ox*cos(yaw)-oy*sin(yaw);cy=ry+ox*sin(yaw)+oy*cos(yaw)
        arc=sin(pi*phase);cx+=(4.57-cx)*phase-.045*arc;cy+=(5.65-cy)*phase-.07*arc;z=lift_height(t)
        prop[1:4]=[round(v,6)for v in (cx,cy,z)]
        # The old right arm reached across the crown to its LEFT side. The fingers
        # now take the actual near-right stitched band. The palm sits outside the band.
        swing=sin(pi*smooth(t,17.1,18.9))
        hx,hy=-.153-.16*swing,-.113-.16*swing
        hand[1:4]=[round(v,6)for v in (cx+hx*cos(yaw)-hy*sin(yaw),cy+hx*sin(yaw)+hy*cos(yaw),z+.004)]
    m=raw['actors']['major']
    # As the rim is placed on the desk, the actor follows it with the trunk and
    # knees, while both authored soles stay fixed in world coordinates.
    for field in ('drop','spine'):
        old=m[field]
        times=sorted({r[0]for r in old}|{r[0]for r in cap})
        vals=[]
        for tt in times:
            t=tt+start;values=at(old,tt);incline=smooth(t,18.9,20.0)*(1-smooth(t,23.0,24.3));bend=smooth(t,20.2,22.25)*(1-smooth(t,23.0,24.3))
            if field=='spine':values[0]+=7*incline+13*bend
            else:values[0]-=.013*incline+.091*bend
            vals.append([tt,*[round(x,6)for x in values]])
        m[field]=vals
    m.setdefault('elbows',{})['r']=pole
    place_rim(raw)
    return raw
