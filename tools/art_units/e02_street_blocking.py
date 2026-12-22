"""Individual approach in E02.S02 before the authored object handling.

Three performers, two lenses, one set of footprints. The device holder's
working palm and later two-handed contacts remain exactly as staged.
"""
import json
from pathlib import Path
from cinematic_blocking import local_step

ROOT=Path(__file__).resolve().parents[2]
FILES=(3,4)
DIRECT={
 'denis':(.72,14.4), # long, measured step, one hand available
 'asya':(10.03,18.86), # brisk short heel lifts seen on the lower angle
 'timur':(11.04,18.90), # broader, slower planted counter-step
}


def block_approach(clip):
    assert clip['clock']=='shot' and clip['duration']==19 and clip.get('baked') is True
    ready=[clip['actors'][role].get('hands',{}).get('r',{}).get('space')=='local' for role in DIRECT]
    if all(ready):return
    if any(ready):raise ValueError('incomplete earlier approach authoring; reconcile before rebaking')
    for role,(begin,end) in DIRECT.items():
        a=clip['actors'][role]
        hands=a.get('hands',{})
        disabled={k:v for k,v in hands.items() if not any(row[-1] for row in v['keys'])}
        # In this specific cut a grip with zero target weight is only idle
        # finger folding. Reuse its exact finger track while posing the limb.
        original={k:v for k,v in hands.items() if k not in disabled}
        a['hands']=original.copy()
        changed=local_step(a,role,end,begin=begin,short_aisle=False,latched_arms=True)
        if changed is None:
            raise ValueError(f'no measured entry steps in the ordinary cut: {role}')
        for k,r in disabled.items():
            n=a['hands'][k]
            if r.get('grip'):n['grip']=r['grip']


def update(root=ROOT):
    root=Path(root)
    for n in FILES:
        file=root/f'assets/visual/clips/ce02s02p{n:02}.json'
        row=json.loads(file.read_bytes())
        block_approach(row)
        file.write_text(json.dumps(row,ensure_ascii=False,allow_nan=False,separators=(',',':'))+'\n')


if __name__=='__main__':
    import sys
    update(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT)
