"""One private wardrobe-neutral variation, two angles of the same role/instant.
The base actor, all other takes, scenes, cast and per-seat permissions stay as-is.
"""
import argparse,json
from pathlib import Path
from copy import deepcopy
KEYS=('E06.S02.P03','E06.S02.P04')
BASE='assets/visual/actor08.glb'
FIX='assets/visual/e06_r2_braid.glb'
def assign(unit):
 import copy
 out=copy.deepcopy(unit)
 cast=out.get('cast',[]);rows=[p for p in cast if p['role']=='asya']
 if len(rows)!=1 or rows[0]['model'] not in (BASE,FIX):raise ValueError('unexpected original actor')
 if not out.get('variantOnly') or set(out.get('performances',{}))!= {'R2'}:raise ValueError('unexpected scene grant')
 rows[0]['model']=FIX;return out
def regenerate(root):
 from merge_unit import write
 root=Path(root);file=root/'art/units/E06.json';old=json.loads(file.read_bytes());patch={k:assign(old['shots'][k]) for k in KEYS};return write(root,'E06',{'schema':1,'shots':patch},KEYS,replace=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('root',type=Path);regenerate(p.parse_args().root)
