"""Enumerate the two views of every reachable first-choice pairing through production rules.

Not an acceptance test and not an exhaustive index of the rest of the film.
Keep historical reviews and all rows outside the pilot when adding new entries.
"""
import argparse, csv, io, itertools, json, os, sys, tempfile
from copy import deepcopy
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; sys.path.insert(0,str(ROOT))
from server.campaign import Campaign
from server.rules import initial_world, ROLES
COLS='scene variant view build route mode faultAt expected observed owner cause fixCommit retest reviewer status'.split()
def enumerate_pilot(c):
    w=initial_world(); sid=c.start; first=c.scenes[sid]
    assert first['decision']['order'] in ('parallel',) if 'order' in first['decision'] else True
    pairs=itertools.product(*(c.options(sid,r,w,{})['options'] for r in ROLES))
    def rows(s,variant,route):
        for r in ROLES:
            yield dict(zip(COLS,[s,variant,r,'—',route,'два клиента, ×1 со звуком','—','непрерывное движение, свой ракурс и звук','не просмотрено','U/M2/M4/M5','—','—','не проверено','—','не проверено']))
    yield from rows(sid,'V0','START')
    for ordinal,pair in enumerate(pairs,1):
        fresh=deepcopy(w);answers={r:o['id'] for r,o in zip(ROLES,pair)}
        target=c.transition(sid,fresh,answers)
        if target is None:raise ValueError('first paired choice must have a film outcome')
        yield from rows(target,f'V{ordinal}',first['decision']['key']+':'+','.join(answers[r] for r in ROLES))
def append_new(root,output):
    new=list(enumerate_pilot(Campaign.from_disk(root)))
    old=[]
    if output.exists():
        with output.open(encoding='utf-8',newline='') as f:
            rd=csv.DictReader(f,delimiter='\t')
            if rd.fieldnames!=COLS:raise ValueError('unexpected QA header')
            old=list(rd)
    key=lambda r:(r['scene'],r['variant'],r['view'],r['route'])
    seen={key(r) for r in old};add=[r for r in new if key(r) not in seen]
    if add:
        with tempfile.NamedTemporaryFile('w',dir=output.parent,encoding='utf-8',newline='',delete=False) as f:
            out=csv.DictWriter(f,fieldnames=COLS,delimiter='\t',lineterminator='\n');out.writeheader();out.writerows(old+add);tmp=f.name
        os.replace(tmp,output)
    return len(new),len(add)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--root',type=Path,default=ROOT);a.add_argument('--output',type=Path,default=ROOT/'qa'/'SCENES.tsv');p=a.parse_args()
    print('reachable first-choice perspectives, newly unreviewed:',*append_new(p.root,p.output))
