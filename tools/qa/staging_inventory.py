"""Count explicitly staged shots, not rendered screens or artistic sign-offs.
Use an immutable Git revision: a work-in-progress directory or binary cached from
a different snapshot must not improve this tally. Scene suffixes are authored
outcome nodes, not additional canonical episodes or extra play time.
"""
import argparse,json,re,subprocess
from collections import defaultdict,Counter
from pathlib import Path
DEFAULT=Path(__file__).resolve().parents[2]
def scan(scenes,art,files):
 per_scene={};parts=defaultdict(list);byep=defaultdict(Counter)
 for sid,sc in sorted(scenes.items()):
  total=ready=0;roles=defaultdict(lambda:[0,0]);low=[]
  for sh in sc.get('shots',()):
   if sh.get('kind')!='stage':continue
   total+=1;raw=sh.get('visual',art.get(sh['id'])) or {};var=sh.get('variant');selected=(raw.get('performances') or {}).get(var) if isinstance(var,str) else None;sub=selected if isinstance(selected,dict) else {}
   model=raw.get('model') or raw.get('modelUrl');cast=raw.get('cast',[]);clip=sub.get('clip',raw.get('clip'))
   def have(f):return isinstance(f,str) and f.lstrip('/') in files and '/lod/' not in f
   # Match the retail ticket rule for a measured object-only shot, without granting anything.
   cast_ok=isinstance(cast,list) and ((bool(cast) and all(have(a.get('model') or a.get('modelUrl')) for a in cast)) or
                                    (not cast and raw.get('setup')=='measured' and have(clip)))
   ok=bool(have(model) and cast_ok
           and (not raw.get('variantOnly') or isinstance(selected,dict)) and (not clip or have(clip))
           and (not raw.get('dressing') or have(raw['dressing'].get('model'))))
   who=sh.get('visibility','both');seats=('denis','vera') if who=='both' else (who,)
   for seat in seats:roles[seat][0]+=int(ok);roles[seat][1]+=1
   ready+=int(ok)
   if not ok:low.append(sh['id']+(':'+str(var) if var else ''))
  key=re.sub(r'([.]S[0-9]{2})[A-Z]$',r'\1',sid);both=all(roles[r][1] for r in ('denis','vera'))
  per_scene[sid]={'canonical':key,'declaredStageShots':total,'highStageGrants':ready,'roleCounts':dict(roles),'missing':low}
  parts[key].append((ready,total,both));ep=key[:3];byep[ep]['declaredStageShots']+=total;byep[ep]['highStageGrants']+=ready
 for key,rows in parts.items():
  complete=all(n==den and den>0 and both for n,den,both in rows);partial=not complete and any(n>0 for n,den,both in rows);ep=key[:3];byep[ep]['canonicalScenes']+=1;byep[ep]['completeModelGrants']+=int(complete);byep[ep]['partialModelGrants']+=int(partial)
 totals=Counter()
 for rows in byep.values():totals.update(rows)
 return {'scope':'authored stage positions at this revision only; confirms full model/cast/clip/dressing references, not presentation, all possible player decisions, timing, audio or visual acceptance','totals':dict(totals),'storyNodes':len(scenes),'chapters':{k:dict(v) for k,v in sorted(byep.items())},'nodes':per_scene,'newSignedReviews':0}
def snapshot(repo,revision='HEAD'):
 def git(*args):return subprocess.check_output(['git','-C',str(repo),*args])
 rev=git('rev-parse','--verify',revision+'^{commit}').decode().strip();paths={s.decode() for s in git('ls-tree','-rz','--name-only',rev).split(b'\0') if s}
 def data(p):return json.loads(git('show',rev+':'+p))
 art=data('art/catalog.json')['shots'];eps={};
 for p in sorted(paths):
  if re.fullmatch(r'art/units/E[0-9]{2}\.json',p):
   val=data(p)['shots']
   if set(art)&set(val):raise ValueError('duplicate private art grant')
   art.update(val)
  if re.fullmatch(r'story/episodes/E[0-9]{2}\.json',p):eps.update(data(p)['scenes'])
 result=scan(eps,art,paths);result['revision']=rev;return result
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--revision',default='HEAD');p.add_argument('--repo',type=Path,default=DEFAULT);p.add_argument('--out',type=Path);o=p.parse_args();d=snapshot(o.repo,o.revision)
 if o.out:o.out.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
 print(d['revision'],d['totals'],d['storyNodes']);print(json.dumps(d['chapters'],sort_keys=True));print('No screen, no new acceptance.')
