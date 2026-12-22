"""Lida's tall existing dispatch stool. Offline authored lower body only."""
from bisect import bisect_right

def smooth(x):
    x = max(0, min(1, x))
    return x*x*(3-2*x)

def at(rows, t):
    ix = bisect_right([row[0] for row in rows], t)
    if ix == 0: return list(rows[0][1:])
    if ix == len(rows): return list(rows[-1][1:])
    a,b=rows[ix-1],rows[ix];w=(t-a[0])/(b[0]-a[0])
    return [(1-w)*x+w*y for x,y in zip(a[1:],b[1:])]

def approach(rows):
    # Shift towards the open front/right corner during swings, never drag a
    # loaded shoe. The original ground height of the shoe bone is 74 mm.
    first,last=0,0.
    for i,b in enumerate(rows):
        if i==0: continue
        if b[3]<=.0741<rows[i-1][3]:
            delta=.31*smooth((b[0]-6.8)/2.4)
            for k in range(first,i+1):
                v=(rows[k][0]-rows[first][0])/(b[0]-rows[first][0]) if i>first else 1
                rows[k][2]+=last+(delta-last)*smooth(v)
            last,first=delta,i+1
        elif b[3]>.0741>=rows[i-1][3]:
            for k in range(first,i-1): rows[k][2]+=last
            first=i-1

def plant(rows, last_floor, start, end):
    keep=[k for k in rows if k[0]<=last_floor]
    _,x0,y0,z0=keep[-1];x1=rows[-1][1]
    # The actual steel cylinder runs along X at Y=2.166, Z=.315, radius .011.
    # Lift above it BEFORE moving across; the other foot remains supported.
    keep.append([start,x0,y0,z0])
    for i in range(1,33):
        v=i/32;t=start+v*(end-start);s=smooth((v-.43)/.39)
        z=z0+(.459-z0)*smooth(v/.46)-(.459-.398)*smooth((v-.77)/.23)
        keep.append([round(t,6),round(x0+(x1-x0)*s,6),round(y0+(2.155-y0)*s,6),round(z,6)])
    return [*keep,[22,x1,2.155,.398]]

def support_dispatch_seat(actor):
    for side in ('l','r'): approach(actor['feet'][side])
    root=actor['root'];times=sorted({q[0]for q in root}|{8.3,9.,9.9,10.38,10.70,10.93,11.15,11.36})
    actor['root']=[[t,*at(root,t)] for t in times]
    for v in actor['root']:
        t=v[0];v[2]+=.31*smooth((t-6.8)/2.4)*(1-smooth((t-10.68)/.65))
    for side,floor,start,end in [('l',9.34,9.81,10.55),('r',9.80,10.58,11.31)]:
        actor['feet'][side]=plant(actor['feet'][side],floor,start,end)
    # First clear the pad with the hips, then settle onto its original .657 m
    # upper face. Existing paper and PTT contacts remain in world coordinates.
    base=[[t,round(z+.226*smooth((t-8.65)/2.25),6)] for t,z in actor['drop']]
    ts=sorted({v[0]for v in base}|{10.70,10.96,11.10,11.22,11.40,11.54})
    actor['drop']=[[t,round(at(base,t)[0]+.055*smooth((t-10.70)/.32)*(1-smooth((t-11.24)/.28)),6)] for t in ts]
