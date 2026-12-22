"""Last optical pass on K's safe middle reel only, after outcome variants are built.
The native viewport showed an unintended face crop through a seven-second sign beat.
Include the sign the performer is reading, rather than losing its reader behind a post.
Do not re-export choreography, mounted camera origin or any other reel.
"""
import json
from pathlib import Path
from e04_reels import at
from e08_take_own_middle import lens
from e05_s04_transfer_open import ROOT,write

def score(clip):
    # West camera's original shoulder mount stays in lockstep with the other physical scores.
    original=list(lens(clip,'K')); assert len(original)==len(clip['camera'])
    target=[(64.8,-2.959,4.933,1.46,26),(66.5,-2.854,4.951,1.495,23),
            (68.5,-2.811,4.920,1.514,21.5),(70.4,-2.793,4.898,1.519,21.5),
            (72.4,-2.787,4.831,1.513,21.5),(73.8,-2.803,4.695,1.51,22.3),
            (75.6,-2.85,4.42,1.45,26)]
    for row in original:
        t=row[0]
        if 64.8<t<75.6:
            # Come off the previous lens and land exactly back on its next subject.
            w=at([(64.8,0),(66,1),(74,1),(75.6,0)],t)[0]
            vals=at(target,t)
            row[4:]=[round(x+(y-x)*w,6) for x,y in zip(row[4:],vals)]
    return original
def apply(root=ROOT):
    p=Path(root)/'assets/visual/clips/e08_t01_k_2.json';clip=json.loads(p.read_bytes())
    clip['camera']=score(clip);write(p,clip)
if __name__=='__main__':apply()
