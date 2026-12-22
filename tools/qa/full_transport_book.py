"""Two real HTTP seats and real temporary on-disk saves; accelerated cinema clock.
Usage: python tools/qa/full_transport_book.py CLEAN_CHECKOUT NEW_OUTPUT_DIR
Requires development-only recipe books and the independent oracle; never bundled.
No actual A/V or frame-rate acceptance. Each result records its own commit.
"""
import json,sys,subprocess,time,traceback
from pathlib import Path
src=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]).resolve();out.mkdir(exist_ok=True,parents=True)
sys.path[:0]=[str(src),str(src/'server/tests'),str(src/'story/tests')]
from route_probe import run
from server.campaign import Campaign
rev=subprocess.check_output(['git','-C',str(src),'rev-parse','HEAD'],text=True).strip()
files={f.stem:f for folder in ('story/tests/routes','tools/qa/scene_recipes') for f in (src/folder).glob('*.json')}
std=sorted([f.stem for f in (src/'story/tests/routes').glob('*.json')]);extra=sorted(set(files)-set(std))
paths={name:json.loads(files[name].read_bytes()) for name in std+extra}
for suffix,p in [('b',['D1','V2']),('c',['D2','V1']),('d',['D2','V2'])]:
 pth=json.loads(files['a'].read_bytes());pth['E01.C01']=dict(zip(['denis','vera'],p));paths['opening-'+suffix]=pth
for name,route in paths.items():
 for ext in (False,True):
  path=out/(name+('-archive' if ext else '-standard')+'.json')
  if path.exists():
   prior=json.loads(path.read_bytes()); assert prior.get("build")==rev and prior.get("route")==name and prior.get("error") is None, "Refusing mixed builds or unreviewed failed resume"
   continue
  t=time.monotonic(); scenes=set();seats=set()
  def obs(phase,sid,role,packet,grants):
   if phase=='entrance':scenes.add(sid);seats.add(role)
  try:
   rr=run(src,route,choice_ms=0,wire_media=True,ordered_transport=True,observe=obs,extended_cut=ext)
   result={k:v for k,v in rr.items() if isinstance(v,(int,float,bool,str))};result.update(scenes=sorted(scenes),seats=sorted(seats),error=None)
  except Exception as e:result={'error':type(e).__name__+': '+str(e)[:320],'frame':traceback.extract_tb(e.__traceback__)[-1].name,'line':traceback.extract_tb(e.__traceback__)[-1].lineno,'scenes':sorted(scenes),'seats':sorted(seats)}
  result.update(build=rev,route=name,edition=('archive' if ext else 'standard'),wall=round(time.monotonic()-t,2));path.write_text(json.dumps(result,ensure_ascii=False,indent=2));print(path.name,len(scenes),result['wall'],result.get('virtualCinemaMs'),result['error'],flush=True)

failed=[p.name for p in out.glob("*.json") if json.loads(p.read_bytes()).get("error") is not None]
if failed: raise SystemExit("Failed combinations: "+", ".join(sorted(failed)))
