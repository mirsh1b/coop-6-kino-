"""Existing B outcomes only: an unstaffed reserve place and a pre-existing, filed copy.
Reuses scanned stage, role cast and sound. No written material or decision added.
"""
from pathlib import Path
from copy import deepcopy
import json
ROOT=Path(__file__).resolve().parents[2]
def rd(p):return json.loads(Path(p).read_text())
def wr(p,x):Path(p).write_text(json.dumps(x,separators=(',',':'),ensure_ascii=False)+'\n')
def make(root=ROOT,attach=False):
 root=Path(root);reg=root/'art/units/E10.json';data=rd(reg);g=data['shots'];out={}
 for new,old in [(5,3),(6,4),(9,7),(10,8)]:
  key=lambda n:f'E10.S01.P{n:02}'
  src=g[key(old)];desc=deepcopy(src);c=rd(root/src['clip']);d=old%2==1
  if old in (3,4):
   # Reserve has not arrived: neither mannequin nor proof of a successful check.
   desc['cast']=[r for r in desc['cast'] if r['role']!='reserve_lead'];c['actors'].pop('reserve_lead')
   c['props'].pop('contest_receipt_d',None)
   if d:desc['dressing']=deepcopy(g[key(1)]['dressing'])
   c['actors']['denis']['neck']=[[10,4,5,0],[12.2,5,8,-1],[15.18,17,-5,1],[18.33,11,-8,1],[19.9,8,7,-1],[21.5,4,26,-1],[23.25,8,19,1],[24.6,6,9,0],[26,6,7,0]]
   # Hold the physically empty post after the actual box gesture. The other
   # player follows the living queue, not the private table on the right.
   if d:
    c['camera']=[z for z in c['camera'] if z[0]<19]+[[19,3.39,.952,1.64,2.01,1.48,1.145,47],[20.6,3.51,1.39,1.77,4.83,4.20,1.10,37],[22.4,3.94,1.50,1.68,5.08,4.27,1.00,39],[24.65,3.85,1.78,1.81,5.18,4.25,1.04,39],c['camera'][-1]]
   else:
    last=c['camera'][-1];c['camera']=[r for r in c['camera'] if r[0]<19]+[[19.1,-.58,2.52,1.72,-2.36,2.39,.94,43],[21.2,-.68,2.82,1.72,-2.35,2.40,.95,45],[23.5,-.88,2.22,1.76,-3.22,1.75,1.38,41],last]
  else:
   # A previous written sheet is already at the visitor edge of the desk. Never animate the
   # fax extruding a *new* copy on this outcome. End on the same public sheet.
   major=c['actors']['major'];leaf=c['props']['contest_public_leaf']
   keys=[[26,.145,4.16,.905],[27.2,.145,4.16,.905],[28.3,.145,4.16,.905],[29.35,.143,4.135,.919],[30.4,.155,4.145,.955],[31.55,.168,4.17,.940],[32.22,.17,4.18,.905],[38,.17,4.18,.905]]
   leaf['transform']=[r+[0,0,0,1]for r in keys];leaf['visible']=[[26,1],[38,1]] # present on the visitor edge, no unearned fax output
   # Weight the upper body over the held edge, without dragging either planted foot.
   # The actor can then touch the sheet instead of hovering over it at full reach.
   major['drop']=[[26,-.006],[27.2,-.038],[28.2,-.131],[30.4,-.150],[32.10,-.141],[32.75,-.088],[34,-.014],[38,0]]
   major['spine']=[major['spine'][0],[27.35,12,-2,0],[28.65,19,-2,0],[30.5,23,0,0],[32.16,19,0,0],[33.5,9,0,0],major['spine'][-1]]
   h=major['hands']['l'];first=h['keys'][0];end=h['keys'][-1]
   from e05_s04_transfer_middle import pointlock
   def gripkey(k,g):return (*k,g)
   pointlock(major,'l',leaf,(-.057,-.060,.007),28.3,32.22,[gripkey(first,.21),(26.9,.12,4.035,.989,.88,.22),(27.68,.105,4.074,.943,.99,.32)],[(32.60,.101,4.134,.938,.91,.18),(33.67,.02,3.84,1.17,.65,.13),(35.7,.01,3.66,1.105,.51,.13),gripkey(end,.13)],.52)
   h['grip']=[[26,.21],[27.1,.22],[28.1,.52],[31.9,.52],[32.60,.18],[38,.13]]
   for z in c['camera']:
    if 27.1<=z[0]<=32.1:
     z[4:7]=[.17,4.15,.938]
     if not d:z[1:4]=[-1.38,4.31,1.49]
  desc['clip']=f'assets/visual/clips/e10_waiting_p{new:02}.json';wr(root/desc['clip'],c)
  out[key(new)]=desc
 if attach:
  for k,v in out.items():assert k not in g or g[k]==v;g[k]=v
  wr(reg,data)
 return out
if __name__=='__main__':make(attach=True)
