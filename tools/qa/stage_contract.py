"""Audit actual directed assets used by the production projection. Private/offline.
The fixtures traverse only lawful choices. Failures are actionable; a clean structural
result does not establish visually credible contact, occlusion, or perceptual approval.
"""
import argparse,hashlib,json,math,struct,sys
from collections import Counter
from functools import lru_cache
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from route_witnesses import witness
def gltf(path):
 with path.open('rb') as f:
  magic,ver,length,n,ty=struct.unpack('<4sIIII',f.read(20))
  if (magic,ver,ty)!=(b'glTF',2,0x4e4f534a) or length!=path.stat().st_size or n>length-20:raise ValueError('invalid GLB')
  return json.loads(f.read(n))
def graph(doc):
 nodes=doc.get('nodes',[]); named={};skins=set()
 for v in doc.get('skins',[]):skins.update(v.get('joints',[]))
 for i,n in enumerate(nodes):
  if n.get('name'):named.setdefault(n['name'],[]).append(i)
 def morphs(i,anc=()):
  if i in anc:raise ValueError('GLB node cycle')
  n=nodes[i];m=doc['meshes'][n['mesh']] if 'mesh'in n else {};items=set(m.get('extras',{}).get('targetNames',[]))
  for j in n.get('children',[]):items|=morphs(j,anc+(i,))
  return items
 def at(k):
  idx=named.get(k,[])
  return (len(idx),morphs(idx[0]) if len(idx)==1 else set())
 return at,{nodes[i].get('name') for i in skins}
def sampled(keys,t):
 if not keys:return None
 i=0
 while i+1<len(keys) and keys[i+1][0]<=t:i+=1
 a=keys[i];b=keys[min(i+1,len(keys)-1)];d=b[0]-a[0];w=min(1,max(0,(t-a[0])/d)) if d else 0;w=w*w*(3-2*w)
 return tuple(x+(y-x)*w for x,y in zip(a[1:],b[1:]))
def seconds(projected,shot,clip,world_ms):
 sec=world_ms/1000
 if clip['clock']=='shot':sec-=shot['atMs']/1000
 if clip['clock']=='take':
  sec+=(shot['sourceOffsetMs']-shot['atMs'] if shot.get('frame')=='archive' and 'sourceTakeId' in shot and 'sourceOffsetMs' in shot else projected.get('takeOffsetMs',0))/1000
 return max(0,min(float(clip['duration']),sec))
def physical(catalog,worlds,actors):
 bad=[];warn=[]
 for typ,(has,_) in worlds.items():
  for prop,track in catalog.get('props',{}).items():
   n,morphs=has(prop)
   if n!=1:bad.append([typ,'propMissingOrAmbiguous',prop,n]);continue
   for m in set(track.get('morph',{}))-morphs:bad.append([typ,'morphMissingOnProp',prop,m])
 for role in catalog.get('actors',{}):
  if role not in actors:bad.append(['cast','movingActorNotGranted',role])
 for prop,track in catalog.get('props',{}).items():
  held=track.get('held')
  if not held:continue
  role=held.get('actor');side=held.get('hand');weights=held.get('weight') or []
  if role not in catalog.get('actors',{}) or role not in actors:bad.append(['cast','propWithoutHolder',prop,role]);continue
  if side not in ('l','r') or not weights:bad.append(['cast','invalidHolderSideOrWeight',prop]);continue
  for typ,(_,bones) in actors[role].items():
   for name in ('hand_'+side,'middle_01_'+side):
    if name not in bones:bad.append([typ,'heldBoneMissingFromSkin',prop,role,name])
  if all(k[1]<=0 for k in weights):warn.append(['heldPropNeverHeld',prop,role])
  h=catalog['actors'][role].get('hands',{}).get(side,{})
  if not h.get('keys'):warn.append(['handWithoutDirectedKeys',prop,role])
 return bad,warn
def poses(clip,t):
 out={}
 for role,a in clip.get('actors',{}).items():
  root=sampled(a.get('root'),t)
  if root:out['actor:'+role]=root[:2]
 for obj,k in clip.get('props',{}).items():
  tr=sampled(k.get('transform'),t)
  if tr:out['prop:'+obj]=tr[:3]
  held=k.get('held')
  if held:out['holder:'+obj]=(held['actor'],held['hand'],round(sampled(held['weight'],t)[0],2))
 return out
def seam(a,b):
 notices=[]
 for name in a.keys()&b.keys():
  value=a[name];updated=b[name]
  if name.startswith('holder:'):
   if (value[2]>.75 or updated[2]>.75) and (value[:2]!=updated[:2] or abs(value[2]-updated[2])>.7):notices.append([name,'gripDiscontinuity'])
  else:
   jump=math.dist(value,updated)
   if jump>(.38 if name.startswith('prop:') else .68):notices.append([name,'worldJumpM',round(jump,3)])
 return sorted(notices)
class Analyzer:
 def __init__(self,root):
  self.root=root.resolve();self.base=(self.root/'assets/visual').resolve();self.measured={};self.visits=set();self.findings=set();self.flags=set();self.runtime=set();self.missing=set();self.clipless=set();self.worlds=set();self.edges=set()
 @lru_cache(None)
 def asset(self,path):
  q=(self.root/path).resolve()
  if not q.is_relative_to(self.base) or not q.is_file():raise ValueError('visual source absent or outside stage assets: '+path)
  return q
 @lru_cache(None)
 def mesh(self,p):return graph(gltf(self.asset(p)))
 @lru_cache(None)
 def clip(self,p):return json.loads(self.asset(p).read_text(encoding='utf-8'))
 def sets(self,desc):
  return {slot:self.mesh(desc[key]['path']) for slot,key in (('full','modelUrl'),('lite','liteUrl')) if desc.get(key)}
 def observe(self,recipe,sid,seat,projected):
  # Different archive shots/personal cameras may be simultaneous; a stitch is
  # only compared for a contiguous non-archived shot in the same live set.
  prior={};sig=(sid,seat,hashlib.sha256(json.dumps([projected['shots'],projected.get('take')],sort_keys=True).encode()).hexdigest())
  if sig in self.visits:return
  self.visits.add(sig)
  for s in projected['shots']:
   if s.get('kind')!='stage':continue
   v=s.get('visual',{});tag=(sid,seat,s['id'],str(s.get('variant') or ''))
   if 'modelUrl' not in v:self.missing.add(tag);continue
   self.runtime.add(tag);world=v['modelUrl']['path'];self.worlds.add(world)
   if 'clipUrl' not in v:self.clipless.add(tag);continue
   clip=v['clipUrl']['path'];key=(world,clip,tuple((a['role'],a.get('modelUrl',{}).get('path'),a.get('liteUrl',{}).get('path')) for a in v.get('cast',[])))
   if key not in self.measured:
    c=self.clip(clip);bad,warn=physical(c,self.sets(v),{a['role']:self.sets(a) for a in v['cast']})
    for surface in v.get('portraits',[]):
     for profile,(has,_) in self.sets(v).items():
      if has(surface['node'])[0]!=1:bad.append([profile,'portraitSurfaceMissing',surface['node']])
    self.measured[key]=bad,warn
   bad,warn=self.measured[key]
   for o,target in ((bad,self.findings),(warn,self.flags)):
    for note in o:target.add(tuple((*tag,*note)))
   camera=s.get('cameraId',seat);mode=s.get('frame','live');old=prior.get(camera);current=self.clip(clip);start=s['atMs'];end=start+s['durationMs']
   if old and mode not in ('archive','fantasy') and old[0]==world and old[1]==start:
    cfg=poses(current,seconds(projected,s,current,start));edge=(old[3],s['id'],str(s.get('variant') or ''),camera);self.edges.add(edge)
    for row in seam(old[2],cfg):self.flags.add(tuple((sid,seat,'→'.join(edge[:2]),edge[2],*row)))
   prior[camera]=(world,end,poses(current,seconds(projected,s,current,end)),s['id']) if mode not in ('archive','fantasy') else None
 def report(self):
  return {'uniqueProjectedViewsEvaluated':len(self.visits),'stageRoleVariantIds':len(self.runtime),'missingStageRoleVariantIds':len(self.missing),'codeDrivenOrNotYetDirectedClipCount':len(self.clipless),'setFiles':sorted(self.worlds),'uniqueGrantedClipConfigurations':len(self.measured),'eligibleSameSceneEdges':len(self.edges),'hardFindings':sorted(self.findings,key=str),'reviewFlags':sorted(self.flags,key=str),'artisticAcceptance':False,'scope':'authored route witnesses, real selected runtime GLBs full+lite, skins and numeric tracks. Screen visibility, contact, audible performance and unvisited combinations require real QA.'}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--root',required=True,type=Path);p.add_argument('--output',type=Path);opts=p.parse_args();a=Analyzer(opts.root);witness(opts.root,observe=a.observe);r=a.report()
 if opts.output:opts.output.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps({k:(len(v) if k in ('reviewFlags','hardFindings') else v) for k,v in r.items()},ensure_ascii=False));sys.exit(1 if r['hardFindings'] or r['missingStageRoleVariantIds'] else 0)
