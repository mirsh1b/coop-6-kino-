"""One real ×1 pair through uninterrupted chapters. Record original per-seat
viewport and game mix once. No game code, timer, restore, state endpoint or
button click is replaced. Group boundaries are inferred only from actual seats.
"""
import argparse,asyncio,contextlib,json,sys,tempfile,threading,time,subprocess
from pathlib import Path
from types import SimpleNamespace
def js(v):return json.dumps(v,ensure_ascii=False,separators=(',',':'))
class Intervals:
 def __init__(self,out):self.out=out;self.data={s:{} for s in ('denis','vera')};self.by_rev={s:{} for s in self.data};self.last={}
 def record(self,seat,q):
  sid=(q.get('scene') or {}).get('id');rev=q.get('sceneRev');t=round(time.time()*1000)
  if not sid or not isinstance(rev,int):return
  self.by_rev[seat][rev]=sid;d=self.data[seat].setdefault(sid,{'scene':sid,'sceneRev':rev,'durationMs':q['scene']['durationMs'],'firstObservedEpochMs':t,'firstPlayingEpochMs':None,'lastObservedEpochMs':t,'maxHostElapsedMs':0,'maxPublishedClientFrameMs':None,'distinctAdvancingFrameClaims':0,'lastFrameClaimEpochMs':None,'phaseCounts':{}})
  if d['sceneRev']!=rev:raise ValueError('reentered scene; separate review identities required')
  d['lastObservedEpochMs']=t;d['maxHostElapsedMs']=max(d['maxHostElapsedMs'],q.get('elapsedMs',0));phase=q['phase'];tag='hold' if q.get('paused') else phase
  if self.last.get(seat)!=(sid,tag):d['phaseCounts'][tag]=d['phaseCounts'].get(tag,0)+1;self.last[seat]=(sid,tag)
  if phase=='playing' and not q.get('paused') and d['firstPlayingEpochMs'] is None:d['firstPlayingEpochMs']=t
 def frame(self,role,v):
  if not v or not isinstance(v['playedMs'],int):return
  sid=self.by_rev[role].get(v['rev']);d=self.data[role].get(sid)
  if not d:return
  actual=v['playedMs'];old=d['maxPublishedClientFrameMs']
  if old is None or actual>old:d['maxPublishedClientFrameMs']=actual;d['distinctAdvancingFrameClaims']+=1;d['lastFrameClaimEpochMs']=round(time.time()*1000)
 def save(self):
  for s,rows in self.data.items():
   out=self.out/s;out.mkdir(exist_ok=True,parents=True);p=out/'role-intervals.json';tmp=p.with_suffix('.next');tmp.write_text(js({'seat':s,'source':'periodic actual host states plus only this real client presented-frame requests; epoch is capture-clock coordinate, not video PTS','scenes':list(rows.values())})+'\n');tmp.replace(p)
def run(args):
 root=args.root.resolve();out=args.output.resolve();assert not out.exists() and root not in out.parents and out!=root
 sys.path[:0]=[str(root),str(root/'tools/qa'),str(root/'tests/integration')]
 import duo,film
 from checkpoint_pair import private_profiles
 from checkpoint_preflight import prepare
 from server.game import Game
 from server.campaign import Campaign
 from server.main import LANServer
 from server.store import SaveStore
 sha=subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip();assert sha.startswith(args.sha) and len(args.sha)>=7
 assert not subprocess.check_output(['git','-C',str(root),'status','--porcelain','--','server','client','story','assets','shared','audio','art/units','art/catalog.json'])
 # Older clean checkout has no opt-out for making duplicate review segments.
 # Disable ONLY this private recorder fan-out (not software under test).
 text=Path(duo.__file__).read_text();old="if a.capture and getattr(a,'film_driver',None):"
 if old in text:
  assert text.count(old)==1;ns=dict(duo.__dict__);exec(compile(text.replace(old,"if a.capture and getattr(a,'live_segments',True) and getattr(a,'film_driver',None):"),duo.__file__,'exec'),ns);duo_run=ns['run']
 else:duo_run=duo.run
 planpath=root/'story/tests/routes'/(args.recipe+'.json')
 if not planpath.is_file():planpath=root/'tools/qa/scene_recipes'/(args.recipe+'.json')
 route=film.read_plan(planpath);assert route
 monitoring=Intervals(out)
 async def drive(a,pages,states,report,errors,start):
  # duo has just waited for actual readiness on *both* independent pages.
  # Original drive stops only AFTER a real shared transition away from this
  # last scene. Starting the route is NOT counted as visiting the endpoint.
  if report['initialScene']!=args.start:raise ValueError('unexpected actual starting scene')
  a.only_scene=args.end
  for role,page in zip(duo.SEATS,pages):
   monitoring.record(role,states[role])
   page.on('request',lambda r,s=role:monitoring.frame(s,duo.frame_receipt(r.url)))
  async def watch():
   last=0
   while True:
    for s in duo.SEATS:monitoring.record(s,states[s])
    if time.monotonic()-last>1:monitoring.save();last=time.monotonic()
    if (out/'stop-requested').is_file():errors.append(['observer','RequestedStop','stop-marker']);return
    await asyncio.sleep(.075)
  watch_task=asyncio.create_task(watch())
  try:return await film.drive(a,pages,states,report,errors,start)
  finally:
   watch_task.cancel()
   with contextlib.suppress(asyncio.CancelledError):await watch_task
   for s in duo.SEATS:monitoring.record(s,states[s])
   monitoring.save();report['blockReview']={'start':args.start,'lastRequested':args.end,'advanceStop':'last requested scene is left on both real clients','accepted':False,'originalOnly':True}
 with contextlib.ExitStack() as stack:
  if args.start=='E01.S01':
   temp=stack.enter_context(tempfile.TemporaryDirectory(prefix='p52-real-group-'));game=Game(Campaign.from_disk(root),SaveStore(Path(temp)),root/'assets',extended_cut=args.extended_cut);ready=None
  else:
   ready=stack.enter_context(prepare(root,args.start,args.recipe,extended_cut=args.extended_cut));game=ready.game
  assert args.start in game.c.scenes and args.end in game.c.scenes
  server=stack.enter_context(LANServer(('127.0.0.1',0),root,game));thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
  try:
   origin=f'http://127.0.0.1:{server.server_port}';profiles=stack.enter_context(private_profiles(ready,origin,sha,args.start)) if ready else None
   p=SimpleNamespace(origin=origin,output=out,build=sha,browser=args.browser,only_scene=args.start if ready else None,checkpoint=profiles,width=1280,height=720,capture=True,native_diagnostics=True,mode='uninterrupted chapter group',indices=(),film_driver=drive,live_segments=False,last_option=False,live_choices=args.live_choices,plan=None if args.live_choices else planpath,budget_seconds=args.budget_seconds,load_timeout=args.load_timeout,stall_seconds=args.stall_seconds)
   result=asyncio.run(duo_run(p))
  finally:server.shutdown();thread.join(2)
 if not (result.get('targetedReview',{}).get('leftOnBoth') or result.get('film',{}).get('endedOnBoth')):raise RuntimeError('incomplete group')
 print('Real pair crossed the requested group. No automatic artistic acceptance.')
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,required=True);p.add_argument('--sha',required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--browser',required=True);p.add_argument('--start',required=True);p.add_argument('--end',required=True);p.add_argument('--recipe',default='a');p.add_argument('--extended-cut',action='store_true');p.add_argument('--live-choices',action='store_true');p.add_argument('--budget-seconds',type=int,default=1250);p.add_argument('--load-timeout',type=int,default=90);p.add_argument('--stall-seconds',type=int,default=45);run(p.parse_args())
