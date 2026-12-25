"""QA-only. Two independent browser profiles, game input through visible controls, normal speed.
Only an isolated local host is accepted. No story text, nicknames/addresses or media content in the report.
"""
from __future__ import annotations
import argparse, asyncio, base64, hashlib, json, os, platform, statistics, time
from pathlib import Path
from urllib.parse import urlparse,parse_qs
from playwright.async_api import async_playwright
from native_liveness import sanitized_poll_health
from duo_start import PairedStarts
from playback_observer import WaitRuns
from frame_clock_skew import compare as compare_frames
from film_input import VoteReceipts,press_visible
ROOT=Path(__file__).resolve().parents[2]
SEATS=('denis','vera')
PERF="""(() => {const a=window.__qaf={running:false,d:[],stamps:[],time:0,last:0};function frame(t){if(a.running){if(a.last&&a.d.length<200000)a.d.push(t-a.last);a.last=t;}else a.last=0;requestAnimationFrame(frame)}requestAnimationFrame(frame);})()"""
def summary(samples):
 if not samples:return {'samples':0}
 s=sorted(samples);return {'samples':len(s),'medianMs':round(statistics.median(s),2),'p95Ms':round(s[round(.95*(len(s)-1))],2),'over100ms':sum(d>100 for d in s),'maxMs':round(max(s),2)}
def frame_segments(opening,tail):
 # None: the opening never completed. An empty list means the phase ended but
 # no RAF interval was observed. Neither outcome is evidence of smooth frames.
 if opening is None:return summary(tail),{'opening':summary(tail)}
 return summary(opening+tail),{'opening':summary(opening),'outcome':summary(tail)}
def frame_receipt(url):
 # Keep no origin, IP, cookie, cached scene identifier, arbitrary query or text.
 parsed=urlparse(url)
 if parsed.path!='/api/state':return None
 q=parse_qs(parsed.query)
 def number(k):
  v=q.get(k,[''])[0]
  return int(v) if v.isascii() and v.isdigit() and len(v)<=12 else None
 return {'rev':number('rev'),'playedMs':number('playedMs'),'recover':q.get('recover')==['1'],'fresh':q.get('fresh')==['1']}
def boundary_snapshot(d):
 rec=d.get('self',{}).get('recovery')
 return {'phase':d.get('phase'),'rev':d.get('sceneRev'),'elapsedMs':d.get('elapsedMs'),'endBarrier':bool(d.get('endBarrier')),'paused':bool(d.get('paused')),
         'reasons':[s for s in d.get('pauseReasons',[]) if s in ('background','connection','drift','media','manual','loading','recovery')],
         'recovery':{k:v for k,v in (rec or {}).items() if k in ('sceneRev','fromMs','toMs','ready') and isinstance(v,(bool,float,int))} if isinstance(rec,dict) else None}
def engine_report(raw):
 allowed={'stageBackend','stageQuality','stageBuffer','stageFrameCount','stageCalls','stageTriangles','stagePoseMaxMs','stageSubmitMaxMs','stageSampleCount'}
 return {'geometry':{k:str(v)[:48] for k,v in (raw.get('geometry') or {}).items() if k in allowed},
         'renderWindows':[{k:v for k,v in m.items() if k in ('rev','kind','width','height','backend','n','fps','p95','max','over100','windowMs') and isinstance(v,(str,float,int))} for m in raw.get('windows',[])][-300:]}

async def run(a):
 origin=a.origin.rstrip('/');u=urlparse(origin)
 if u.scheme!='http' or u.hostname not in ('127.0.0.1','localhost','::1') or u.path or u.query or u.fragment:raise ValueError('Run against the isolated QA host only, never on a live session.')
 if a.output.exists() and any(a.output.iterdir()):raise ValueError('fresh empty output directory required')
 a.output.mkdir(parents=True,exist_ok=True)
 raster=getattr(a,'raster',None);rasters={SEATS[0]:raster,SEATS[1]:getattr(a,'peer_raster',None) or raster}
 if any(rasters.values()) and getattr(a,'checkpoint',None):raise ValueError('explicit raster is selected via a fresh lobby only')
 report={'build':a.build,'mode':a.mode,'requestedRasterBySeat':{s:v or 'unchanged' for s,v in rasters.items()},'resolution':[a.width,a.height],'os':platform.platform(),'actualRate':1,'capture':bool(a.capture),'route':list(a.indices),'observations':{},'soundJudgment':'not reviewed','visualJudgment':'not reviewed'}
 if a.capture:report['captureReferenceEpochMs']=round(time.time()*1000)
 review_tasks=[];review_closed=asyncio.Event()
 host_watch=None;reaction_lag={}
 if getattr(a,'native_diagnostics',False):
  from native_liveness import HostHeartbeat,ResponseLag
  host_watch=HostHeartbeat(origin);host_watch.__enter__();reaction_lag={seat:ResponseLag() for seat in SEATS}
 contexts=[];browsers=[];pages=[];last={};errors=[];recordings={};tasks=set();firstSeen={};transitions={s:[] for s in SEATS};role_scene_cache={s:{} for s in SEATS};sent_ack={s:[] for s in SEATS};last_true_ack={s:[] for s in SEATS};incoming={s:[] for s in SEATS}
 starts=PairedStarts();votes=VoteReceipts();native_smoke=a.mode=='first';report['smokeStep']='join'
 waits={s:WaitRuns() for s in SEATS} if native_smoke else {};opening_frames={}
 trace_enabled=bool(host_watch and native_smoke and not getattr(a,'film_driver',None));trace_name='opening';trace_from=0
 async def seal_trace(next_name=None):
  nonlocal trace_name,trace_from
  if not trace_enabled or not trace_name:return
  end=round(time.time()*1000)
  async def read(p):
   try:
    data=await asyncio.wait_for(p.evaluate('window.__p52TakeFrameTrace?.()'),6)
    if not isinstance(data,dict):raise ValueError('no trace')
    data['samples']=[x for x in data['samples'] if trace_from<=x[0]<=end];return dict(data,available=True)
   except Exception:return {'samples':[],'available':False}
  traces=await asyncio.gather(*(read(p) for p in pages[:2]))
  while len(traces)<2:traces.append({'samples':[],'available':False})
  out=compare_frames(*traces);out['readable']=[v['available'] for v in traces]
  report.setdefault('pairedDisplayedCursor',{})[trace_name]=out;trace_name=next_name;trace_from=end
 receipt_runs={};receipt_journals={};request_handlers=[]
 if a.capture:
  # Offline QA metadata only. Never retain the URL or any grant/token.
  import sys
  sys.path.insert(0,str(ROOT/'tools/qa'))
  from presentation_receipts import ReceiptRuns,ReceiptJournal
  header={k:report[k] for k in ('build','resolution','actualRate','capture','captureReferenceEpochMs')}
  header.update(initialScene=getattr(a,'only_scene',None),status='recording started; no completion claim')
  (a.output/'capture-start.json').write_text(json.dumps(header,separators=(',',':')))
  receipt_journals={seat:ReceiptJournal(a.output/seat/'observed-ACK.jsonl') for seat in SEATS}
  receipt_runs={seat:ReceiptRuns() for seat in SEATS}
 async with async_playwright() as pw:
  def outgoing(req,seat):
   entry=frame_receipt(req.url)
   if entry is not None:
    entry=dict(entry,observedRequestEpochMs=round(time.time()*1000));sent_ack[seat]=(sent_ack[seat]+[entry])[-6:]
    if receipt_runs:
     values=(entry['rev'],entry['playedMs'],entry['observedRequestEpochMs'])
     receipt_runs[seat].add(*values);receipt_journals[seat].add(*values)
    if entry['rev'] is not None and entry['playedMs'] is not None:last_true_ack[seat]=(last_true_ack[seat]+[entry])[-6:]
  async def observe(r,seat):
   if '/api/' not in r.url or r.status!=200:return
   received_epoch=time.time()*1000
   try:data=await r.json()
   except Exception:return
   if 'self' not in data or data['self'].get('role')!=seat:return
   if host_watch:reaction_lag[seat].observe(data.get('serverTimeMs'),received_epoch,time.time()*1000)
   tag=data.get('sceneTag')
   if tag:
    key=(tag,data.get('sceneRev'),data['self'].get('character'));bag=role_scene_cache[seat]
    if data.get('scene') is not None:
     if len(bag)>=8 and key not in bag:bag.clear()
     bag[key]=data['scene']
    elif data.get('sceneUnchanged'):
     if key not in bag:return
     data=dict(data,scene=bag[key])
   prior=last.get(seat,{})
   if (data.get('rev',0),data.get('serverTimeMs',0))<(prior.get('rev',0),prior.get('serverTimeMs',0)):return
   if native_smoke:
    starts.observe(seat,data)
    if report['smokeStep'] not in ('connection-hold','reconnect'):waits[seat].observe(data)
   last[seat]=data;incoming[seat]=(incoming[seat]+[boundary_snapshot(data)])[-6:]
   entry=(data.get('phase'),bool(data.get('paused')),tuple(data.get('pauseReasons',())),data.get('sceneRev'))
   if not transitions[seat] or transitions[seat][-1]['key']!=entry:
    transitions[seat].append({'key':entry,'elapsedMs':round(data.get('elapsedMs',0)),'observedEpochMs':round(time.time()*1000)})
    if len(transitions[seat])>200:transitions[seat].pop(0)
   if data.get('phase')=='playing' and not data.get('paused') and data.get('scene'):
    firstSeen.setdefault((data['scene']['id'],seat),round(time.time()*1000))
  def task(c):
   t=asyncio.create_task(c);tasks.add(t);t.add_done_callback(tasks.discard)
  try:
   for seat in SEATS:
    args=['--disable-dev-shm-usage','--enable-unsafe-swiftshader','--disable-backgrounding-occluded-windows','--disable-renderer-backgrounding']
    if os.name=='nt' and os.environ.get('P52_QA_WINDOWS_WARP')=='1':
     args+=['--use-gl=angle','--use-angle=d3d11-warp','--ignore-gpu-blocklist']
    if getattr(a,'isolated_contexts',False) and browsers:b=browsers[0]
    else:
     b=await pw.chromium.launch(headless=True,executable_path=a.browser,args=args);browsers.append(b)
    report['harnessTopology']={'sharedBrowserProcess':bool(getattr(a,'isolated_contexts',False)),'separateStorageAndRoles':True,'physicalDevices':False}
    if not report.get('browser'):report['browser']=b.version
    w,h=a.width,a.height
    options=dict(viewport={'width':w,'height':h},device_scale_factor=1,locale='ru-RU')
    checkpoint=getattr(a,'checkpoint',None)
    if checkpoint:
     meta=json.loads((checkpoint/'checkpoint.json').read_text())
     if meta.get('build')!=a.build or meta.get('scene')!=getattr(a,'only_scene',None) or meta.get('retailReopenAtMs')!=[0,0]:raise ValueError('checkpoint does not match the game copy or target')
     options['storage_state']=str(checkpoint/(seat+'.json'))
    if a.capture:options.update(record_video_dir=str(a.output/seat),record_video_size={'width':w,'height':h})
    c=await b.new_context(**options);contexts.append(c)
    await c.add_init_script(script=PERF)
    if host_watch:await c.add_init_script(path=ROOT/'tests/integration/poll_liveness.js')
    if trace_enabled:await c.add_init_script(path=ROOT/'tests/integration/frame_clock_probe.js')
    if a.capture:
     stamp=(ROOT/'tools/qa/sync_stamp.js').read_text(encoding='utf-8').replace('__EPOCH__',str(report['captureReferenceEpochMs']));await c.add_init_script(script=stamp)
     p=a.output/seat;p.mkdir(parents=True,exist_ok=True)
     cap=ROOT/'tools/audio/qa-capture.mjs'
     if not cap.is_file():raise RuntimeError('QA audio capture helper has not arrived; omit capture only for a separate performance run.')
     def chunk(data,_seat=seat):
      # A function, not expose_binding: no Playwright source/identities retained.
      file=a.output/_seat/'game-mix.webm'
      if data.get('kind')=='chunk':
       with file.open('ab') as out:out.write(base64.b64decode(data['base64'],validate=True))
      else:
       with (a.output/_seat/'audio-clock.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps({k:data.get(k) for k in ('kind','t0EpochMs','observedEpochMs','eventTimeMs','seq','mime')})+'\n')
     await c.expose_function('__p52AudioChunk',chunk);await c.add_init_script(path=cap)
    if a.capture and getattr(a,'film_driver',None):
     # Only observe this profile's two already-recorded sources. The reviewers
     # never receive a merged folder or cross-seat link.
     from importlib.util import spec_from_file_location,module_from_spec
     loader=spec_from_file_location('p52_review_stream',ROOT/'tools/qa/reviewer_stream.py');mod=module_from_spec(loader);loader.loader.exec_module(mod)
     review_tasks.append(asyncio.create_task(mod.follow(a.output,seat,review_closed)))
    p=await c.new_page();pages.append(p)
    on_request=lambda r,s=seat:outgoing(r,s)
    p.on('request',on_request);request_handlers.append((p,on_request))
    p.on('response',lambda r,s=seat:task(observe(r,s)))
    if native_smoke:p.on('response',lambda r,s=seat:votes.observe(r,s))
    p.on('pageerror',lambda e,s=seat:errors.append([s,type(e).__name__,hashlib.sha256(str(e).encode()).hexdigest()[:12]]))
    await p.goto(origin,wait_until='domcontentloaded')
    if not checkpoint:
     if rasters[seat]:
      control=p.locator('#lobby-render-mode');await control.wait_for(state='attached',timeout=8000)
      if not await control.is_visible():
       details=p.locator('details').filter(has=control).locator('summary').first
       if await details.is_visible():await details.click()
      await control.wait_for(state='visible',timeout=8000)
      if await control.select_option(rasters[seat])!=[rasters[seat]]:raise RuntimeError('requested lobby raster unavailable')
     await p.locator('#nick').fill('QA '+seat);await p.locator('label.seat').filter(has=p.locator('input[value="'+seat+'"]')).click()
     await p.locator('#join').click()
   if getattr(a,'checkpoint',None):
    for p in pages:
     button=p.locator('#hold-button');await button.wait_for(state='visible',timeout=25000)
     label=(await button.inner_text()).lower()
     if not any(w in label for w in ('звук','продолж','вернуть')):raise ValueError('unexpected saved-game entry control')
     await button.click(timeout=6500)
   async def wait_for(pred,t,label):
    end=time.monotonic()+t
    while time.monotonic()<end:
     if errors:raise RuntimeError('browser runtime error')
     if all(s in last for s in SEATS) and pred():return
     await asyncio.sleep(.15)
    raise RuntimeError(label)
   await wait_for(lambda:all(last[s].get('self',{}).get('role')==s and last[s].get('partner',{}).get('role')!=s for s in SEATS),30,'independent seats not established')
   report['twoIndependentSeats']=True
   if a.mode=='lobby':
    if a.capture:await asyncio.sleep(2.5)
    return report
   report['smokeStep']='first-playing'
   if native_smoke:
    await wait_for(lambda:starts.common(SEATS,last),a.load_timeout,'no independent playing evidence for common first scene')
    initial=starts.common(SEATS,last)
   else:
    await wait_for(lambda:all(last[s]['phase']=='playing' and last[s].get('scene') and not last[s]['paused'] for s in SEATS),a.load_timeout,'two scenes did not load')
   if any(rasters.values()):
    for p,s in zip(pages,SEATS):
     if not rasters[s]:continue
     expected='high' if rasters[s]=='native' else 'smooth'
     await p.locator(f'#stage[data-stage-quality="{expected}"][data-stage-frame-count]:not([data-stage-frame-count="0"])').wait_for(state='visible',timeout=10000)
     size=await p.locator('#stage').evaluate('(e)=>[e.width,e.height]')
     report.setdefault('verifiedRaster',{})[s]={'quality':expected,'buffer':size}
   start=time.monotonic();report['initialScene']=last[SEATS[0]]['scene']['id']
   if getattr(a,'film_driver',None):
    return await a.film_driver(a,pages,last,report,errors,start)
   for p in pages:await p.evaluate('window.__qaf.running=true')
   if getattr(a,'peer_jitter',False):
    from peer_network import exercise
    await asyncio.sleep(1);await seal_trace('asymmetricPeerNetwork');report['smokeStep']='peer-network-profile'
    peer=pages[1];seen=set();finished=set();failed=set();phase0=last[SEATS[1]].get('phase')
    def sent(req):
     if urlparse(req.url).path=='/api/state':seen.add(req)
    def done(req):
     if req in seen:finished.add(req)
    def lost(req):
     if req in seen:failed.add(req)
    for event,cb in (('request',sent),('requestfinished',done),('requestfailed',lost)):peer.on(event,cb)
    try:
     session=await contexts[1].new_cdp_session(peer);profile=await exercise(session)
     profile['stateRequests']={'started':len(seen),'finished':len(finished),'failed':len(failed),'pending':len(seen-finished-failed)}
     profile['phaseAtEdges']=[phase0,last[SEATS[1]].get('phase')];report['peerNetworkScenario']=profile
    finally:
     for event,cb in (('request',sent),('requestfinished',done),('requestfailed',lost)):peer.remove_listener(event,cb)
    await seal_trace('afterPeerNetwork')
   report['smokeStep']='first-choice'
   await wait_for(lambda:all(last[s]['phase']=='choice' and last[s].get('decision') for s in SEATS),a.scene_timeout,'no first real decision')
   # Seal each page's opening measurements *before* an optional disconnect/reload.
   # A new document has a new rAF probe and performance timeline.
   async def seal_opening(p,seat):
    raw=await p.evaluate("""() => {const a=window.__qaf;a.running=false;a.last=0;
     return {samples:a.d.splice(0),geometry:{...document.querySelector('#stage')?.dataset},
             windows:performance.getEntriesByName('p52:render-window').map(x=>x.detail)};}""")
    opening_frames[seat]=raw['samples'];recordings[seat]=summary(raw['samples'])
    report.setdefault('rafBySegment',{}).setdefault(seat,{})['opening']=recordings[seat]
    report.setdefault('openingEngine',{})[seat]=engine_report(raw)
   await asyncio.gather(*(seal_opening(p,s) for p,s in zip(pages,SEATS)))
   await seal_trace('choiceToOutcome')
   key=last[SEATS[0]]['decision']['key']
   if not all(last[s]['decision']['key']==key for s in SEATS):raise RuntimeError('mismatched decision')
   report['choiceKey']=key
   for i,(p,s) in enumerate(zip(pages,SEATS)):
    report['smokeStep']='visible-vote-'+s
    q=last[s];opts=q['decision']['options'];idx=a.indices[i]
    if not 0<=idx<len(opts):raise RuntimeError('invalid visible answer index')
    token=(q['sceneRev'],s,key);votes.expect(*token,opts[idx]['id'])
    stop=time.monotonic()+min(30,a.scene_timeout)
    while time.monotonic()<stop:
     if errors:raise RuntimeError('browser runtime error')
     if await press_visible(p,idx,[o['label'] for o in opts]):break
     await asyncio.sleep(.15)
    else:raise RuntimeError('no exposed answer and confirmation controls')
    # Never repeat a submitted click. Only a positive reply to the matching
    # native UI action proves receipt, not pointer motion or the probe itself.
    report['smokeStep']='vote-ack-'+s
    await wait_for(lambda:token in votes.seen,15,'native vote did not receive a matching host receipt')
    report.setdefault('acceptedInputs',[]).append(s)
    if i==0:
     report['smokeStep']='first-voter-barrier'
     await wait_for(lambda:last[s]['self']['submitted'] and last[SEATS[1]]['phase']=='choice',10,'first confirmation barrier failure')
   report['smokeStep']='outcome-playing'
   await wait_for(lambda:starts.common(SEATS,last,after=initial),a.load_timeout,'selected outcome failed to start')
   outcome=last[SEATS[0]]['scene']['id']
   if last[SEATS[1]]['scene']['id']!=outcome:raise RuntimeError('views diverged after resolution')
   report['outcomeCode']=outcome
   if a.reconnect:
    await seal_trace('forcedOutage')
    report['smokeStep']='connection-hold'
    for w in waits.values():w.cut()
    await contexts[1].set_offline(True)
    try:await wait_for(lambda:last['denis'].get('paused') and 'connection' in last['denis'].get('pauseReasons',[]),15,'disconnect was not globally paused')
    finally:await contexts[1].set_offline(False)
    report['smokeStep']='reconnect'
    baseline={s:last[s]['serverTimeMs'] for s in SEATS}
    await seal_trace('rejoin') # harvest both old documents before replacing one
    await pages[1].reload(wait_until='domcontentloaded')
    deadline=time.monotonic()+a.load_timeout
    while time.monotonic()<deadline:
     recovered=starts.common(SEATS,last,after=initial,minimum=baseline)==(outcome,last[SEATS[0]]['sceneRev'])
     if recovered:break
     btn=pages[1].locator('#hold-button')
     if await btn.is_visible():
      label=(await btn.text_content() or '').lower()
      if 'звук' in label or 'продолж' in label or 'вернуть' in label:
       try:await btn.click(timeout=1000)
       except Exception:pass
     await asyncio.sleep(.2)
    else:raise RuntimeError('same seat did not resume the saved outcome')
    report['reloadAndRealDisconnect']='same seat and outcome recovered after common hold'
   await seal_trace('outcome')
   report['smokeStep']='outcome-sample'
   for p in pages:await p.evaluate('window.__qaf.running=true')
   await asyncio.sleep(a.outcome_seconds)
   for p in pages:await p.evaluate('window.__qaf.running=false')
   report['smokeStep']='complete'
   report['wallClockSecondsFromFirstScene']=round(time.monotonic()-start,2)
   for sid in (report['initialScene'],outcome):
    times=[firstSeen.get((sid,s)) for s in SEATS]
    if all(times):report['observations'][sid]={'firstStateObservedSkewMs':abs(times[1]-times[0]),'meaning':'network observation, not displayed-frame skew'}
   return report
  finally:
   await seal_trace()
   for p,seat in zip(pages,SEATS):
    if host_watch:
     try:report.setdefault('browserLiveness',{})[seat]=await asyncio.wait_for(p.evaluate('window.__nativeLiveness?.()'),6)
     except Exception:report.setdefault('browserLiveness',{})[seat]={'noTimelyBrowserResponse':True}
     try:report.setdefault('pollLiveness',{})[seat]=sanitized_poll_health(await asyncio.wait_for(p.evaluate('window.p52PollHealth?.()'),5))
     except Exception:report.setdefault('pollLiveness',{})[seat]={'available':False}
    try:
     if a.capture:
      captureState=await p.evaluate('window.__p52StopAudio?.()');report.setdefault('audioCapture',{})[seat]=captureState
      if not captureState or captureState.get('lost',0) or not captureState.get('rawBytes'):errors.append([seat,'captureIncomplete'])
     tail=await p.evaluate('window.__qaf.d')
     if native_smoke and not getattr(a,'film_driver',None):
      recordings[seat],segments=frame_segments(opening_frames.get(seat),tail);report.setdefault('rafBySegment',{})[seat]=segments
     else:recordings[seat]=summary(tail)
     raw=await p.evaluate("({health:window.p52PollHealth?.(),geometry:{...document.querySelector('#stage')?.dataset},windows:performance.getEntriesByName('p52:render-window').map(x=>x.detail)})")
     report.setdefault('engine',{})[seat]=engine_report(raw)
     if os.name=='nt' and os.environ.get('P52_QA_WINDOWS_WARP')=='1':
      # Known categories only, never export a browser fingerprint.
      backend=await p.evaluate('''() => {const g=document.querySelector('#stage')?.getContext('webgl2');const e=g?.getExtension('WEBGL_debug_renderer_info');const s=e?g.getParameter(e.UNMASKED_RENDERER_WEBGL):'';return /Basic Render Driver|WARP/i.test(s)?'Microsoft WARP':/SwiftShader/i.test(s)?'SwiftShader':'other or unavailable'}''')
      report.setdefault('adapter',{})[seat]=backend
     if not host_watch:report.setdefault('pollLiveness',{})[seat]=sanitized_poll_health(raw.get('health'))
    except Exception:pass
   if host_watch:
    host_watch.__exit__(None,None,None);report['hostLiveness']=host_watch.result();report['callbackLag']={k:v.result() for k,v in reaction_lag.items()}
   # Close observations before sealing journals; the second context can still poll while the first closes.
   for page,callback in request_handlers:page.remove_listener('request',callback)
   if tasks:await asyncio.gather(*list(tasks),return_exceptions=True)
   for seat,ledger in receipt_runs.items():
    receipt_journals[seat].close()
    (a.output/seat/'reported-presentation.json').write_text(json.dumps(ledger.export(),separators=(',',':')))
   if waits:report['observedWaits']={s:w.result() for s,w in waits.items()}
   report['lastNonemptyFrameClaims']=last_true_ack;report['lastSentFrameClaims']=sent_ack;report['lastBoundaries']=incoming;report['phaseChanges']=transitions;report['frameIntervals']=recordings;report['runtimeErrors']=errors
   report['lastState']={s:{k:v for k,v in last.get(s,{}).items() if k in ('phase','paused','sceneRev','elapsedMs','pauseReasons')} for s in SEATS}
   for c in contexts:await c.close()
   for b in browsers:await b.close()
   review_closed.set()
   if review_tasks:report['liveReviewStreams']=await asyncio.gather(*review_tasks,return_exceptions=False)
   (a.output/'technical.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')

def args():
 p=argparse.ArgumentParser();p.add_argument('--origin',required=True);p.add_argument('--build',required=True);p.add_argument('--mode',choices=('lobby','first'),default='first')
 p.add_argument('--peer-jitter',action='store_true',help='after real first play, perturb only peer Chromium latency and briefly take it offline');p.add_argument('--peer-raster',choices=('native','smooth'),help='optional override for the second physical role');p.add_argument('--raster',choices=('native','smooth'),help='select each real lobby control; omit to test the default without a settings change');p.add_argument('--isolated-contexts',action='store_true');p.add_argument('--native-diagnostics',action='store_true');p.add_argument('--output',type=Path,required=True);p.add_argument('--browser',default=os.getenv('P52_BROWSER'));p.add_argument('--indices',nargs=2,type=int,default=(0,0));p.add_argument('--load-timeout',type=int,default=90);p.add_argument('--scene-timeout',type=int,default=120);p.add_argument('--outcome-seconds',type=float,default=8);p.add_argument('--width',type=int,default=1280);p.add_argument('--height',type=int,default=720);p.add_argument('--capture',action='store_true');p.add_argument('--reconnect',action='store_true');return p.parse_args()
if __name__=='__main__':
 result=asyncio.run(run(args()));print('two independent game clients:',result.get('twoIndependentSeats'), 'mode:',result['mode'],'outcome:',result.get('outcomeCode','not tested'))
