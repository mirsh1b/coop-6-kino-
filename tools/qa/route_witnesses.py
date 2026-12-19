"""Inventory what the authored full-route recipes actually project on each seat.
No full-coverage or artistic approval follows from enumerating these witnesses.
"""
import argparse,csv,hashlib,json,sys,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from reachable_views import material_grant,stable,COLS,choices as legal_pairs
def witness(root, skip_empty=False, observe=None):
 root=root.resolve();sys.path.insert(0,str(root))
 from server.campaign import Campaign
 from server.rules import initial_world,ROLES
 c=Campaign.from_disk(root);grant=material_grant(root)
 routes=sorted((root/'story/tests/routes').glob('*.json'))
 if not routes:raise ValueError('no approved technical route recipes in this snapshot')
 inputs=[(f.stem,json.loads(f.read_text()),bool(re.fullmatch(r"r[0-9]+",f.stem))) for f in routes]
 first_key=c.scenes[c.start]['decision']['key']
 first_seen={stable(x.get(first_key)) for _,x,_ in inputs}
 for i,(pair,_) in enumerate(legal_pairs(c,c.start,initial_world(),grant)):
  if stable(pair) not in first_seen:inputs.append(('first'+str(i+1),{first_key:pair},True))
 take={};reachable=set();records={}
 for recipe,route,auto_continue in inputs:
  w=initial_world();sid=c.start;seen=set();used=set();clock=0;count=0;alerts=0
  while sid:
   if sid in seen:raise ValueError('cycle')
   seen.add(sid);reachable.add(sid);w['visited'].append(sid);sc=c.scenes[sid];decision=sc.get('decision');answers={};old=dict(w['actors'])
   if decision:
    key=decision['key'];used.add(key)
    if key not in route and not auto_continue:raise ValueError('missing sampled decision')
    if key in route:answers=route[key]
    else:answers=legal_pairs(c,sid,w,grant)[0][0]
    order=decision.get('order','parallel')
    first='vera' if order=='veraFirst' else 'denis'
    for seat in ROLES:
     pending={first:answers[first]} if order!='parallel' and seat!=first else {}
     allowed={e['id'] for e in c.options(sid,seat,w,pending,grant)['options']}
     if answers.get(seat) not in allowed:raise ValueError('unreachable recipe')
    count+=1
   for seat in ROLES:
    proj=c.project(sid,seat,w,{},grant);extra=[];incomplete=False
    if observe is not None:observe(recipe,sid,seat,proj)
    if decision and hasattr(c,'committed_relay'):
     for own in (False,True):
      relay=c.committed_relay(sid,seat,w,answers,grant,own=own)
      if relay:extra.append(relay)
    missing=sum(x.get('kind')=='stage' and not x.get('visual',{}).get('modelUrl') for x in proj['shots'])+sum(bool(x.get('missingAudio')) for x in proj.get('cues',[])+extra)
    sig=hashlib.sha256(stable([proj,extra]).encode()).hexdigest()[:20]
    take.setdefault((sid,seat,sig),(recipe,clock,missing))
    alerts+=missing
   clock+=sc['durationMs'];target=c.transition(sid,w,answers)
   if decision:w['history'][decision['key']]={'scene':sid,'answers':dict(answers),'actors':old,'next':target,'atMs':clock}
   sid=target
  if set(route)-used:raise ValueError('explicit route override never reached')
  records[recipe]={'syntheticRouteSelection':auto_continue,'declaredCinemaMs':clock,'resolvedDecisions':count,'reachedSceneNodes':len(seen),'missingRuntimeReferenceObservations':alerts}
 return take,{'scope':'explicit witnessed recipes only, not a proof of all cuts nor a screening','routeCount':len(inputs),'authoredRecipes':len(routes),'observedUniqueRoleProjections':len(take),'authoredSceneCount':len(c.scenes),'observedSceneCount':len(reachable),'routes':records,'acceptedScreenings':0}
def append_scene_rows(target,revision,take):
 if not target.is_file() or len(revision)!=40 or any(c not in 'abcdef0123456789' for c in revision):raise ValueError('existing ledger and full revision required')
 with target.open(encoding='utf-8',newline='') as f:r=csv.DictReader(f,delimiter='\t');cols=r.fieldnames;items=list(r)
 if cols!=COLS:raise ValueError('unexpected scene QA columns')
 seen={(r['scene'],r['variant'],r['view'],r['build']) for r in items};added=0
 for (sid,seat,signature),(recipe,at,n) in sorted(take.items()):
  identifier='W'+signature
  if (sid,identifier,seat,revision) in seen:continue
  items.append(dict(zip(cols,[sid,identifier,seat,revision,'recipe:'+recipe,'две точки; план очного просмотра ×1','—','изображение, голос, контакт, экипировка и синхрон','получена проекция правил, не просмотрена','U/M2/M3/M4/M5','отсутствующих ссылок: '+str(n) if n else '—','—','не проверено','—','не проверено'])))
  added+=1
 if added:
  tmp=target.with_suffix('.next')
  with tmp.open('w',encoding='utf-8',newline='') as f:w=csv.DictWriter(f,fieldnames=cols,delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(items)
  tmp.replace(target)
 return added
def main():
 a=argparse.ArgumentParser();a.add_argument('--root',type=Path,required=True);a.add_argument('--output',type=Path,required=True);a.add_argument('--report',type=Path,required=True);a.add_argument('--ledger',type=Path);a.add_argument('--revision');o=a.parse_args();rows,result=witness(o.root);result['sourceRevision']=o.revision;result['newUnreviewedRows']=append_scene_rows(o.ledger,o.revision,rows) if o.ledger else 0
 with o.output.open('w',encoding='utf-8',newline='') as f:
  wr=csv.writer(f,delimiter='\t',lineterminator='\n');wr.writerow(['scene','seat','viewFingerprint','witnessRecipe','declaredStartMs','missingReferenceCount','status'])
  for (sid,seat,h),(recipe,at,n) in sorted(rows.items()):wr.writerow((sid,seat,h,recipe,at,n,'не проверено'))
 o.report.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print({k:v for k,v in result.items() if k!='routes'})
if __name__=='__main__':main()
