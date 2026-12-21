"""Merge only explicitly named host alternatives into six already-authored shot IDs.
Never replace a neighbour's base or its existing alternatives."""
from pathlib import Path
import json
from e02_street_reels import load,write
IDS={f'E10.S04.P{n:02}'for n in range(1,7)}
def install(root,rows):
 p=Path(root)/'art/units/E10.json';data=load(p)
 for sid,alts in rows.items():
  if sid not in IDS or sid not in data['shots']:raise ValueError('invalid shot for family alternative')
  base=data['shots'][sid]
  if base.get('familyCallCut')!='home_denis':raise ValueError('not an existing call')
  tab=base.setdefault('callTakes',{})
  for key,val in alts.items():
   if key in tab and val!=tab[key]:raise ValueError('existing call material differs')
   tab[key]=val
 write(p,data)
if __name__=='__main__':
 import argparse
 q=argparse.ArgumentParser();q.add_argument('input',type=Path);q.add_argument('--root',type=Path,default=Path('.'));a=q.parse_args();install(a.root,load(a.input))
