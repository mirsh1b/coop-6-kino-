"""An opt-in Chromium exercise of the route driver, not a production movie."""
import asyncio, json, os, sys, tempfile
from pathlib import Path
from types import SimpleNamespace
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'client'))
from player_browser import host
from film import drive,duo
async def exercise():
 for ordered in (False,True):
  with host(ordered=ordered) as (origin,g), tempfile.TemporaryDirectory() as dest:
   a=SimpleNamespace(origin=origin,output=Path(dest),build='STRUCTURAL-FIXTURE',mode='full film',indices=(),browser=os.environ.get('P52_BROWSER'),capture=os.getenv('P52_QA_LIVE_REVIEW')=='1',width=640,height=360,load_timeout=30,budget_seconds=40,stall_seconds=15,plan=None,last_option=True,film_driver=drive)
   r=await duo.run(a);f=r['film']
   assert f['endedOnBoth'] and len(f['decisions'])==1 and not f['artisticApproval']
   assert set(next(iter(f['decisions'].values())))=={'denis','vera'}
   assert not r['runtimeErrors'] and json.loads((a.output/'film-progress.json').read_text())['endedOnBoth']
   if a.capture:
    assert {v['seat'] for v in r['liveReviewStreams'] if v['available']}=={'denis','vera'},r.get('liveReviewStreams')
    for role in ('denis','vera'):
     for kind in ('viewport','game-mix'):
      segment_index=a.output/'role-inputs'/role/'view'/kind/'closed.csv';assert segment_index.is_file() and segment_index.read_text().strip()
    print('Both actual isolated renderers produced independently reviewable closed viewport+game-mix segments.')
   print('actual input through two contexts; order=sequential' if ordered else 'actual input through two contexts; order=parallel',round(f['wallSeconds'],2),'s. Structural input only.')
if __name__=='__main__':asyncio.run(exercise())
