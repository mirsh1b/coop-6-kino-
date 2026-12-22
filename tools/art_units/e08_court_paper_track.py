"""One real sheet, a shared take and two opposed edges. Restore the rest of the film unchanged."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[2]
def smooth(t,a,b):
 u=max(0.,min(1.,(t-a)/(b-a)));return u*u*(3-2*u)
def fit(raw):
 sheet=raw['props']['night_nina_page']
 if sheet.get('courtEdge') is True:return
 assert (raw['clock'],raw['duration'])==('take',135) and [raw['camera'][i][0]for i in [0,-1]]==[45,90]
 tr=sheet['transform'];assert tr[0][0]==45 and tr[-1][0]==90
 for row in tr:
  t=row[0];w=smooth(t,45,50)*(1-smooth(t,87,90))
  if not w:continue
  # The giver turns a nearly horizontal leaf outward between the two human
  # shoulder lines. Its pencil and any role-authorised art remain one assembly.
  yaw=82+14*smooth(t,52,61)-12*smooth(t,62,69)
  row[1]=round(row[1]-.11*w,6);row[2]=round(row[2]-.040*w,6);row[3]=round(row[3]+.025*w,6)
  row[4]=round(row[4]+(-48-row[4])*w,6);row[6]=round(row[6]+((yaw-row[6]+180)%360-180)*w,6)
 prior=None
 for row in tr:
  yaw=row[6]
  if prior is not None:row[6]=round(yaw+360*round((prior-yaw)/360),6)
  prior=row[6]
 sheet['courtEdge']=True
def produce(root=ROOT):
 for role in 'mrvk':
  for part in ('2','2w'):
   p=Path(root)/f'assets/visual/clips/e08_t01_{role}_{part}.json';raw=json.loads(p.read_bytes());fit(raw)
   p.write_text(json.dumps(raw,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n')
if __name__=='__main__':
 import sys
 produce(sys.argv[1] if len(sys.argv)>1 else ROOT)
