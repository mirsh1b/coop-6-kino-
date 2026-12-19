"""Enumerate finite, reachable *film projections*. Does not approve any scene.
Separate final statistics, actual display, switching paths and human listening are still required.
Every representative includes a replayable route. Stop with incomplete=True at the state cap.
"""
from __future__ import annotations
import argparse, csv, hashlib, io, itertools, json, os, sys, tempfile
from collections import defaultdict, deque
from copy import deepcopy
from functools import lru_cache
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
ROLES=("denis","vera")
COLS='scene variant view build route mode faultAt expected observed owner cause fixCommit retest reviewer status'.split()
def stable(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)
def material_grant(root):
 # The live tickets are intentionally unique per browser. The QA projection uses
 # the same host permissions but identifies the selected bytes instead of a URL.
 base=(Path(root)/'assets').resolve()
 @lru_cache(None)
 def grant(path):
  if not isinstance(path,str) or not path.startswith('assets/'):raise ValueError('invalid QA media path')
  file=(Path(root)/path).resolve()
  if not file.is_relative_to(base):raise ValueError('unconfined QA media path')
  return {'path':path,'sha256':hashlib.sha256(file.read_bytes()).hexdigest() if file.is_file() else 'MISSING'}
 return grant

def authored_refs(value,flags,eids):
 if isinstance(value,dict):
  eq=value.get('eq')
  if isinstance(eq,list) and eq and isinstance(eq[0],str) and eq[0].startswith('flag.'):flags.add(eq[0][5:])
  if isinstance(value.get('ref'),str) and value['ref'].startswith('flag.'):flags.add(value['ref'][5:])
  for e in value.get('events',[]) if isinstance(value.get('events'),list) else []:
   if isinstance(e,dict) and 'id'in e:eids.add(e['id'])
  for v in value.values():authored_refs(v,flags,eids)
 elif isinstance(value,list):
  for v in value:authored_refs(v,flags,eids)
def choices(c,sid,w,grant):
 d=c.scenes[sid].get('decision')
 if not d:return [({},None)]
 order=d.get('order','parallel');first='vera' if order=='veraFirst' else 'denis';second='vera' if first=='denis' else 'denis'
 pairs=[]
 for f in c.options(sid,first,w,{})['options']:
  pending={first:f['id']}
  others=c.options(sid,second,w,pending if order!='parallel' else {},grant)
  for s in others['options']:pairs.append(({first:f['id'],second:s['id']},others if order!='parallel' else None))
 return pairs
def analyze(root,limit=50000):
 root=Path(root).resolve();sys.path.insert(0,str(root))
 from server.campaign import Campaign
 from server.rules import initial_world
 import server.campaign
 if not Path(server.campaign.__file__).resolve().is_relative_to(root):raise ValueError('QA must import the host belonging to this snapshot')
 c=Campaign.from_disk(root);scenes=c.scenes;active=set();grant=material_grant(root)
 # Bound the context to the runtime source actually measured. A matching shot
 # with a changed renderer can never inherit a signoff from this inventory.
 h=hashlib.sha256()
 for prefix,pattern in (('server','*.py'),('client','**/*.mjs'),('client','*.css'),('client','*.html'),('assets/visual','*.mjs')):
  for f in sorted((root/prefix).glob(pattern)):
   h.update(str(f.relative_to(root)).encode());h.update(b'\0');h.update(hashlib.sha256(f.read_bytes()).digest())
 runtime_digest=h.hexdigest()
 @lru_cache(None)
 def suffix(sid):
  if sid in active:raise ValueError('cycle: cannot prove view coverage with this DAG analyzer')
  active.add(sid);f,e=set(),set();authored_refs(scenes[sid],f,e)
  # Art can conditionally substitute visible cast without changing the story node ID.
  for shot in scenes[sid].get('shots',[]):authored_refs(c.visual.get(shot['id'],{}),f,e)
  for o in scenes[sid].get('outcomes',[]):
   if o.get('next'):
    sf,se=suffix(o['next']);f.update(sf);e.update(se)
  active.remove(sid);return frozenset(f),frozenset(e)
 def world_key(sid,w):
  ff,ee=suffix(sid)
  return stable([sid,w['actors'],w['status'],w['knowledge'],{k:v for k,v in w['flags'].items() if k in ff},{k:v for k,v in w['events'].items() if k in ee},sorted({scenes[v].get('chapter','') for v in w['visited']}),[v for v in w['visited'] if scenes[v].get('take')],'E09.C01' in w['history']])
 def projection(sid,w,r):
  sc=c.project(sid,r,w,{},grant);return sc
 views={};visited=set();stack=[(c.start,initial_world(),())];states=0;ended=0;cap=False
 def keep(sid,role,route,projected,extra=None):
  # Both source camera IDs and active recipient distinguish tracks even for an identical position.
  sig=hashlib.sha256(stable([projected,extra]).encode()).hexdigest()[:14]
  tag=(sid,role,sig)
  if tag not in views:views[tag]=';'.join(route) if route else 'START'
 while stack:
  sid,w,route=stack.pop();w['visited'].append(sid);key=world_key(sid,w)
  if key in visited:continue
  if states>=limit:cap=True;break
  visited.add(key);states+=1
  projs={r:projection(sid,w,r) for r in ROLES}
  for r in ROLES:keep(sid,r,route,projs[r])
  children=[]
  for a,relay in choices(c,sid,w,grant):
   wr=deepcopy(w);d=scenes[sid].get('decision');nr=route
   if d:
    code=d['key']+':'+','.join(a[r] for r in ROLES);nr=route+(code,)
    oldactors=dict(wr['actors'])
    if relay and relay.get('relay'):
     if hasattr(c,'committed_relay'):
      first='vera' if d['order']=='veraFirst' else 'denis'
      own=c.committed_relay(sid,first,w,a,grant,own=True)
      if own:keep(sid,first,nr,projs[first],own)
     r='denis' if d['order']=='veraFirst' else 'vera'
     keep(sid,r,nr,projs[r],relay['relay'])
   dest=c.transition(sid,wr,a)
   if d:wr['history'][d['key']]={'scene':sid,'answers':dict(a),'actors':oldactors,'next':dest}
   if dest:children.append((dest,wr,nr))
   else:ended+=1
  stack.extend(reversed(children))
 return views,{'runtimeSourceSha256':runtime_digest,'algorithm':'reachable witnesses through the production host; asset-content hashes and per-role projections. Reduced world read sets: this is a lower bound, not an exhaustive coverage proof for credits, camera switching, policy, transition timing or all traces','states':states,'reachableProjectionCount':len(views),'reachedSceneCount':len({k[0] for k in views}),'declaredSceneCount':len(scenes),'endTransitions':ended,'incomplete':cap,'stateLimit':limit}
def update(root,out,report_path,limit):
 views,report=analyze(root,limit);by=defaultdict(list)
 for (sid,r,sig),route in views.items():by[(sid,r)].append((sig,route))
 with out.open(encoding='utf-8',newline='') as f:rd=csv.DictReader(f,delimiter='\t');cols=rd.fieldnames;rows=list(rd)
 if cols!=COLS:raise ValueError('bad QA header')
 existing={(r['scene'],r['view'],r['variant']) for r in rows}
 known_pilot={(r['scene'],r['view']) for r in rows if r['variant'] in {'V0','V1','V2','V3','V4'}}
 added=0
 for (sid,r),versions in sorted(by.items()):
  for n,(sig,route) in enumerate(sorted(versions)):
   # Historical V0..V4 records are preserved; their missing digest cannot
   # transfer approval to a new version of an actual take, face or soundtrack.
   v='P'+sig
   if (sid,r,v) in existing:continue
   rows.append(dict(zip(COLS,[sid,v,r,'—',route,'два клиента, ×1 со звуком','—','соответствие движения, видимости, часов, звука','не просмотрено','U/M2/M3/M4/M5','—','—','не проверено','—','не проверено'])))
   added+=1
 if added:
  with tempfile.NamedTemporaryFile('w',dir=out.parent,encoding='utf-8',newline='',delete=False) as f:
   wr=csv.DictWriter(f,fieldnames=cols,delimiter='\t',lineterminator='\n');wr.writeheader();wr.writerows(rows);tmp=f.name
  os.replace(tmp,out)
 report['inventoryRows']=len(rows);report['newRows']=added;report['completePlaybackApproval']=False;report['actualWatchedByThisTool']=0
 report_path.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
 return report
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=ROOT);p.add_argument('--output',type=Path,default=ROOT/'qa/SCENES.tsv');p.add_argument('--report',type=Path,default=ROOT/'qa/COVERAGE.json');p.add_argument('--limit',type=int,default=50000);a=p.parse_args()
 print(json.dumps(update(a.root,a.output,a.report,a.limit),ensure_ascii=False))
