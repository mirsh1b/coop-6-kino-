"""Cross-check private physical direction against actual granted motion clips.
A named, permitted target is not a guarantee of screen visibility. Look/voice
beats and intentional stillness must not be reclassified as physical work.
"""
import argparse,json,math
from collections import defaultdict,Counter
from pathlib import Path
from stage_contract import Analyzer,seconds,sampled
from route_witnesses import witness
HOLDING={'carry','catch','close','fold','grip','hold','lift','lower','open','pass','pick','pickup','place','push','pull','receive','release','remove','roll','set','slide','stow','take','unwind','wipe','write'}
MOTION={'carry','catch','close','depart','descend','fold','lift','lower','move','open','pass','pickup','place','push','pull','reposition','release','remove','roll','seat','shiftWeight','slide','stepDown','stow','tilt','unwind','walk','wipe'}
def numeric_change(tracks,t,duration):
 # End samples alone would miss a hand that returns to the starting position.
 total=0.
 for keys in tracks:
  if not keys:continue
  t1=min(duration,t+1.6);t0=max(0,t-.20);times=[t0,t1,(t0+t1)*.5]+[k[0] for k in keys if t0<=k[0]<=t1]
  poses=[sampled(keys,x) for x in sorted(set(times))];origin=poses[0]
  total=max(total,max((max((abs(x-y) for x,y in zip(origin,v)),default=0) for v in poses),default=0))
 return total
def directed_assets(root):
 lookup=defaultdict(list);separate={};folder=root/'story/production'
 for f in sorted(folder.glob('beats-*.json')):
  d=json.loads(f.read_text());regular=[t for t in d.get('tracks',[]) if t.get('views')]
  if not regular:
   separate[f.name]={'take':bool(d.get('takeId')),'records':sum(len(t.get('events',[])) for t in d.get('tracks',[]))};continue
  for t in regular:
   for v in t['views']:
    lookup[(t['scene'],v['seat'],v['id'])].append(t)
 return lookup,separate
def find_unbound(beat,actors,props,t,duration,bindings):
 who=[bindings.get('actors',{}).get(n,n) for n in beat['actor'].split('+')]
 name=bindings.get('props',{}).get(beat.get('object',''),beat.get('object',''))
 stated=beat.get('verb');tracks=[];warnings=[]
 for a in who:
  if a in actors:
   part=actors[a];tracks.extend(part.get(k) for k in ('root','neck','spine','drop'));hands=part.get('hands',{})
   for h in hands.values():tracks.extend([h.get('keys'),h.get('grip')])
   if stated in HOLDING and not hands:warnings.append('handTrackNotBound:'+a)
  elif a not in ('prop','wind') and a not in props:warnings.append('actorOrPropAliasUnresolved:'+a)
 if name:
  if name in props:
   p=props[name];tracks.extend(p.get(k) for k in ('transform','visible'));tracks.extend(p.get('morph',{}).values());tracks.append(p.get('held',{}).get('weight'))
  else:warnings.append('propOrActorAliasUnresolved:'+name)
 if stated in MOTION and tracks and numeric_change(tracks,t,duration)<.005:warnings.append('describedMovementHasNearStaticKeys')
 return warnings
class Compare:
 def __init__(self,root):
  self.a=Analyzer(root);self.lookup,self.separate=directed_assets(root);self.covered=set();self.unlinked=set();self.unbuilt=set();self.no_clip=set();self.beats=set();self.flags=set()
  f=root/'art/beat-bindings.json';self.bindings=json.loads(f.read_text()) if f.is_file() else {}
 def observe(self,recipe,sid,seat,p):
  for shot in p['shots']:
   matches=self.lookup.get((sid,seat,shot['id']),[])
   for tr in matches:
    var=shot.get('variant') or '';auth=tr.get('variant') or ''
    if auth not in ('','base',var):continue
    stamp=(sid,seat,shot['id'],var);self.covered.add(stamp)
    visibility=shot.get('visual',{});v=visibility.get('clipUrl',{}).get('path')
    if not visibility.get('modelUrl'):self.unbuilt.add(stamp);continue
    if not v:self.no_clip.add(stamp);continue
    cl=self.a.clip(v);bind=self.bindings.get('spaces',{}).get(tr['space'],{})
    for b in tr['beats']:
     key=(*stamp,b['id'],v)
     if key in self.beats:continue
     self.beats.add(key);pos=b['atMs']
     if not shot['atMs']<=pos<=shot['atMs']+shot['durationMs']:self.flags.add((*key,'beatOutsideVisibleShot'));continue
     for issue in find_unbound(b,cl.get('actors',{}),cl.get('props',{}),seconds(p,shot,cl,pos),cl['duration'],bind):self.flags.add((*key,issue))
 def result(self):
  raw=set(self.lookup);seen={s[:3] for s in self.covered};return {'authoredDirectionShotSeats':len(raw),'reachedDirectionShotSeats':len(raw&seen),'notEncounteredInTheseRecipes':sorted(raw-seen),'directedButMissingStage':sorted(self.unbuilt),'directedButWithoutClockedClip':sorted(self.no_clip),'beatSeatClipPairsChecked':len(self.beats),'artistReviewFlags':sorted(self.flags),'separateTakeSourcesNotClaimedAsChecked':self.separate,'artisticApproval':False,'limits':'Unresolved aliases require an explicit private mapping or real footage; near-static motion is a prompt for the shot reviewer, not a blocking code diagnosis. Narrative beats off the selected camera can be intentional. The separate continuous take uses its own clocks and is not certified here.'}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--output',type=Path);o=p.parse_args();q=Compare(o.root.resolve());witness(o.root,observe=q.observe);r=q.result()
 if o.output:o.output.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps({a:len(v) if isinstance(v,list) else v for a,v in r.items()},ensure_ascii=False))
