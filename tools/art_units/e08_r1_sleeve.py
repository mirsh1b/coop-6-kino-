"""One filmed gesture only; keep the two seam poses and four original cameras' boundaries."""
from math import cos, sin, radians

def sample_root(keys, t):
    for left,right in zip(keys,keys[1:]):
        if left[0]<=t<=right[0]:
            f=(t-left[0])/(right[0]-left[0]);f=f*f*(3-2*f)
            return [a+(b-a)*f for a,b in zip(left[1:],right[1:])]
    return keys[-1][1:]

def palm_mark(actor,t,x,y,z,w):
    # Author in the actor's local metres: anatomical right is negative X,
    # elevation is Y; forward is positive Z. Save as the existing world track.
    ax,ay,yaw=sample_root(actor['root'],t);q=radians(yaw)
    return [t,round(ax+x*cos(q)+z*sin(q),5),round(ay+x*sin(q)-z*cos(q),5),y,w]

def frame_r1(clip,side):
    a=clip['actors']['denis'];h=a['hands']['r'];start,end=h['keys'][0],h['keys'][-1]
    # The injured forearm comes slightly forward and up, settles for inspection,
    # and releases. Keep the second arm, other bodies, feet and all film timing.
    marks=[(.72,-.155,1.012,.259,.72),(1.60,-.245,1.107,.354,.96),
           (2.43,-.235,1.168,.390,1),(3.70,-.218,1.201,.398,1),
           (4.65,-.196,1.19,.385,1),(5.60,-.192,1.173,.370,1),
           (6.70,-.215,1.115,.359,1),(7.54,-.253,1.009,.300,.94),
           (8.58,-.206,.910,.205,.65),(9.38,-.178,.877,.132,.35)]
    h['keys']=[start,*[palm_mark(a,*q) for q in marks],end]
    # Eyes/head leave the partner before the wrist is raised, settle on the
    # cloth, then return to the conversation before the hand lowers again.
    neck=a['neck']
    a['neck']=[neck[0],[.40,6,-5,-.4],[1.25,15,-11,-1.2],[2.25,23,-14,-2.4],
               [3.85,27,-16,-2.8],[5.3,25,-12,-2.0],[6.1,14,-7,-1],
               [6.9,5,-4,0],[8.65,4,-5,0],neck[-1]]
    grip=h['grip'];h['grip']=[grip[0],[1.1,.10],[2.55,.055],[4.15,.036],
                              [5.4,.052],[6.7,.075],[8.6,.12],grip[-1]]
    # Two positions on the same side of the sight line. A distant portrait lens
    # had cropped the forearm at the exact moment it should come into view.
    for key in clip['camera'][1:-1]:
        t=key[0];ax,ay,_=sample_root(a['root'],t)
        x,y=((-1.85,2.55) if not side else (-1.30,4.80))
        key[1:]=[round(x-.006*t,4),round(y+.004*t,4),1.50,
                 round(ax+.14,4),round(ay-.025,4),1.31+side*.025,31-side]
    if side:
        # Return around the partner, not through their head. These keys start
        # only after the inspection hold and rejoin the existing final camera.
        clip['camera'][-1:-1]=[
            [8.14,-1.03,4.36,1.52, -2.29,4.09,1.34,32],
            [8.85,-1.00,3.47,1.54, -2.21,4.02,1.38,34],
            [9.44,-1.45,3.15,1.53, -2.07,3.96,1.43,39]]


def fitted_mesh(w,root):
    """Sewn shell over the actual deformed right cuff (metres in the GLB)."""
    import json
    from math import pi
    table=json.loads((root/'tools/art_units/e08_r1_cuff_profile.json').read_bytes())['sampledOuterMm']
    heights=[row[0] for row in table]
    # Cloth bridges shallow seams instead of following every narrow groove.
    # Limit the surface slope near the two hem rolls to avoid a rigid flange.
    radial=[[max(row[1][k],max(other[1][k]-.49*abs(other[0]-row[0]) for other in table))
             for k in range(36)] for row in table]
    def shell(y,angle,pad=0):
        # The coordinates below are the actor's +X to +Z polar angle expressed
        # in metres. Convert back to the builder's Z-up coordinate system.
        j=next((j for j in range(len(heights)-1) if heights[j]<=y<=heights[j+1]),len(heights)-2)
        fy=(y-heights[j])/(heights[j+1]-heights[j]);u=(angle%(2*pi))*36/(2*pi)
        i=int(u)%36;f=u-int(u);n=(i+1)%36
        r0=radial[j][i]*(1-f)+radial[j][n]*f;r1=radial[j+1][i]*(1-f)+radial[j+1][n]*f
        clearance=1.85
        radius=(r0*(1-fy)+r1*fy+clearance+pad)/1000
        return (radius*cos(angle),-radius*sin(angle),(y-156)/1000)
    w.mat('e08_linen_fold','ccc9b2',.95,0)
    w.mat('e08_linen_stitch','a6a38f',.94,0)
    n='thresh_wrap';tau=2*pi
    # A textile band, not a solid cylinder: a shallow diagonal overlap, soft
    # dark edge hems, short hem stitches and no bright specular.
    ys=[135,136.4,140,144,148,152,156,160,164,168,171.5,173]
    for j,(lo,hi) in enumerate(zip(ys,ys[1:])):
        for i in range(36):
            a=tau*i/36;b=tau*(i+1)/36
            corr=lambda q:.28*sin(3*q+.2)
            coords=(shell(lo+corr(a),a),shell(lo+corr(b),b),
                    shell(hi+corr(b),b),shell(hi+corr(a),a))
            mat='e08_linen_fold' if j in (0,10) else 'twill'
            w.quad(n,mat,*coords);w.quad(n,mat,*reversed(coords))
    # A diagonal fold read under raking light, circling once in real space.
    for i in range(36):
        a,b=tau*i/36,tau*(i+1)/36;lo=143+20*i/36;hi=143+20*(i+1)/36
        q=(shell(lo,a,.55),shell(hi,b,.55),shell(hi+1.6,b,.58),shell(lo+1.6,a,.58))
        w.quad(n,'e08_linen_fold',*q);w.quad(n,'e08_linen_fold',*reversed(q))
    for i in range(0,36,2):
        a=tau*i/36;b=a+.095
        for y in (137.5,170.5):
            w.tube(n,'e08_linen_stitch',shell(y,a,.15),shell(y,b,.15),.00042,5)
