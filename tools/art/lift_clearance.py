"""One rehearsal variant: let the head yield while the loaded hands lower.

Only upper body rotation changes; contact targets, feet, camera and the other
performers stay in their authored tracks. Distances are checked on deformed skin.
"""
def ease(x):
    x = max(0., min(x, 1.))
    return x*x*(3-2*x)

def phase(t):
    return ease((t-8.6)/2.75) * (1.-ease((t-14.15)/3.45))

def sampled(track, t):
    for a,b in zip(track,track[1:]):
        if t < b[0]:
            u=ease((t-a[0])/(b[0]-a[0]))
            return [x+(y-x)*u for x,y in zip(a[1:],b[1:])]
    return track[-1][1:]

def clear_lift(actor):
    for channel,bow in [('spine',-32),('neck',-10)]:
        track=actor[channel]
        marks=sorted({r[0] for r in track}|{round(8+.12*i,6) for i in range(90)})
        keys=[]
        for t in marks:
            v=sampled(track,t)
            v[0] += bow*phase(t)
            keys.append([t,*[round(x,6) for x in v]])
        actor[channel]=keys
