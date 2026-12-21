"""Both shipping HTTP seats, both cuts, canonical recipes: High asset eligibility only.
No browser/GPU/screening or acceptance. HTTP time is advanced in a temporary game.
Run from an immutable checkout; never export tickets, peers, or save data.
"""
import argparse, hashlib, json, math, subprocess, sys
from pathlib import Path
from functools import lru_cache

def js(s): return json.dumps(s,ensure_ascii=False,sort_keys=True,separators=(',',':'))
class Audit:
 def __init__(self,root):
  self.root=root;self.snap={};self.routes={};self.clip_results={};self.decoded_images=set()
  sys.path[:0]=[str(root),str(root/'tools/qa'),str(root/'server/tests')]
  from stage_contract import graph,gltf,layered
  self.graph=lambda p:graph(gltf(p));self.layered=layered
  from server.campaign import Campaign
  c=Campaign.from_disk(root);self.archive_source={row['id'] for sc in c.scenes.values() for row in sc['shots'] if row.get('sourceTakeId')}
  self.authored_ids={sid:{x['id'] for x in sc['shots']} for sid,sc in c.scenes.items()}
 @lru_cache(None)
 def mesh(self,p):
  from high_model_payload import inspect_file
  path=self.root/'assets'/p;inspect_file(path,self.decoded_images);return self.graph(path)
 @lru_cache(None)
 def probe(self,rel,kind):
  p=self.root/'assets'/rel
  if kind=='glb':self.mesh(rel);return
  if kind=='clip':return json.loads(p.read_bytes())
  if kind=='photo':
   from PIL import Image
   with Image.open(p) as im: im.load();return im.size
  if kind=='video':
   q=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=codec_name:format=duration','-of','json',str(p)],capture_output=True,check=True)
   obj=json.loads(q.stdout);assert obj['streams'];return float(obj['format']['duration'])
  if kind=='audio':
   # Decoder-only: no rescoring, no artistic claim. Cache across both seats/34 routes.
   q=subprocess.run(['ffmpeg','-nostdin','-v','error','-threads','1','-i',str(p),'-map','0:a:0','-f','null','-'],capture_output=True)
   if q.returncode or q.stderr:raise ValueError('audioDecode')
 def normalize(self,role,scene,media):
  def walk(v):
   if isinstance(v,list):return [walk(x) for x in v]
   if isinstance(v,dict):
    return {k:walk(z) for k,z in v.items() if not k.endswith('Key') and k not in ('text','subtitle','title','options')}
   if isinstance(v,str) and v.startswith('/media/'):
    tok=v[7:];path=media.resolve(role,tok);rel=media.by_seat[role][2].get(tok)
    return '@'+rel if path is not None else '!'+(rel or 'ungranted')
   return v
  return walk({k:scene[k] for k in ('id','durationMs','shots','cues') if k in scene})
 def view(self,role,scene):
  sid=scene['id'];result=[];blocked=set();draw=set();missing_audio=set()
  def asset(val,kind,errs,slot):
   if not val or not isinstance(val,str) or not val.startswith('@'):
    errs.add(slot+(':missing-file:'+val[1:] if isinstance(val,str) and val.startswith('!') else ':no-grant'));return None
   try:self.probe(val[1:],kind);return val[1:]
   except Exception:errs.add(slot+':invalid-'+kind+':'+val[1:]);return None
  for s in scene['shots']:
   e=set();d=set();i=s['id'];v=s.get('visual',{});kind=s['kind'];proc=False;clip=None
   if not all(isinstance(s.get(x),(int,float)) and math.isfinite(s[x]) for x in ('atMs','durationMs')) or s['durationMs']<=0:e.add('shot:invalid-clock')
   if kind=='stage':
    base=asset(v.get('modelUrl'),'glb',e,'set');cast=v.get('cast',[])
    if not cast:e.add('cast:no-grant')
    for c in cast:
     name='actor:'+c['role'];f=asset(c.get('modelUrl'),'glb',e,name)
     if f and not {'head','hand_l','calf_r'}<=self.mesh(f)[1]:e.add(name+':missing-rig-bones')
    if not base and i in self.archive_source and not s.get('sourceTakeId'):e.add('archive:no-authorized-source-do-not-grant')
    dress=asset((v.get('dressing') or {}).get('modelUrl'),'glb',e,'dressing') if v.get('dressing') is not None else None
    graphs=self.mesh(base) if base else None
    if dress and graphs:
     graphs=self.layered(graphs,self.mesh(dress))
     if graphs[0].dressingConflicts:e.add('dressing:node-collision')
    if v.get('cardUrl'):asset(v['cardUrl'],'photo',e,'card')
    for t in v.get('portraits',[]):
     ph=asset(t.get('photoUrl'),'photo',e,'portrait')
     if graphs and graphs[0](t['node'])[0]!=1:e.add('portrait:surface-not-unique')
     a=t.get('atlas')
     if a and (not ph or self.probe(ph,'photo')!=(3200,2160) or [a.get(k) for k in ('cols','rows','fps','frames')]!=[10,12,12,120]):e.add('portrait:invalid-atlas')
    if v.get('clipUrl'):
     clip=asset(v['clipUrl'],'clip',e,'motion')
     if clip:
      raw=self.probe(clip,'clip')
      if graphs:
       for name,t in raw.get('props',{}).items():
        n,morphs=graphs[0](name)
        if n!=1:d.add('motion:prop-missing-or-ambiguous:'+name)
        elif set(t.get('morph',{}))-morphs:d.add('motion:missing-morph:'+name)
    else:
     proc=bool(base and cast)
     if proc and v.get('set')=='office' and v.get('setup') not in ('printer','record','partner','radio','exit'):d.add('procedural:unsupported-office-camera')
     if proc and v.get('setup')=='partner' and not any(c['role']=='denis' for c in cast):d.add('procedural:missing-aim-actor')
   elif kind in ('image','still','portrait'):asset(s.get('url'),'photo',e,'still')
   elif kind in ('video','clip'):
    p=asset(s.get('url'),'video',e,'film')
    if p and self.probe(p,'video')*1000+80<s['durationMs']:e.add('film:too-short')
   else:e.add('shot:unrecognized-kind')
   row=[i,s.get('variant') or 'base',s.get('cameraId') or role,s.get('frame') or 'live',s['atMs'],s['durationMs'],kind,sorted(e),sorted(d),proc,clip]
   result.append(row)
  spans=sorted((r[4],r[4]+r[5]) for r in result);end=0
  if not spans:blocked.add('shots:empty')
  for start,stop in spans:
   if start>end:(blocked if end==0 else draw).add('timeline:gap-at-'+str(end))
   end=max(end,stop)
  if end<scene['durationMs']:draw.add('timeline:gap-at-'+str(end))
  for c in scene.get('cues',[]):
   if c.get('url'):asset(c['url'],'audio',blocked,'audio:'+c['id'])
   elif c.get('missingAudio') or c.get('lineId'):missing_audio.add(c['id'])
  return {'scene':sid,'role':role,'shots':result,'block':sorted(blocked),'draw':sorted(draw),'silentCueIds':sorted(missing_audio)}
 def observe(self,route,phase,sid,role,packet,media):
  if phase!='entrance':return
  scene=self.normalize(role,packet['scene'],media)
  key=hashlib.sha256(js([role,scene]).encode()).hexdigest()[:16]
  if key not in self.snap:self.snap[key]=(role,scene)
  self.routes.setdefault(route,{}).setdefault(sid,{})[role]=key
 def report(self,build):
  self.snap={key:self.view(role,scene) for key,(role,scene) in self.snap.items()}
  # Run the actual production clip parser once per resolved motion file, not a surrogate schema.
  clips=sorted({r[10] for v in self.snap.values() for r in v['shots'] if r[10]})
  if clips:
   node="""import fs from 'node:fs'; import {pathToFileURL} from 'node:url'; const {readClip}=await import(pathToFileURL(process.argv[1]+'/assets/visual/motion.mjs')); const out=[]; for(const p of JSON.parse(fs.readFileSync(0,'utf8')))try{readClip(JSON.parse(fs.readFileSync(process.argv[1]+'/assets/'+p,'utf8')),()=>({}));}catch{out.push(p);} console.log(JSON.stringify(out));"""
   failed=set(json.loads(subprocess.run(['node','--input-type=module','-e',node,str(self.root)],input=js(clips),text=True,capture_output=True,check=True).stdout))
  else:failed=set()
  projections={};shots_by_view={};scene_index={}
  for k,v in sorted(self.snap.items()):
   b=set(v['block']);d=set(v['draw'])
   for id,variant,cam,frame,at,ms,kind,errors,draw,proc,clip in v['shots']:
    er=set(errors);er.update({'motion:invalid-production-clip'} if clip in failed else set());b.update(er);d.update(draw)
    row=[id,variant,cam,frame,at,ms,kind,sorted(er),draw,proc]
    sk=hashlib.sha256(js(row).encode()).hexdigest()[:12];shots_by_view[sk]=row
    projections.setdefault(k,[]).append(sk)
   projections[k]={'scene':v['scene'],'role':v['role'],'shots':projections.get(k,[]),'preload':sorted(b),'drawRisk':sorted(d),'silentCueIds':v['silentCueIds']}
  for route,visits in sorted(self.routes.items()):
   for sid,seats in sorted(visits.items()):
    x=scene_index.setdefault(sid,{'eligible':[],'blocked':[]});bad=any(projections[k]['preload'] for k in seats.values()) or len(seats)!=2
    x['blocked' if bad else 'eligible'].append(route)
  seen={r[0] for r in shots_by_view.values()}
  unpublished={sid:sorted(ids-seen) for sid,ids in self.authored_ids.items() if ids-seen}
  return {'build':build,'authoredIdsNotWitnessedBySelectedRoutes':unpublished,'ownerHints':{'archive:no-authorized-source-do-not-grant':'U/M3: keep absent footage private; provide a lawful alternative if playback requires one','set:no-grant':'U/art owner: publish the selected role-local authored view or lawful fallback','cast:no-grant':'U/art owner: stage requires its authorized cast','dressing':'art owner: repair only selected dressing','motion':'art owner: fix selected clip or skinned mesh','audio':'M5: missing/invalid authorized audio','timeline':'M3/U: repair role-specific edit coverage'},'scope':'Selected canonical recipes in both editions; default samples all 17×2. Actual two-seat HTTP, temporary saves and test-only transitions. High model only. Eligible means no tested asset precondition blocks loading, not GPU compatibility, frame delivery, paint, audio by ear, or artistic acceptance. Unwitnessed variants are not inferred. Runtime risks and silent dialogue are separate.','acceptedScreenings':0,'shotColumns':['id','variant','camera','frame','atMs','durationMs','kind','preloadErrors','drawRisks','proceduralWhenNoClip'],'shotRows':dict(sorted(shots_by_view.items())),'projections':projections,'routeScenes':self.routes,'bothSeatsByScene':scene_index,'invalidProductionClips':sorted(failed),'distinctEmbeddedTexturesDecoded':len(self.decoded_images)}
def projection_walk(root,route,choice_ms,observe,*,extended_cut):
 # The heavy independent transport oracle is available separately. For a live
 # content iteration advance only the production controller's native edit
 # boundary, after validating both real ballots. No fake media is minted;
 # /api/state is requested through separate cookies at every actual entrance.
 import tempfile,threading
 from server.tests.route_probe import Peer
 from server.campaign import Campaign
 from server.game import Game
 from server.main import LANServer
 from server.store import SaveStore
 camp=Campaign.from_disk(root);clock=[100000]
 with tempfile.TemporaryDirectory(prefix='p52-high-permissions-') as tmp:
  g=Game(camp,SaveStore(Path(tmp)),root/'assets',lambda:clock[0],lambda:clock[0],extended_cut=extended_cut)
  srv=LANServer(('127.0.0.1',0),root,g);thr=threading.Thread(target=lambda:srv.serve_forever(poll_interval=.01),daemon=True);thr.start()
  peers={r:Peer(srv.server_port) for r in ('denis','vera')}
  try:
   for r,p in peers.items():p.request('/api/join',{'protocol':1,'role':r,'nick':'QA'})
   for p in peers.values():p.act('ready',value=True)
   seen=set()
   while sid:=g.s['scene']:
    if sid in seen:raise ValueError('cycle')
    seen.add(sid)
    for r,p in peers.items():
     q=p.state();assert q['self']['role']==r and q['scene']['id']==sid;observe('entrance',sid,r,q,g.media)
    raw=camp.scenes[sid];dec=raw.get('decision');world=g.s['world'];answers={}
    if dec:
     first='vera' if dec.get('order')=='veraFirst' else 'denis'
     for r in (first,'denis' if first=='vera' else 'vera'):
      opt=camp.options(sid,r,world,answers)
      value=route[dec['key']][r];assert opt and value in {i['id'] for i in opt['options']},(sid,r,'recipe-not-admissible');answers[r]=value
    # Deliberately never assert display receipts, seek either browser, or claim playback.
    g.s['answers']=answers;g.s['metrics']['cinemaMs']+=raw['durationMs'];g._finish_current()
  finally:
   for p in peers.values():p.http.close()
   srv.shutdown();srv.server_close();thr.join(2)
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--recipes',nargs='*');p.add_argument('--progress',type=Path);p.add_argument('--full-transport',action='store_true');o=p.parse_args()
 root=o.root.resolve();a=Audit(root)
 from server.tests.route_probe import run
 from server import campaign
 if Path(campaign.__file__).resolve().parent!=root/'server':raise ValueError('host source must match selected build')
 paths=sorted((root/'story/tests/routes').glob('*.json'));assert len(paths)==17
 build=subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip()
 for f in paths:
  if o.recipes and f.stem not in o.recipes:continue
  route=json.loads(f.read_bytes())
  for ext in (False,True):
   name=f.stem+(':+archive' if ext else ':standard')
   (run if o.full_transport else projection_walk)(root,route,choice_ms=0,observe=lambda *args:a.observe(name,*args),extended_cut=ext)
   print(f'{name} {len(a.routes[name])} scenes',flush=True)
   if o.progress:o.progress.write_text(js({'build':build,'done':list(a.routes),'projectionCount':len(a.snap)})+'\n')
 report=a.report(build);report['transportMode']='independent full virtual-frame oracle' if o.full_transport else 'permission walk: native controller boundaries, legal choices, two actual HTTP seats; not a full transport oracle';o.output.write_text(js(report)+'\n');print({k:len(report[k]) for k in ('routeScenes','bothSeatsByScene','projections','shotRows')},flush=True)
if __name__=='__main__':main()
