"""Re-run additional recipes through actual per-seat HTTP projections; positive evidence,
not an assertion that the generated scene/shot can render or that unwitnessed IDs are dead.
"""
import argparse,json,sys,hashlib,subprocess
from collections import defaultdict
from pathlib import Path
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',required=True,type=Path);p.add_argument('--matrix',required=True,type=Path);p.add_argument('--recipes',type=Path,required=True);p.add_argument('--names',nargs='*');p.add_argument('--output',type=Path,required=True);o=p.parse_args()
 root=o.root.resolve();sys.path[:0]=[str(root),str(root/'server/tests')];from high_projection_audit import projection_walk
 from server.campaign import Campaign
 c=Campaign.from_disk(root);src=json.loads(o.matrix.read_bytes());target={(s,i) for s,ids in src['authoredIdsNotWitnessedBySelectedRoutes'].items() for i in ids}
 files=sorted(o.recipes.glob('w7*.json'));names=set(o.names or (p.stem for p in files))
 if not names or names-{p.stem for p in files}:raise ValueError('unknown supplementary recipe')
 rows=defaultdict(lambda:defaultdict(dict));routes={};states=0
 for file in files:
  if file.stem not in names:continue
  route=json.loads(file.read_bytes());hits=set()
  for extended in (False,True):
   edition='archive' if extended else 'standard';seen=set();projectionCount=[0]
   def visit(phase,sid,role,packet,media):
    if phase!='entrance':return
    projectionCount[0]+=1;seen.add(sid)
    for s in packet['scene']['shots']:
     pair=(sid,s['id'])
     if pair not in target:continue
     hits.add(pair);v=s.get('visual',{});actor=v.get('cast',[]);kind=s['kind'];rolescope=lambda u: bool(isinstance(u,str) and u.startswith('/media/') and media.resolve(role,u[7:]))
     grants=[]
     if kind=='stage':
      if not rolescope(v.get('modelUrl')):grants.append('set')
      if not actor or not all(rolescope(a.get('modelUrl')) for a in actor):grants.append('cast')
      if 'dressing' in v and not rolescope(v['dressing'].get('modelUrl')):grants.append('dressing')
      for key in ('clipUrl','cardUrl'):
       if key in v and not rolescope(v[key]):grants.append(key)
      if not all(rolescope(p.get('photoUrl')) for p in v.get('portraits',[])):grants.append('portrait')
     elif not rolescope(s.get('url')):grants.append('media')
     tag='|'.join((s.get('variant') or 'base',s.get('cameraId') or role,s.get('frame') or 'live',str(s['atMs']),str(s['durationMs']),','.join(sorted(grants))))
     rows[pair][file.stem].setdefault(tag,set()).add(edition+':'+role)
   projection_walk(root,route,0,visit,extended_cut=extended)
   routes.setdefault(file.stem,{})[edition]={'reachedScenes':len(seen),'actualSeatProjections':projectionCount[0]}
  print(file.stem,len(hits),'additional targeted IDs, both full authorized route walks',flush=True)
 serial=[{'scene':sid,'shot':shot,'witnesses':{r:[{'variant':a,'camera':b,'frame':f,'atMs':int(at),'durationMs':int(ms),'missingRoleScopedFiles':missing.split(',') if missing else [],'editionsAndSeats':sorted(editions)} for tag,editions in sorted(z.items()) for a,b,f,at,ms,missing in [tag.split('|')]] for r,z in sorted(w.items())}} for (sid,shot),w in sorted(rows.items())]
 q={'build':subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip(),'canonicalBaseline':src['build'],'untouchedCanonicalCount':17,'originalUnseenSceneIds':len(target),'foundCount':len(rows),'routes':routes,'witnesses':serial,'notYetProved':sorted(target-set(rows)),'scope':'New ordinary choice recipes only. Actual HTTP seats/projections; per-seat files resolved. Absent IDs are NOT proved impossible. A grant is not High decode, motion/audio approval or complete scene coverage.','acceptedScreenings':0};o.output.write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n');print({k:q[k] for k in ('originalUnseenSceneIds','foundCount','acceptedScreenings')},flush=True)
if __name__=='__main__':main()
