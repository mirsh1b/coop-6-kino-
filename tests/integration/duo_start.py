"""QA-only. Two independent HTTP observers, not a simultaneous display proof."""
class PairedStarts:
 def __init__(self):self.stamps={}
 def observe(self,seat,state):
  scene=(state.get('scene') or {}).get('id');rev=state.get('sceneRev');tick=state.get('serverTimeMs')
  if state.get('phase')!='playing' or state.get('paused') is not False or not scene or type(rev) is not int or type(tick) not in (int,float):return
  key=(scene,rev,seat)
  self.stamps[key]=max(tick,self.stamps.get(key,tick))
 def common(self,seats,states,after=None,minimum=None):
  # Both pages must STILL project the same scene generation; a previously
  # reached cut, a new revision of the same cut, or just a ballot is insufficient.
  snapshot=[states.get(s,{}) for s in seats]
  pairs=[((v.get('scene') or {}).get('id'),v.get('sceneRev')) for v in snapshot]
  if not pairs or not pairs[0][0] or type(pairs[0][1]) is not int or len(set(pairs))!=1 or any(v.get('phase') not in ('playing','choice') for v in snapshot):return None
  scene,rev=pairs[0]
  if after is not None and (scene==after[0] or rev<=after[1]):return None
  if not all(self.stamps.get((scene,rev,s),-1)>(minimum or {}).get(s,-1) for s in seats):return None
  return scene,rev
