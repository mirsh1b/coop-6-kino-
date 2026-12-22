"""Direct the R2 door hand across the existing camera cut. The working palm
stays at the original rail: weight goes down through the knees and the torso
inclines towards it. Never drag the planted feet to make the arm reach.
"""
from pathlib import Path
import json

def support(actor,enter):
    # Absolute values let either original authoring pass be repeated safely.
    if enter:
        # The old phone action must still use its old hand orientation. The
        # hand is completely free between 1.30 and 4.70; only the next grip locks.
        left=actor['hands']['l']
        assert left['pad']=='palm' and [r[-1] for r in left['keys'] if 1.5<=r[0]<=2]==[0]*5
        left['palmLockFrom']=1.75
        pitch={5.6:8,7.3:19,9.0:18,10.7:18,12:18}
        lower={6.38:-.17,7.7:-.13,9.3:-.10,12:-.10}
    else:
        assert actor['hands']['l']['pad']=='palm_locked'
        pitch={0:18,8.04:21}
        lower={0:-.10,8:-.13}
    for track,d in [('spine',pitch),('drop',lower)]:
        found=set()
        for row in actor[track]:
            if row[0] in d:row[1]=d[row[0]];found.add(row[0])
        if found!=set(d):raise ValueError('Missing source posture marks; do not silently retime the scene.')

def apply(root):
    root=Path(root)
    for enter,pat in [(True,'ce02s04rp0{}.json'),(False,'ce02s05p0{}.json')]:
        for idx in ([1,2] if enter else [3,4]):
            p=root/'assets/visual/clips'/pat.format(idx)
            film=json.loads(p.read_bytes());support(film['actors']['vera'],enter)
            p.write_text(json.dumps(film,separators=(',',':'),ensure_ascii=False,allow_nan=False)+'\n')

if __name__=='__main__':
    import sys
    apply(sys.argv[1] if len(sys.argv)>1 else Path(__file__).resolve().parents[2])
