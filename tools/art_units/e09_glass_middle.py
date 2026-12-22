"""E09.S04 bridge from the two station bookends to the five saved consequences.

This authors performances and two independent optics on one physical set. Select
only the existing variant and existing saved station; do not extend the format.
"""
from copy import deepcopy
from math import pi, sin
from pathlib import Path

from e02_street_reels import load, write
from e02_carbon_insert import aff
from e04_balance import bake
from e04_reels import at
from e09_glass_stations import (HEALTHY, INSIDE_VERA, ROOT, name, path,
                                reverse_actors, source, station)
from merge_unit import write as merge

LENGTH = 16
VARIANTS = {'A': (5, 6), 'B': (7, 8), 'C': (9, 10), 'D': (11, 12), 'E': (13, 14)}


def ease(x):
    x = min(max(x, 0), 1)
    return x*x*(3-2*x)


def cover(t, first, last, edge=1.):
    return ease(min((t-first)/edge, (last-t)/edge))


def rq(x):
    return [round(float(k), 6) for k in x]


def gesture(actor, track, amplitudes, start, end):
    baseline = actor[track]
    times = {v[0] for v in baseline} | {start, (start+end)/2, end}
    actor[track] = [rq([t, *(v + k*cover(t, start, end, (end-start)/2)
                           for v, k in zip(at(baseline, t), amplitudes))]) for t in sorted(times)]


def walk(actor, middle):
    previous, final = actor['root'][0], actor['root'][-1]
    feet = actor.pop('feet')
    actor['root'] = [previous, *[list(row) for row in middle], final]
    # Plant on the original endpoints (same world on either client); allow the
    # stepped performance to settle at its final marks before the next cut.
    bake(actor, LENGTH, {side: tuple(track[0][1:]) for side, track in feet.items()})
    for side, track in actor['feet'].items():
        exact = feet[side][-1][1:]
        if track[-1][1:] == exact:
            continue
        start = at(track, 15.1)
        track[:] = [row for row in track if row[0] < 15.1] + [[15.1, *start], [16, *exact]]


def hand(actor, side, positions, grip, live):
    before = actor.get('hands', {}).get(side)
    times = {0, 16, *[row[0] for row in positions], *[row[0] for row in grip]}
    times |= {k/8 for k in range(LENGTH*8+1)}
    if before:
        times |= {row[0] for row in before['keys']}
    keys, fingers = [], []
    for t in sorted(times):
        x,y,z = at(positions, t)
        w = at(live, t)[0]
        g = at(grip, t)[0]
        if before:
            a,b,c,f = at(before['keys'], t)
            ag = at(before['grip'], t)[0] if before.get('grip') else .15
            xyz = [a+(x-a)*w,b+(y-b)*w,c+(z-c)*w]
            keys.append(rq([t, *xyz, f+(w-f)*min(1,w*3)]))
            fingers.append(rq([t, ag+(g-ag)*w]))
        else:
            keys.append(rq([t,x,y,z,w])); fingers.append(rq([t,g*w]))
    actor.setdefault('hands', {})[side] = dict(space='world', pad='palm_locked', keys=keys, grip=fingers)


def table_pick(clip, actor, side, prop, carry, contact):
    """One card, one grounded start/end, one measured palm trajectory."""
    p = clip['props'][prop]
    track = p['transform']
    start,end=track[0][1:],track[-1][1:]
    middle = [list(v) + [1] for v in carry]
    p['transform'] = [[0,*start],[middle[0][0]-.6,*start],*middle,
                      [middle[-1][0]+.5,*end],[16,*end]]
    times = {k/8 for k in range(129)} | {v[0] for v in p['transform']}
    positions = [rq([t,*aff(at(p['transform'],t),contact)]) for t in sorted(times)]
    first,last = middle[0][0],middle[-1][0]
    live = [(0,0),(first-.8,0),(first-.1,1),(last+.15,1),(last+.7,0),(16,0)]
    open_grip = [(0,.12),(first-.5,.14),(first,.43),(last,.43),(last+.5,.14),(16,.12)]
    hand(clip['actors'][actor], side, positions, open_grip, live)
    assert len(clip['actors'][actor]['hands'][side]['keys']) <= 192


def follow(clip, focus, active, pull=0.11, lens=2., eye=None):
    base = clip['camera']
    times = {r[0] for r in base} | {k/4 for k in range(65)}
    new = []
    for t in sorted(times):
        pose = at(base,t); target = focus(t); blend = cover(t,*active)
        x,y,z,look_x,look_y,look_z,fov = pose
        # Travel offset is side-specific and stays within the station, not an
        # invisible free-camera fly-through. Keep the end mounting identical.
        goal = eye or (x+pull,y+.06,z+.07)
        point = [v+(g-v)*blend for v,g in zip((x,y,z),goal)]
        new.append(rq([t,*point,
            look_x+(target[0]-look_x)*blend, look_y+(target[1]-look_y)*blend,
            look_z+(target[2]-look_z)*blend, fov+lens*blend]))
    clip['camera'] = new


def aim(actors, who, height=1.42):
    return lambda t:(*at(actors[who]['root'],t)[:2],height)


def middle(clip, variant, outside):
    """Actor tracks remain the same for a joined public moment on both cameras."""
    a,p = clip['actors'],clip['props']
    clip['baked'] = True
    if variant == 'A':
        gesture(a['vera'], 'neck', (-1.6,4.7,1.3), 2.,9.)
    elif variant == 'B':
        # Planted counter action in the open space; source at the other station
        # is deliberately not retouched and isn't linked by either grant.
        walk(a['vera'],[(1.2,4.14,.36,-21),(2.65,4.27,.14,-30),
            (4.4,4.30,.135,-38),(8.2,4.295,.12,-34),(11.3,4.27,.14,-26),
            (12.2,4.25,.18,-26),(14.6,4.10,.32,-20)])
        gesture(a['vera'], 'spine', (5,3,-2), 1.6,12.7)
        gesture(a['older'], 'neck', (-6,12,2), 1.7,7.)
        gesture(a['denis'], 'neck', (6,-11,0), 8.,13.4)
        # The stationary recorder accepts the physical page. A remote outside
        # seat still watches/hears its correctly scoped station without an
        # animated prop being moved by that absent body.
        walk(a['archivist'],[(1.1,5.51,-.49,-87),(2.65,4.86,-.692,-80),
            (4.25,4.83,-.677,-10),(8.2,4.82,-.663,-5),(11.3,4.84,-.683,2),
            (12.68,5.25,-.68,79),(14.6,5.63,-.35,76)])
        gesture(a['archivist'],'spine',(9,-2,2),2.,11.9)
        a['archivist']['drop']=[[0,a['archivist']['drop'][0][1]],[1.7,-.02],[2.97,-.086],[4,-.067],
            [6.8,-.055],[10.95,-.096],[11.55,-.071],[13.2,-.019],[16,a['archivist']['drop'][-1][1]]]
        if outside:
            table_pick(clip,'archivist','l','p09_witness_b',[
                (2.9,4.65,-.335,.966,0,0,0),(4.5,4.69,-.447,1.083,20,-7,7),
                (6.2,4.71,-.464,1.122,29,-5,9),(8.6,4.73,-.452,1.111,26,-3,8),
                (11.15,4.65,-.335,.966,0,0,0)],(.064,-.048,.013))
            follow(clip,lambda t:tuple(at(p['p09_witness_b']['transform'],t)[:3]),(2.4,11.8),lens=-1.9,eye=(5.07,.145,1.62))
        else:
            follow(clip,aim(a,'older',1.40),(4.5,8.0),-.055,-1.7)
    elif variant == 'C':
        # Two actual, independently prepared hands on two cards. The other
        # station observes only the reaction in the respective channel.
        walk(a['marina'], [(1.35,4.54,2.4,173),(3.8,4.54,1.19,173),
            (5.9,4.555,-.017,164),(10.1,4.555,-.012,163),(13.65,4.56,2.31,7),(15,4.54,2.43,154)])
        walk(a['gleb'], [(1.9,5.08,2.56,179),(4.05,5.05,1.43,175),
            (6.33,4.940,.012,168),(10.4,4.940,.016,168),(13.9,5.07,2.52,0),(15.1,5.08,2.58,162)])
        for actor in ('marina','gleb'):
            gesture(a[actor], 'spine',(10 if actor=='marina' else 8,0,1.5), 4.7,11.6)
        a['gleb']['drop']=[[0,a['gleb']['drop'][0][1]],[5.1,-.03],[6.74,-.182],[7.6,-.116],
            [9.07,-.10],[9.9,-.169],[10.35,-.118],[11.3,-.033],[16,a['gleb']['drop'][-1][1]]]
        gesture(a['denis'], 'neck',(-6,13,1),2.7,8.3)
        gesture(a['vera'], 'neck',(4,17,-2),4.4,10.6)
        if outside:
            table_pick(clip,'marina','l','p09_witness_a',[
                (6.35,4.35,-.335,.966,0,0,0),(7.22,4.47,-.222,1.101,-11,7,10),
                (8.61,4.50,-.194,1.126,-12,6,12),(9.83,4.35,-.335,.966,0,0,0)],(.084,.051,.011))
            table_pick(clip,'gleb','r','p09_witness_b',[
                (6.85,4.65,-.335,.966,0,0,0),(7.7,4.78,-.188,1.103,-9,-11,-6),
                (9.13,4.82,-.164,1.13,-13,-10,-11),(10.03,4.65,-.335,.966,0,0,0)],(.103,.070,.011))
            follow(clip,lambda t:(4.64,.075,1.19),(5.4,11.9),-.11,-2.3)
        else:
            follow(clip,aim(a,'older',1.42),(6.1,10.8),-.08,-1.9)
    elif variant == 'D':
        # Nothing crosses the desk from a missing partner or absent second crew.
        walk(a['asya'], [(1.25,2.33,1.47,-79),(3.9,2.89,1.32,-47),
            (5.8,2.87,1.32,-29),(9.5,2.85,1.34,-50),(12.1,2.30,1.46,-86),
            (15.1,1.84,1.61,-75)])
        gesture(a['asya'],'neck',(14,-8,2),4.4,10.4)
        gesture(a['vera'],'neck',(5,-19,1),2.8,10.7)
        gesture(a['older'],'spine',(9,-5,3),4.2,9.3)
        if outside:
            # Hold the single worker in frame without centring on the optional
            # face; her empty work space is also the witness if she can't work.
            follow(clip,lambda t:(3.30,.9,1.31),(3.,10.7),lens=-4.,eye=(3.70,.57,1.66))
        else:
            follow(clip,aim(a,'older',1.46),(4.1,10.9),-.08,1.8)
    elif variant == 'E':
        # Late weight transfer happens between two adults already in the room.
        # Keep the second work station empty; neither record nor helper pops in.
        walk(a['denis'], [(1.3,3.47,-2.68,152),(4.4,3.32,-2.65,125),
            (6.8,3.37,-2.71,111),(8.9,3.40,-2.65,123),(11.3,3.42,-2.58,137),(14.8,3.44,-2.42,146)])
        old_root = deepcopy(a['older']['root'])
        walk(a['older'], [(2.4,3.19,-2.09,67),(4.7,3.53,-2.18,68),
            (6.8,3.78,-2.26,65),(8.9,3.82,-2.23,63),(11.6,3.87,-2.17,24),(15,3.89,-2.20,11)])
        if not outside:
            new_root = a['older']['root']
            def carry(row):
                t,x,y,*tail=row
                ax,ay,az=at(old_root,t);bx,by,bz=at(new_root,t)
                px,py,_=aff((bx,by,0,0,0,(bz-az+180)%360-180),(x-ax,y-ay,0))
                return rq([t,px,py,*tail])
            p['p09_inside_book']['transform']=[carry(k) for k in p['p09_inside_book']['transform']]
            h=a['older']['hands']['l']
            h['keys']=[carry(k) for k in h['keys']]
        gesture(a['older'],'spine',(12,5,4),2.3,11.9)
        gesture(a['denis'],'spine',(7,-3,-5),3.7,10.9)
        gesture(a['asya'],'neck',(9,-12,2),2.2,7.8)
        # The inside officer follows the already moving free arm; the held book
        # stays in the civilian's other hand (no second grasp or floating prop).
        for role, offset in (('denis',.0),('older',.052)):
            hand(a[role],'r',[(0,3.48,-2.56,.97),(3.9,3.55,-2.47,1.049),
                (5.8,3.590+offset,-2.429,1.118),(7.85,3.62+offset,-2.404,1.14),
                (9.6,3.67+offset,-2.390,1.146),(11,3.75,-2.30,1.08),(16,3.75,-2.30,1.08)],
                [(0,.15),(5.8,.29),(8.8,.25),(16,.15)],[(0,0),(3.7,0),(5.6,1),(9.3,1),(11.3,0),(16,0)])
        if outside:
            follow(clip,lambda t:(3.15,.84,1.39),(2.8,8.6),lens=-3.3,eye=(3.72,.52,1.65))
        else:
            follow(clip,lambda t:(3.72,-2.26,1.32),(3.5,10.6),lens=-3.3,eye=(3.11,-2.19,1.58))
    return clip


def both_posts(entry, reverse_row, shot, clip):
    """Extend the existing host-only station switch, never a union of grants."""
    entry['insideVeraCut'] = {'clip': clip, 'dressing': reverse_row['dressing']}
    ordinary_role = 'vera' if shot%2 == 0 else None
    reverse_role = 'denis' if shot%2 else None
    allowed = []
    for rows, seat, station_when in ((entry.get('portraits', []), ordinary_role, {'not': INSIDE_VERA}),
                                    (reverse_row.get('portraits', []), reverse_role, INSIDE_VERA)):
        for p in rows:
            assert seat in HEALTHY
            allowed.append({**p,'visibility':seat,'when':{'all':[station_when,p['when']]}})
    if allowed:
        entry['portraits'] = allowed
    return entry


def emit(root=ROOT):
    root = Path(root)
    catalogue = load(root/'art/units/E09.json')['shots']; out = {}
    for variant, nums in VARIANTS.items():
        for n in nums:
            outside = n%2 == 0
            row, clip = source(root,catalogue,6 if outside else 5)
            other, reverse_clip = source(root,catalogue,5 if outside else 6)
            # Avoid extracting the already merged portrait guards if the recipe
            # is run after attaching these assets. Start from known source rows.
            for r in (row,other):
                if 'insideVeraCut' in r:
                    r.pop('portraits',None)
                    from e09_separate_accounts import source_grant
                    if r['dressing']['model'].endswith('_v.glb'):
                        r['portraits'] = source_grant(True)
            if variant!='A':
                write(root/path(n),middle(clip,variant,outside))
                row=station(row,path(n),variant,'vera' if outside else None)
            else:
                row=deepcopy(row)  # preserve the published ordinary animation byte-for-byte
            # For the alternate view, direct the same physical station and
            # shared event first, then replace body motion by occupied identity.
            middle(reverse_clip,variant,not outside)
            reverse_actors(reverse_clip)
            alt=path(n,reverse_middle=True)
            write(root/alt,reverse_clip)
            other=station(other,alt,variant,'denis' if not outside else None)
            out[name(n)] = both_posts(row,other,n,alt)
    merge(root,'E09',{'schema':1,'shots':out},out,replace=True)


if __name__ == '__main__':
    emit()
