"""Re-author the measured E09.S05 rails without touching actors or story."""
from pathlib import Path
import argparse

# The existing stage is not mirrored. Two rails flank the real jamb and
# restore the common eight-second seam into each original safe continuation.
INSIDE_APPROACH = (
    (0,2.38,-2.49,1.58,3.38,-2.32,1.34,31),
    (1.24,2.39,-2.30,1.59,3.29,-2.42,1.33,30),
    (2.68,2.36,-2.11,1.57,3.28,-2.02,1.26,30),
    (4.11,2.35,-1.89,1.56,2.99,-1.43,1.28,27),
    (5.45,2.34,-1.80,1.56,2.96,-1.37,1.27,29),
    (6.59,2.36,-1.78,1.56,2.98,-1.33,1.35,30),
    (8,2.39,-1.80,1.57,2.99,-1.27,1.40,30),
)
OUTSIDE_APPROACH = (
    (0,2.58,-.91,1.62,3.54,-.74,1.29,30),
    (1.67,2.55,-.90,1.62,3.48,-.77,1.25,30),
    (3.15,2.46,-.94,1.62,3.13,-1.03,1.31,28),
    (4.82,2.41,-.94,1.58,2.97,-1.32,1.28,28),
    (6.34,2.41,-.95,1.58,2.94,-1.36,1.32,30),
    (8,2.40,-.94,1.59,2.92,-1.41,1.35,29),
)
INSIDE_SAFE = (
    (0,*INSIDE_APPROACH[-1][1:]),
    (.89,2.32,-1.72,1.63,2.60,-1.96,1.12,26),
    (1.56,2.32,-1.61,1.63,2.22,-2.05,.82,25),
    (2.55,2.27,-1.49,1.61,2.24,-2.43,.46,24),
    (3.56,2.22,-1.43,1.61,2.67,-1.93,1.23,26),
    (5.31,2.15,-1.45,1.61,2.74,-1.57,1.30,26),
    (6.57,2.17,-1.48,1.59,2.84,-1.18,1.30,26),
    (8.39,2.27,-1.50,1.58,2.84,-.92,1.36,28),
    (10,2.28,-1.53,1.58,2.88,-.67,1.38,27),
)
OUTSIDE_SAFE = (
    (0,*OUTSIDE_APPROACH[-1][1:]),
    (1.43,2.41,-.91,1.57,2.84,-1.66,1.30,29),
    (3.0,2.44,-.89,1.58,2.91,-1.64,1.28,27),
    (4.4,2.46,-.86,1.58,2.91,-1.61,1.31,27),
    (5.97,2.44,-.77,1.57,2.80,-1.31,1.33,26),
    (7.37,2.41,-.66,1.57,2.87,-1.09,1.31,25),
    (8.62,2.41,-.52,1.59,2.88,-.91,1.29,25),
    (10,2.39,-.45,1.59,2.89,-.67,1.36,28),
)


def approach_coverage(station, keys):
    """Keep both cut anchors; roll the camera out on the cleared side of the jamb.
    Subject, physical action and all actor/prop transforms remain as authored.
    The second layout still gets its own earlier approved eye-line offset.
    """
    drift = {"d":(-1.05,.05,.06,.05,.92), "v":(-.85,.45,.10,.03,.90)}[station]
    def ease(t):
        value=max(0.,min(1.,t))
        return value*value*(3-2*value)
    def sample(t):
        for left,right in zip(keys,keys[1:]):
            if t<=right[0]:
                u=ease((t-left[0])/(right[0]-left[0]))
                return [a+(b-a)*u for a,b in zip(left[1:],right[1:])]
        return list(keys[-1][1:])
    times=sorted({row[0] for row in keys}|{.8,1.6,6.6,7.3})
    result=[]
    for t in times:
        if t==keys[0][0] or t==keys[-1][0]:
            result.append(list(keys[0] if t==keys[0][0] else keys[-1]));continue
        w=ease(t/1.6) if t<1.6 else ease((8-t)/1.4) if t>6.6 else 1.
        cx,cy,cz,tx,ty,tz,lens=sample(t)
        x,y,z,h,k=drift
        result.append([round(n,6) for n in (t,cx+x*w,cy+y*w,cz+z*w,tx,ty,tz+h*w,lens*(1+(k-1)*w))])
    return result


def camera(role,duration):
    if duration==8:
        return approach_coverage(role, INSIDE_APPROACH if role=="d" else OUTSIDE_APPROACH)
    return [list(row) for row in {
        ("d",8):INSIDE_APPROACH, ("v",8):OUTSIDE_APPROACH,
        ("d",10):INSIDE_SAFE, ("v",10):OUTSIDE_SAFE,
    }[role,duration]]


def rebuild(root):
    from e09_threshold_reverse import read, write, reverse
    p=root/"assets/visual/clips"
    basics={}
    for n,seat,dur in (("01","d",8),("02","v",8),("09","d",10),("10","v",10)):
        filename=p/f"e09_exit_p{n}.json"
        score=read(filename); assert score["duration"]==dur
        score["camera"]=camera(seat,dur)
        write(filename,score); basics[n]=score
    for name,origin,seat in (
        ("e09_threshold_03","02","denis"),("e09_threshold_04","01","vera"),
        ("e09_threshold_safe_denis","10","denis"),("e09_threshold_safe_vera","09","vera")
    ):
        filename=p/(name+".json"); score=read(filename)
        score["camera"]=reverse(basics[origin],seat)["camera"]; write(filename,score)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,default=Path(__file__).resolve().parents[2])
    rebuild(p.parse_args().root)
