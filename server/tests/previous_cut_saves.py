"""Cross-build legacy montage saves, isolated from the user's saved data.
Two native HTTP peers and deterministic clocks; this is not a film review.
Old and new runtime modules are separately imported in short-lived processes.
"""
from pathlib import Path
import tempfile,subprocess,sys,json,threading,shutil,contextlib,argparse
SEATS=('denis','vera')
CASES={'E05.S05':'E05.S06','E05.S08':'E05.S09','E05.S10':'E06.S01','E06.S01':'E06.S02'}
def need(ok,msg):
 if not ok:raise RuntimeError(msg)
def worker(stage,root,folder,target,payload):
 sys.path.insert(0,str(root))
 from server.game import Game
 from server.main import LANServer,COOKIE
 from server.campaign import Campaign
 from server.store import SaveStore
 from server.tests.prepare_checkpoint import Peer
 camp=Campaign.from_disk(root);clock=[100000]
 if stage=='seed':
  from tools.qa.checkpoint_preflight import prepare
  # The old executable prepares an old file using a lawful prefix, with both
  # previously joined seats reserved. No save fixture is fabricated/rewritten.
  with prepare(root,target,'a') as ready:
   tokens={s:ready.credential_for(s) for s in SEATS}
   shutil.copytree(ready.game.store.directory,folder)
 else:tokens=payload['tokens']
 g=Game(camp,SaveStore(folder),root/'assets',lambda:clock[0],lambda:clock[0])
 with LANServer(('127.0.0.1',0),root,g) as host:
  th=threading.Thread(target=host.serve_forever,kwargs={'poll_interval':.02},daemon=True);th.start()
  try:
   with contextlib.ExitStack() as stack:
    peers={role:Peer(host.server_port,COOKIE+'='+val) for role,val in tokens.items()}
    for p in peers.values():stack.callback(p.http.close)
    def both():return {s:p.call('/api/state') for s,p in peers.items()}
    v=both();rev=v['denis']['sceneRev']
    need(all(v[s]['scene']['id']==target and v[s]['self']['role']==s for s in SEATS),'restored role/scene mismatch')
    need('edition.standard50' not in g.s['world']['flags'],'old edition was overwritten')
    if stage=='restore':
     need(g.s['world']==payload['world'] and g.s['metrics']==payload['metrics'] and g.s['elapsedMs']==payload['elapsed'],'changed legacy history or timestamp')
     need(all(v[s]['self']['character']==payload['actors'][s] for s in SEATS),'changed character')
    for s,p in peers.items():p.action('loaded',rev=rev)
    if stage=='seed':
     for _ in range(7):clock[0]+=700;v=both()
     need(g.s['elapsedMs']>0 and g.s['phase']=='playing','old file not inside cut')
     g._save(camp.scenes[target]['chapter'])
     return dict(tokens=tokens,world=g.s['world'],metrics=g.s['metrics'],elapsed=g.s['elapsedMs'],
                 actors={s:v[s]['self']['character'] for s in SEATS})
    for _ in range(110):
     clock[0]+=700;v=both()
     if v['denis']['phase']=='choice':
      dec=camp.scenes[target]['decision'];plan=json.loads((root/'story/tests/routes/a.json').read_bytes())[dec['key']]
      ordered=SEATS[::-1] if dec.get('order')=='veraFirst' else SEATS
      for s in ordered:peers[s].action('choice',rev=rev,key=dec['key'],option=plan[s])
      v=both()
     if v['denis']['scene']['id']!=target:break
    need(all(v[s]['scene']['id']==CASES[target] and v[s]['sceneRev']==rev+1 for s in SEATS),'old route changed on restart')
    return {'preserved':True,'bothSeatsAdvanced':True}
  finally:host.shutdown();th.join(timeout=3)
def step(stage,root,folder,scene,data):
 result=subprocess.run([sys.executable,'-B',str(Path(__file__).resolve()),stage,str(root),str(folder),scene],
   input=json.dumps(data).encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=False)
 if result.returncode:raise RuntimeError(result.stderr.decode()[-1500:])
 return json.loads(result.stdout)
def exercise(old,new):
 checked=0
 with tempfile.TemporaryDirectory(prefix='p52-cut-compat-') as name:
  root=Path(name)
  for scene in CASES:
   src=root/('old-'+scene);seed=step('seed',old,src,scene,{})
   for mode in ('pair','mirror'):
    dest=root/(mode+'-'+scene);shutil.copytree(src,dest)
    if mode=='mirror':(dest/'session.json').unlink()
    state=step('restore',new,dest,scene,seed)
    need(state=={'preserved':True,'bothSeatsAdvanced':True},'incomplete restoration');checked+=1
 return dict(olderCheckpoints=len(CASES),nativeRestores=checked,roleViews=2*checked,oldBranchRetained=True,acceptedScenes=0)
if __name__=='__main__':
 if len(sys.argv)>1 and sys.argv[1] in ('seed','restore'):
  # Private parent pipe only. No credentials in arguments, files or reports.
  print(json.dumps(worker(sys.argv[1],Path(sys.argv[2]),Path(sys.argv[3]),sys.argv[4],json.load(sys.stdin))))
 else:
  cli=argparse.ArgumentParser(description=__doc__);cli.add_argument('--old-root',required=True,type=Path);cli.add_argument('--new-root',type=Path,default=Path(__file__).resolve().parents[2]);args=cli.parse_args()
  print(json.dumps(exercise(args.old_root.resolve(),args.new_root.resolve()),sort_keys=True))
