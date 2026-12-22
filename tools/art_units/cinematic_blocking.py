"""Opt-in measured screen blocking. Direct each person's rhythm before framing.

This module edits only a supplied, prop-free locomotion window. Established
scene roots (including turns and holds), contact hand, and both planted endpoint
poses are constraints, not suggestions. No changes to the runtime gait default.
"""
from dataclasses import dataclass
from math import hypot,sin,cos,radians,pi,ceil
from e04_balance import clamp,ease,simplify,vector


@dataclass(frozen=True)
class Direction:
    height: float
    lift: float
    lift_bias: float
    swing_scale: float
    bias: float
    arm_y: float
    arm_x: float
    arm_z: float


# Do not substitute body geometry or interfere with a shot's chosen marks.
# Rise, settling, phase and available arm activity are individual direction.
ROLES={
    'denis':Direction(1.80,.066,1.04,1.06,-.020,.070,.019,.016),
    'vera':Direction(1.70,.052,1.16,.94,.019,.047,-.009,.011),
    'timur':Direction(1.83,.083,.87,1.13,-.018,.105,.029,.023),
    'asya':Direction(1.68,.072,.81,.81,-.021,.083,.015,.022),
    'lida':Direction(1.64,.049,1.19,1.06,.029,.049,-.015,.009),
    'major':Direction(1.79,.052,1.12,1.11,.018,.050,.020,.011),
}


def sample_linear(rows,t):
    if t<=rows[0][0]:return rows[0][1:]
    for a,b in zip(rows,rows[1:]):
        if t<=b[0] and b[0]>a[0]:
            f=(t-a[0])/(b[0]-a[0])
            return [x+(y-x)*f for x,y in zip(a[1:],b[1:])]
    return rows[-1][1:]


def profile_swings(original,limit):
    found=[]
    floor=.074
    for side,marks in original.items():
        prev=marks[0];up=None
        for row in marks[1:]:
            if row[3]>floor+.004:
                if up is None and prev[3]<=floor+.004:up=prev
            elif up is not None:
                if row[0]<=limit and row[0]-up[0]>=.16 and hypot(row[1]-up[1],row[2]-up[2])>.066:
                    found.append((up[0],row[0],side,up,row))
                up=None
            prev=row
    return sorted(found)


def short_crossing(actor,role,original):
    """Measured front aisle: the short-legged reserve must not drag a trailing sole.

    At the one intentionally brisk crossing, land closer to each successive
    hip mark. The approach root, view and the already locked hand stay exact.
    """
    if role not in ('asya','lida'):return None
    root=actor['root'];t0,x,y,z=root[1];t1,u,v,w=root[2]
    if t0!=1 or hypot(u-x,v-y)/(t1-t0)<.58:return None
    start=1.006
    # Double support must be real at the join into the old measured aisle.
    finish=next((round(i/60,6)for i in range(165,233)
        if all(sample_linear(mark,i/60)[2]<=.077 for mark in original.values())),None)
    if finish is None:
        raise ValueError('no double support during the measured E10 crossing')
    stance=.111 if role=='asya'else .104
    lift=.061 if role=='asya'else .053
    foots=['r','l']
    old={k:sample_linear(original[k],start)for k in foots}
    end={k:sample_linear(original[k],finish)for k in foots}
    weights=(.146,.177,.165,.172,.165,.175) if role=='asya'else (.158,.176,.175,.171,.156,.164)
    limit=finish-.48
    whole=limit-start
    swings=[];i=0
    for bit,ratio in enumerate(weights):
        side=foots[bit%2];step=whole*ratio
        a=start+i;b=a+step-.014
        i+=step
        if b-a<.125:raise ValueError('insufficient authored time for a feet-supported crossing')
        x,y,yaw=vector(root,min(limit,b+(.11 if role=='asya'else.095)));a0=radians(yaw);sgn=1 if side=='l'else-1
        to=[x+sgn*(stance*cos(a0)+.018*sin(a0)),y+sgn*(stance*sin(a0)-.018*cos(a0)),.074]
        swings.append((side,a,b,old[side],to,lift));old[side]=to
    # The shorter pair of reset steps finishes on the exact next scene marks.
    for i,side in enumerate(foots):
        a=limit+.24*i;b=a+.226
        swings.append((side,a,b,old[side],end[side],lift*.75));old[side]=end[side]
    result={}
    for k,data in original.items():
        rows=[]
        positions=[x for x in swings if x[0]==k]
        settled=sample_linear(data,start)
        for i in range(ceil((finish-start)*60)+1):
            t=min(finish,start+i/60)
            pos=settled
            for _,a,b,l,h,arc in positions:
                if t<a:break
                if t>=b:
                    pos=h;continue
                q=clamp((t-a)/(b-a));p=ease(q);pos=[u+(v-u)*p for u,v in zip(l,h)];pos[2]+=arc*sin(pi*q)**1.4
                break
            row=[round(t,6),*[round(v,5)for v in pos]]
            if not rows or row[0]>rows[-1][0]:rows.append(row)
        rows[0]=[start,*sample_linear(data,start)];rows[-1]=[finish,*sample_linear(data,finish)]
        result[k]=[v for v in data if v[0]<start]+simplify(rows,tol=.0018)+[v for v in data if v[0]>finish]
    # The shorter leg can stay flexed instead of being pulled at full
    # extension. These are brief pelvis marks, not changes to the root.
    if actor.get('drop'):
        old_drop=actor['drop'];lo=.91;early=finish+.26;hi=6
        drop=.042 if role=='asya'else.053
        # The second measured change of direction asks for soft knees, not
        # a caster on a long trailing leg. Settle back before the next hold.
        soft=.048 if root[4][1]>4.7 else .034
        bend=[[lo,0],[1.16,drop*.76],[1.53,drop],[2.25,drop],[max(2.26,finish-.12),drop*.42],[early,0],
              [4.08,0],[4.53,soft*.69],[4.90,soft],[5.16,soft],[5.46,soft*.47],[hi,0]]
        assert early<=4.08
        ts=sorted({lo,hi,*[k[0]for k in bend],*[k[0]for k in old_drop if lo<k[0]<hi]})
        actor['drop']=[k for k in old_drop if k[0]<lo]+[[t,round(sample_linear(old_drop,t)[0]-sample_linear(bend,t)[0],6)]for t in ts]+[k for k in old_drop if k[0]>hi]
    return start,finish,result,swings


def local_step(actor,role,limit=7.1,*,begin=None,short_aisle=True,latched_arms=False):
    """Individualize swing and release, preserving every physical stance mark."""
    p=ROLES[role];root=actor['root'];original=actor.get('feet')
    if not original or actor.get('elevation') or actor.get('tableau') or actor.get('freezeAt') is not None:
        return None
    t0=root[0][0] if begin is None else begin
    distance=sum(hypot(a[1]-b[1],a[2]-b[2]) for a,b in zip(root,root[1:]) if a[0]>=t0-.08 and b[0]<=limit+.25)
    if distance<.38:return None
    crossing=short_crossing(actor,role,original) if short_aisle else None
    swings=[x for x in profile_swings(original,limit) if x[0]>=t0]
    if crossing:swings=[x for x in swings if x[1]<crossing[0] or x[0]>crossing[1]]
    if not swings and not crossing:return None
    adjusted=[]
    for i,(start,end,side,a,b) in enumerate(swings):
        # Do not expand across a neighbouring swing or into a non-authored
        # active contact. Re-time the original silhouette monotonically.
        lo=max(t0,start-.045,swings[i-1][1]+.010 if i else t0)
        hi=min(limit,end+.045,swings[i+1][0]-.010 if i+1<len(swings) else limit)
        m=(start+end)/2+p.bias; radius=(end-start)*p.swing_scale*.5
        now=max(lo,m-radius);then=min(hi,m+radius)
        if then-now<.19:now,then=start,end
        fresh=[]
        for i in range(ceil((then-now)*60)+1):
            t=min(then,now+i/60);u=(t-now)/(then-now)
            q=sample_linear(original[side],start+(end-start)*u)
            # Retain exact physical start/landing positions. Shift the pitch
            # of the lift subtly without wandering around the planted points.
            z=a[3]+(b[3]-a[3])*u
            if u<1-1e-8:
                z+=p.lift*max(0,sin(pi*u**p.lift_bias))**1.45
            f=[round(t,6),*[round(v,5) for v in (q[0],q[1],z)]]
            if not fresh or fresh[-1][0]<f[0]:fresh.append(f)
        fresh[0]=[round(now,6),*a[1:]];fresh[-1]=[round(then,6),*b[1:]]
        adjusted.append((start,end,side,now,then,simplify(fresh,tol=.0018)))
    for k,data in tuple(original.items()):
        pivots=[x for x in adjusted if x[2]==k]
        arr=[v for v in data if not any(min(start,now)<=v[0]<=max(end,then) for start,end,_,now,then,_ in pivots)]
        for start,end,_,now,then,r in pivots:
            arr.extend(r)
            if now>=start:arr.append([start,*sample_linear(data,start)])
            if then<=end:arr.append([end,*sample_linear(data,end)])
        if begin is not None:arr.append([t0,*sample_linear(data,t0)])
        arr.append([limit,*sample_linear(data,limit)])
        # Keep the authored first key even when the first landing was delayed.
        ends={r[0]:r for r in arr}
        ends[data[0][0]]=data[0];ends[data[-1][0]]=data[-1]
        actor['feet'][k]=[ends[t] for t in sorted(ends)]
        assert len(actor['feet'][k])<=192
    if crossing:
        start,finish,revised,special=crossing
        for k in ('l','r'):
            actor['feet'][k]=[q for q in actor['feet'][k]if q[0]<start]+[q for q in revised[k]if start<=q[0]<=finish]+[q for q in actor['feet'][k]if q[0]>finish]
            assert len(actor['feet'][k])<=192
        adjusted.extend((a,b,k,a,b,[])for k,a,b,*_ in special)
    for side in ['l','r']:
        if side in actor.get('hands',{}):continue
        rows=[]
        rate=20 if begin is None else min(20,180/(limit-t0))
        for i in range(ceil((limit-t0)*rate)+1):
            t=min(limit,t0+i/rate);active=next((x for x in adjusted if x[3]<=t<=x[4]),None)
            phase=sin(pi*(t-active[3])/(active[4]-active[3])) if active else 0
            s=1 if side=='l'else-1;r=(-1 if active and active[2]==side else 1)*phase
            fade=ease(clamp((t-t0)/.34))*ease(clamp((limit-t)/.41))
            rows.append([round(x,6)for x in (t,s*(.232+p.arm_x*.72*phase),-(.075+p.arm_y*r),p.height*.495+p.arm_z*phase,fade*(.96 if latched_arms else phase*.85))])
        assert len(rows)<=192
        actor.setdefault('hands',{})[side]={'space':'local','keys':rows}
    return adjusted
