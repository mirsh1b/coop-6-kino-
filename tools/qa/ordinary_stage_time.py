"""Read-only, same production visibility/choice projection; count ONLY the normal auto-picked view."""
from pathlib import Path
import json,re,subprocess,sys
root=Path(__file__).resolve().parents[2];sys.path.insert(0,str(root))
from server.campaign import Campaign
from server.rules import initial_world
def git(*a):return subprocess.check_output(['git','-C',str(root),*a])
rev=git('rev-parse',sys.argv[1] if len(sys.argv)>1 else'HEAD').decode().strip()
def data(p):return json.loads(git('show',rev+':'+p))
files=set(git('ls-tree','-rz','--name-only',rev).decode().split('\0'))
# A changed local host could otherwise falsely make an old artistic snapshot look complete.
for path in ('server/campaign.py','server/rules.py'):
 if (root/path).read_bytes()!=git('show',rev+':'+path):raise SystemExit('Run at this checked-out revision; host changed: '+path)
manifest=data('story/campaign.json');scenes={}
for p in manifest['episodes']:scenes.update(data('story/'+p)['scenes'])
compiled={**manifest,'scenes':scenes};art=data('art/catalog.json')['shots'].copy()
for fn in sorted(files):
 if re.fullmatch(r'art/units/E[0-9]{2}\.json',fn):
  ep=data(fn)['shots'];assert not set(ep)&set(art);art.update(ep)
c=Campaign(compiled,data('audio/catalog.json'),data('audio/foley.json'),art,data('story/cast.json'),data('story/ranks.json'))
route=data('story/tests/routes/a.json');sid=c.start;w=initial_world();clock=0;good=0;first=None;complete=[];byep={};miss=[]
def projected(shot):
 v=shot.get('visual',{});base=v.get('modelUrl');cast=v.get('cast',[])
 if not(base in files and cast and all(a.get('modelUrl') in files for a in cast)):return False
 for path in [v.get('clipUrl'),v.get('cardUrl'),*[o.get('photoUrl')for o in v.get('portraits',[])]]:
  if path and path not in files:return False
 d=v.get('dressing',{});return not d or d.get('modelUrl')in files
def choose(shots,t):
 candidate=None
 for sh in shots:
  if sh['atMs']>t or t>sh['atMs']+sh['durationMs']:continue
  if candidate is None or(not sh.get('cameraId')and candidate.get('cameraId'))or(sh['atMs']>candidate['atMs']and not candidate.get('cameraId')):candidate=sh
 return candidate
while sid:
 w['visited'].append(sid);s=c.scenes[sid];dur=s['durationMs'];d=s.get('decision');old=dict(w['actors']);ans=route[d['key']]if d else{}
 if d:
  firstSeat='vera' if d.get('order')=='veraFirst' else 'denis'
  for seat in ('denis','vera'):
   pend={firstSeat:ans[firstSeat]}if d.get('order','parallel')!='parallel' and seat!=firstSeat else{}
   assert ans[seat] in {v['id']for v in c.options(sid,seat,w,pend,lambda p:p)['options']}
 roles=[c.project(sid,seat,w,{},lambda p:p)['shots'] for seat in ('denis','vera')]
 times=sorted({0,dur,*[x for shots in roles for q in shots for x in (q['atMs'],min(dur,q['atMs']+q['durationMs']))]});matched=0
 for a,b in zip(times,times[1:]):
  t=(a+b)/2;p=[choose(sh,t)for sh in roles];ok=all(sh and (sh.get('kind')!='stage' or projected(sh))for sh in p)
  if ok:
   for q in p:
    if q.get('url') and q['url'] not in files:ok=False
  if ok:good+=b-a;matched+=b-a
  else:
   if first is None:first=(clock+a,sid,[x.get('id')if x else'none'for x in p])
   miss.append((sid,a,b))
 byep.setdefault(sid[:3],[0,0]);byep[sid[:3]][0]+=matched;byep[sid[:3]][1]+=dur
 if matched==dur:complete.append(sid)
 clock+=dur;n=c.transition(sid,w,ans)
 if d:w['history'][d['key']]=dict(scene=sid,answers=ans,actors=old,next=n,atMs=clock)
 sid=n
print(json.dumps(dict(revision=rev,recipe='a',pairedDesignMs=clock,pairedStageMs=good,
    firstGap=first,fullyStagedOrdinaryNodes=len(complete),byChapter={k:dict(stagedMs=v[0],plannedMs=v[1]) for k,v in byep.items()},
    missingIntervals=miss,audioVisualAcceptance=False,scope='Intersection of two normal film paths, including authored inserts. No optional camera or replay is added to time.'),indent=2))
