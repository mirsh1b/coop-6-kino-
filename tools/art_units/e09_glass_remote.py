"""Physically stage only the two officers who are actually on site in E09.S04."""
from copy import deepcopy
from pathlib import Path

from e02_street_reels import load
from e09_glass_stations import HEALTHY, ROOT, name
from merge_unit import write as merge


def emit(root=ROOT):
    root=Path(root)
    art=load(root/'art/units/E09.json')['shots']
    changed={}
    # The other twelve cuts already have the same guarded cast. Keep role-owned
    # cameras, audio routes, dressing and timeline identical.
    for number in (1,2,5,6,15,16):
        tag=name(number)
        position=deepcopy(art[tag])
        for entry in position['cast']:
            if entry['role'] in HEALTHY:
                previous = entry.get('when')
                allowed = HEALTHY[entry['role']]
                entry['when'] = allowed if not previous or previous==allowed else {'all':[allowed,previous]}
        changed[tag]=position
    return merge(root,'E09',{'schema':1,'shots':changed},changed,replace=True)


if __name__=='__main__':
    emit()
