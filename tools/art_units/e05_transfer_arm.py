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
