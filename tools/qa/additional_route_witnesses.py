"""Find lawful witnesses for IDs absent from the canonical route matrix.
Does not alter canonical recipes or award render/sound credit. Deterministic
search is positive evidence only; lack of a witness does not imply unreachable.
"""
import argparse,json,random,sys,hashlib,copy,subprocess
from collections import Counter
from pathlib import Path
def stable(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'),sort_keys=True)
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',required=True,type=Path);p.add_argument('--matrix',required=True,type=Path);p.add_argument('--output',required=True,type=Path);p.add_argument('--budget',type=int,default=2000);p.add_argument('--seed',type=int,default=7162);o=p.parse_args()
 root=o.root.resolve();sys.path[:0]=[str(root),str(root/'server/tests')];from server.campaign import Campaign,visible
 from server.rules import initial_world
 camp=Campaign.from_disk(root);matrix=json.loads(o.matrix.read_bytes());target={(sid,id) for sid,ids in matrix['authoredIdsNotWitnessedBySelectedRoutes'].items() for id in ids}
 by={sid:[shot for shot in sc['shots'] if (sid,shot['id']) in target] for sid,sc in camp.scenes.items()}
 rng=random.Random(o.seed);pool={};witnesses={};canonical=[json.loads(f.read_bytes()) for f in sorted((root/'story/tests/routes').glob('*.json'))];assert len(canonical)==17
 extra=[json.loads(x.read_bytes()) for pat in ('story/tests/targeted/e05/*.json','tools/qa/scene_recipes/*.json') for x in sorted(root.glob(pat))]
 def play(want,noise,extended):
  w=initial_world();sid=camp.start;route={};hits=set();seen=set();clock=0
  if not extended:w['flags']['edition.standard50']=True
  while sid:
   if sid in seen:raise ValueError('cycle')
   seen.add(sid);w['visited'].append(sid);sc=camp.scenes[sid]
   for shot in by[sid]:
    if any(visible(shot,r,w,{}) for r in ('denis','vera')):hits.add((sid,shot['id']))
   d=sc.get('decision');ans={};actors=dict(w['actors'])
   if d:
    first='vera' if d.get('order')=='veraFirst' else 'denis';chosen=want.get(d['key'],{})
    for seat in (first,'denis' if first=='vera' else 'vera'):
     allowed=[x['id'] for x in camp.options(sid,seat,w,ans)['options']]
     pref=chosen.get(seat);ans[seat]=pref if pref in allowed and rng.random()>=noise else rng.choice(allowed)
    route[d['key']]=ans
   clock+=sc['durationMs'];new=camp.transition(sid,w,ans)
   if d:w['history'][d['key']]={'scene':sid,'sceneRev':len(seen),'answers':dict(ans),'next':new,'atMs':clock,'actors':actors}
   sid=new
  return route,hits
 for i in range(o.budget):
  ext=False # standard first; verified later through both native transports
  if i<len(extra):base=canonical[0]|extra[i];noise=0
  elif i<len(extra)+len(canonical):base=canonical[i-len(extra)];noise=.12
  elif i%3==0 and pool:base=rng.choice(list(pool.values()))['route'];noise=rng.choice([.08,.14,.23,.38])
  elif i%3==1:base=rng.choice(canonical);noise=rng.choice([.10,.25,.5])
  else:base={};noise=1
  route,hits=play(base,noise,ext);key=stable(sorted(hits))
  if hits and key not in pool:pool[key]={'route':route,'hits':hits}
  if not target-set.union(set(),*(q['hits'] for q in pool.values())):break
 remaining=set(target);chosen=[]
 while remaining:
  if not pool:break
  q=max(pool.values(),key=lambda z:(len(z['hits']&remaining),len(z['hits'])))
  if not q['hits']&remaining:break
  name='w7'+str(len(chosen)+1).zfill(2);chosen.append((name,q));remaining-=q['hits']
 out=o.output;out.mkdir(parents=True,exist_ok=True)
 for name,q in chosen:(out/(name+'.json')).write_text(json.dumps(q['route'],ensure_ascii=False,indent=2)+'\n')
 report={'sourceRevision':subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip(),'canonicalBaseline':matrix['build'],'seed':o.seed,'generated':i+1,'targets':len(target),'fundamental': 'Positive legal story witnesses only. Remaining does not prove impossible; generated candidates must be checked through native per-seat projections before use. Canonical 17 preserved.','selected':{n:sorted(q['hits']) for n,q in chosen},'remaining':sorted(remaining),'acceptedScreenings':0};(out/'discovery.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print({k:report[k] for k in ('generated','targets','remaining')},'selected',len(chosen),flush=True)
if __name__=='__main__':main()
