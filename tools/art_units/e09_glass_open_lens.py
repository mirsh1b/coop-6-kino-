"""E09.S04.P01: repair the near-shoulder occlusion and steep sightline.

This lens is selected only at the existing interior camera position. It keeps
all film-time, sound, choice, other camera and closed desk controls intact.
"""
from copy import deepcopy
from pathlib import Path

from e02_street_reels import load,write
from e04_reels import at
from e09_glass_stations import ROOT
from merge_unit import write as merge

SHOT='E09.S04.P01'
SOURCE='assets/visual/clips/e09_glass_p01.json'
RESULT='assets/visual/clips/e09_glass_open_d.json'


def fixed_lens(original):
    track=[(0,*original[0][1:]),(.48,3.80,-2.79,1.49,4.25,-2.77,1.21,25),
        (1.42,4.00,-2.925,1.17,4.59,-2.999,.940,26),
        (2.12,4.045,-2.948,1.16,4.615,-3.001,.925,26),
        (3.299,4.068,-2.956,1.17,4.607,-2.996,.931,26),
        # Join the listener on the cut instead of panning through his shoulder.
        (3.300,3.155,-2.417,1.543,3.847,-2.427,1.386,27),
        (4.02,3.14,-2.414,1.535,3.856,-2.421,1.399,27),
        (5.70,3.18,-2.46,1.546,3.860,-2.415,1.405,29),
        (6.82,3.25,-2.44,1.554,3.858,-2.42,1.405,28),
        (7.2,3.408,-2.46,1.55,3.87,-2.43,1.387,28),
        (8.7,*at(original,8.7))]
    return [[*row] for row in track]+[row for row in original if row[0]>8.7]


def build(root=ROOT):
    root=Path(root)
    art=deepcopy(load(root/'art/units/E09.json')['shots'][SHOT])
    clip=load(root/SOURCE)
    clip['camera'] = fixed_lens(clip['camera'])
    write(root/RESULT,clip)
    art['performances']['ID']['clip']=RESULT
    return merge(root,'E09',{'schema':1,'shots':{SHOT:art}},[SHOT],replace=True)


if __name__=='__main__':
    build()
