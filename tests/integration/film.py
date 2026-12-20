"""Private QA: a continuous two-seat run through the same game and visible controls.

This never fabricates saves, scene clocks, HTTP votes or completion. It does not
invent discussion delays to lengthen a run. At the end it reports measured wall
time, including real decision handling, separately from declared media time.
"""
import argparse,asyncio,json,os,re,sys,time
from pathlib import Path
from live_decisions import request as reviewer_decision
import duo
from film_input import VoteReceipts,press_visible
ID=re.compile(r'^[A-Za-z0-9._-]{1,72}$')
SEATS=('denis','vera')
def read_plan(where):
 if where is None:return {}
 data=json.loads(where.read_text(encoding='utf-8'))
 if not isinstance(data,dict):raise ValueError('route dictionary required')
 for key,choices in data.items():
  if not ID.fullmatch(key) or not isinstance(choices,dict) or set(choices)!=set(SEATS) or not all(isinstance(v,str) and ID.fullmatch(v) for v in choices.values()):raise ValueError('route uses invalid identifiers')
 return data
def pick(options,preferred=None,last=False):
 ids=[v['id'] for v in options]
 if not ids:raise ValueError('empty decision')
 if preferred is not None and preferred not in ids:raise ValueError('planned answer is unavailable on the active path')
 return ids.index(preferred) if preferred is not None else len(ids)-1 if last else 0
async def drive(a,pages,states,report,errors,start):
 route=read_plan(getattr(a,'plan',None));last_option=getattr(a,'last_option',False)
 manual=bool(getattr(a,'live_choices',False))
 if manual and (route or last_option):raise ValueError('manual choices and a route recipe cannot be combined')
 choices={};votes=set();ordered=[];visits={};now=time.monotonic
 cut=None;inactivity=now();last_state=None;last_write=0
 phase_spent={};prev=now();prev_tag='playing'
 receipts=VoteReceipts()
 for seat,p in zip(SEATS,pages):
  p.on('response',lambda r,s=seat:receipts.observe(r,s))
  await p.evaluate('window.__qaf.running=true')
 def save(done=False):
  out={'wallSeconds':round(now()-start,2),'phaseWallSeconds':{k:round(v,2) for k,v in phase_spent.items()},'endedOnBoth':done,'chapters':sorted({sid.split('.')[0] for sid in visits}), 'cutIds':list(visits),'declaredFilmSeconds':round(sum(v/1000 for v in visits.values()),3),'decisions':choices,'route':ordered,'unseenRequestedKeys':sorted(set(route)-set(choices)),'artisticApproval':False,'choiceSource':'two independent reviewers through their visible pages' if manual else 'scripted normal inputs, no added discussion time'}
  report['film']=out
  tmp=a.output/'film-progress.tmp';tmp.write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');os.replace(tmp,a.output/'film-progress.json')
 while True:
  if errors:save();raise RuntimeError('browser runtime error while playing')
  if now()-start>a.budget_seconds:save();raise RuntimeError('active playback budget elapsed')
  # A visible click alone is not a recorded vote. The host can reject it or a
  # transport hold can begin in the gap between pointer and button handler.
  for vote,option in receipts.drain():
   if vote in votes:continue
   _,seat,key=vote
   if key not in choices:choices[key]={};ordered.append(key)
   votes.add(vote);choices[key][seat]=option;inactivity=now()
  pair=[states[s] for s in SEATS]
  tag='finished' if all(q['phase']=='finished' for q in pair) else 'hold' if any(q.get('paused') for q in pair) else 'choice' if any(q['phase']=='choice' for q in pair) else 'loading' if any(q['phase']=='loading' for q in pair) else 'playing'
  t=now();phase_spent[prev_tag]=phase_spent.get(prev_tag,0)+t-prev;prev=t;prev_tag=tag
  sid_pair=[(q.get('scene') or {}).get('id') for q in pair]
  if all(sid_pair) and sid_pair[0]==sid_pair[1] and any(q['phase'] in ('playing','choice') for q in pair):
   sid=sid_pair[0];duration=pair[0]['scene']['durationMs']
   if cut!=sid:
    cut=sid;visits.setdefault(sid,duration)
  state_key=tuple((q['sceneRev'],q['phase'],q.get('elapsedMs',0)//150,bool(q['self'].get('submitted'))) for q in pair)
  if state_key!=last_state:last_state=state_key;inactivity=now()
  target=getattr(a,'only_scene',None)
  if target and target in visits and all(x and x!=target for x in sid_pair):
   save();report['targetedReview']={'scene':target,'leftOnBoth':True,'fullRun':False};return report
  if tag=='finished':
   save(True)
   if not set(route)<=set(choices):raise RuntimeError('complete route did not visit all requested decisions')
   return report
  if (not manual or tag!='choice') and now()-inactivity>a.stall_seconds:save();raise RuntimeError('both-client route stalled without game progress')
  if now()-last_write>=4:save();last_write=now()
  for i,q in enumerate(pair):
   decision=q.get('decision');seat=SEATS[i]
   if q['phase']!='choice' or q.get('paused') or not decision or q['self'].get('submitted'):continue
   key=decision['key'];vote=(q['sceneRev'],seat,key)
   if vote in votes:continue
   p=pages[i];sheet=p.locator('#choice-sheet')
   if not await sheet.is_visible():continue  # actual reply may still be playing
   options=decision['options'];preferred=route.get(key,{}).get(seat)
   if manual:
    # Construct only after the actual player's sheet is visible; a sequential
    # partner waiting on a voice receives neither a ballot nor hidden choices.
    preferred=reviewer_decision(a.output/'role-inputs',seat,q['sceneRev'],decision)
    if preferred is None:continue
   selected=pick(options,preferred,last_option)
   receipts.expect(q['sceneRev'],seat,key,options[selected]['id'])
   # A very slow renderer can miss Playwright's two steady layout frames in
   # 3 seconds despite a button already being fully exposed and clickable.
   # The hard evidence remains the matching positive HTTP response above.
   await press_visible(p,selected,[opt['label'] for opt in options])
  await asyncio.sleep(.13)
def args():
 p=argparse.ArgumentParser();p.add_argument('--origin',required=True);p.add_argument('--build',required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--plan',type=Path);p.add_argument('--last-option',action='store_true');p.add_argument('--live-choices',action='store_true');p.add_argument('--checkpoint',type=Path);p.add_argument('--only-scene');p.add_argument('--capture',action='store_true');p.add_argument('--browser',default=os.getenv('P52_BROWSER'));p.add_argument('--width',type=int,default=1920);p.add_argument('--height',type=int,default=1080);p.add_argument('--load-timeout',type=int,default=160);p.add_argument('--stall-seconds',type=int,default=75);p.add_argument('--budget-seconds',type=int,default=3900)
 a=p.parse_args();
 if bool(a.checkpoint)!=bool(a.only_scene):p.error('a targeted session needs both a reached checkpoint and its one scene')
 a.mode='targeted film' if a.checkpoint else 'full film';a.indices=();a.film_driver=drive;return a
if __name__=='__main__':
 result=asyncio.run(duo.run(args()));z=result['film'];print('actual paired run:',len(z['chapters']),'chapters,',len(z['decisions']),'decisions,',z['wallSeconds'],'wall seconds. Never an automatic acceptance.')
