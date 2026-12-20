"""Issue already-authored final pharmacy and cabin performances in the actual chapter.
The deposited master files are verified against their original producers before the
runtime gains any grant. Never replace or merge a conflicting authoring assignment.
"""
from pathlib import Path
import json
from e04_final_pharmacy import produce as pharmacy
from e04_final_cabin import produce as cabin
from merge_unit import write
ROOT=Path(__file__).resolve().parents[2]
def attach(root=ROOT,region='all'):
 root=Path(root);gr={}
 for key,source in (('pharmacy',pharmacy),('cabin',cabin)):
  if region not in ('all',key):continue
  chapter,reels=source(root)
  for path,score in reels.items():
   if json.loads((root/path).read_bytes())!=score:raise ValueError('recorded master does not match original authoring source: '+path)
  assert not(set(gr)&set(chapter['shots']));gr.update(chapter['shots'])
 if not gr:raise ValueError('unknown region')
 write(root,'E04',{'schema':1,'shots':gr},gr)
if __name__=='__main__':
 import sys
 attach(region=sys.argv[1] if len(sys.argv)>1 else 'all')
