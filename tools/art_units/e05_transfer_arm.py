"""One physical arm performance for both lenses of the E05 archive transfer."""
from math import cos, radians, sin
from e04_reels import at

def ramp(t, a, b):
    u = min(1., max(0., (t-a)/(b-a)))
    return u*u*(3-2*u)

def support_card(performer, take):
    """Keep the elbow outboard while the opposite shoulder circles a real grip.

    Track coordinates are world-space, in authored metres. The hand target and
    its weight stay attached to the original object. Entry/exit use the normal
    1.70 m performer's resting pole; the two adjoining cuts share one stance.
    """
    roots = performer['root']
    end = roots[-1][0]
    knots = sorted({row[0] for row in roots} | {i*.5 for i in range(int(end*2)+1)})
    track = []
    for t in knots:
        x, y, angle = at(roots, t)
        if take == 1:
            w = ramp(t, 7.5, 9.5)
        elif take == 2:
            w = max(1-ramp(t, .1, 1.9),
                    ramp(t, 11., 12.7) * (1-ramp(t, 14.7, 15.9)))
        else:
            raise ValueError('unknown transfer take')
        lateral, forward = .49+w*(.68-.49), -.16+w*(-.13+.16)
        height = .986+w*(1.24-.986)
        a = radians(angle)
        track.append([t, round(x+cos(a)*lateral+sin(a)*forward, 5),
                      round(y+sin(a)*lateral-cos(a)*forward, 5), round(height, 5)])
    performer.setdefault('elbows', {})['l'] = track


def give_sill_clearance(performer, take):
    """Step back from the sill, not from either moving hand target.

    Carry the new stance across the cut. In the following take t=0 is
    inherited from the preceding root and must not be offset twice.
    Re-bake planted feet against this path rather than sliding their marks.
    """
    for key in performer['root']:
        t = key[0]
        if take == 2:
            blend = ramp(t, 12.7, 14.4)
        elif take == 3:
            blend = 0 if t == 0 else 1 - ramp(t, 14.1, 16.3)
        else:
            raise ValueError('unknown sill take')
        key[1] = round(key[1] - .16 * blend, 5)


def settle_sill_exit(performer):
    """Land on the preceding edition's two fixed marks before the next scene.

    Each final correction is a real lifted step, not a drift of planted shoes.
    The two feet never lift together; retain all earlier authored movement.
    """
    marks = {'l': (3.87654, .79548), 'r': (3.74991, .59290)}
    for side, (x, y) in marks.items():
        track = performer['feet'][side]
        if (track[-1][1], track[-1][2]) == (x,y):
            continue
        start = 16.31 if side == 'l' else 16.66
        end = start + .30
        if any(abs(at(track,t)[2] - .074) > .003 for t in (start, end)):
            raise ValueError('exit settling step must start with a planted sole')
        sx,sy,sz = at(track,start)
        keep = [row for row in track if row[0] < start]
        for f, lift in ((0,0),(.25,.027),(.5,.057),(.75,.027),(1,0)):
            w = f*f*(3-2*f)
            keep.append([round(start+f*(end-start),6), round(sx+(x-sx)*w,5),
                         round(sy+(y-sy)*w,5), round(.074+lift,5)])
        keep.append([17, x, y, .074])
        performer['feet'][side] = keep
