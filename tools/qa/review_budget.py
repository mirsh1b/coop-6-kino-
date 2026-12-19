"""Normal-speed film-duration envelope for already witnessed personal presentations.
Not a release ETA. Pairing lower bound is not necessarily physically attainable.
Distinct response relay-only differences are not charged a whole repeated movie.
"""
import argparse,json,hashlib
from pathlib import Path
from collections import defaultdict
from route_witnesses import witness
from reachable_views import stable
class ScreenTime:
 def __init__(self):self.pairs=defaultdict(dict);self.sides=defaultdict(dict);self.lengths={}
 def observe(self,recipe,sid,side,data):
  duration=data['durationMs'];old=self.lengths.setdefault(sid,duration)
  if old!=duration:raise ValueError('changed scene duration')
  key=hashlib.sha256(stable(data).encode()).hexdigest();self.pairs[sid].setdefault(recipe,{})[side]=key
 def report(self):
  lower=0;concrete=0;unmatched=0;distinct=0;by={}
  for sid,pairs in self.pairs.items():
   edges=set()
   for pair in pairs.values():
    if set(pair)!={'denis','vera'}:raise ValueError('not a complete observed pair')
    edges.add((pair['denis'],pair['vera']))
   # Exact minimum edge cover of the observed bipartite graph: no invented pairing.
   graph=defaultdict(set)
   for a,b in edges:graph[a].add(b)
   match={}
   def augment(a,seen):
    for b in sorted(graph[a]):
     if b in seen:continue
     seen.add(b)
     if b not in match or augment(match[b],seen):match[b]=a;return True
    return False
   for a in sorted(graph):augment(a,set())
   left=len(graph);right=len({b for a,b in edges});rows=left+right-len(match)
   by[sid]={'denis':left,'vera':right,'minimumKnownLegalPairs':rows}
   distinct+=left+right;lower+=max(left,right)*self.lengths[sid];concrete+=rows*self.lengths[sid]
  return {'uniqueNormalizedSceneSeatPresentations':distinct,'sceneNodes':len(by),'theoreticalSeatPairMinimumCinemaMs':lower,'minimumCinemaMsUsingOnlyWitnessedPairings':concrete,'perScene':by,'limits':'One pair of clients, 1×. Counts entire scene for each distinct role-specific visual/speech manifest seen in these recipes. Excludes conditional answer audio, discussion, setup, repeated fixes and artistic analysis. Shared intervals may be de-duplicated only with unchanged-source evidence. Durations exclude review work and are not an ETA or evidence of any viewing.'}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--output',type=Path);a=p.parse_args();h=ScreenTime();_,w=witness(a.root,observe=h.observe);out=h.report();out['knownRoutes']=w['routeCount']
 if a.output:a.output.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps({k:v for k,v in out.items() if k!='perScene'},ensure_ascii=False))
