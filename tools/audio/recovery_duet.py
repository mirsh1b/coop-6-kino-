"""Private controlled real Chromium/AudioContext experiment using role-correct tickets
and the exact unmodified E02 native save/OGG. Not a complete gameplay acceptance."""
import asyncio,base64,json,re,shutil,subprocess,sys,tempfile
from pathlib import Path
from playwright.async_api import async_playwright
import argparse
parser=argparse.ArgumentParser(description=__doc__)
for name in ('baseline','candidate','checkpoint','browser','out'):parser.add_argument('--'+name,required=True,type=Path)
args=parser.parse_args();baseline=args.baseline.resolve();fix=args.candidate.resolve();cp=args.checkpoint.resolve();exe=args.browser.resolve();out=args.out.resolve()
if out.exists() or any(out.is_relative_to(r) for r in (baseline,fix,cp)):raise SystemExit('Use a NEW local private output directory outside both checkouts')
out.mkdir(parents=True,mode=0o700);hook=fix/'tools/audio/qa-capture.mjs';sha=json.loads((cp/'checkpoint.json').read_text())['build']
if not re.fullmatch('[a-f0-9]{40}',sha):raise ValueError('full clean baseline commit required')
# Consume an ordinary unmodified host, no mutation/admin endpoints. QA/renderer overlays
# are deliberately absent. Only the two released role projections authorize dialogue.
for name in ('server/main.py','server/campaign.py'):
 if (baseline/name).read_bytes()!=subprocess.check_output(['git','-C',str(baseline),'show',sha+':'+name]):raise ValueError('baseline host differs from native checkpoint')
async def main():
 with tempfile.TemporaryDirectory(prefix='p52-boundary-') as td:
  data=Path(td)/'saves';shutil.copytree(cp/'saves',data)
  host=subprocess.Popen([sys.executable,'-Bu',str(baseline/'server/main.py'),'--no-browser','--bind','127.0.0.1','--port','0','--data-dir',str(data)],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True)
  try:
   u=''
   for _ in range(12):
    l=host.stdout.readline();m=re.search(r'(http://127\.0\.0\.1:\d+)',l)
    if m:u=m[1];break
   assert u
   async with async_playwright() as pw:
    async def one(mode,seat):
     folder=out/mode/seat;folder.mkdir(parents=True,exist_ok=True);h=await pw.chromium.launch(headless=True,executable_path=str(exe),args=['--disable-gpu','--disable-dev-shm-usage','--autoplay-policy=no-user-gesture-required']);context=await h.new_context(storage_state=str(cp/(seat+'.json')));p=await context.new_page();packets=[]
     async def recorder(_,d):packets.append(d)
     try:
      await p.expose_binding('__p52AudioChunk',recorder);await p.add_init_script(path=hook)
      async def deliver(r):
       path=r.request.url.rsplit('/',1)[-1]
       if path=='index':return await r.fulfill(content_type='text/html',body='<button>Пуск звука</button>')
       allowed=('mixer.mjs','speech-window.mjs','take-bed.mjs','speech-shape.mjs')
       assert path in allowed,path;body=subprocess.check_output(['git','-C',str(baseline),'show',sha+':client/core/'+path]) if mode=='baseline' else (fix/'client/core'/path).read_bytes()
       await r.fulfill(content_type='text/javascript',body=body)
      await p.route('**/__qa_native_horizon/*',deliver);await p.goto(u+'/__qa_native_horizon/index')
      b=await p.evaluate("""async()=>{const {SceneMixer}=await import('./mixer.mjs');const s=await(await fetch('/api/state?fresh=1')).json();window.m=new SceneMixer();window.c=s.scene.cues.find(c=>c.lineId==='E02.L008');if(!c||!c.url)throw Error('no granted cue');document.querySelector('button').onclick=()=>{window.unlocked=m.unlock();};return {role:s.self.role,id:c.lineId,at:c.atMs,duration:c.durationMs,scene:s.scene.id,rev:s.sceneRev,phase:s.phase};}""")
      assert b['role']==seat and b['scene']=='E02.S02' and b['id']=='E02.L008';await p.get_by_role('button').click()
      await p.evaluate("""async()=>{await unlocked;await m.prepare('isolated-own-grant',[c],null,{owner:'own'});await __p52StartAudio();}""")
      await p.wait_for_timeout(300)
      first=await p.evaluate("""()=>{const before=performance.timeOrigin+performance.now();m.update(1334,true,1,{untilMs:2718});return {wall:before,contextMs:m.context.currentTime*1000};}""")
      # No further real JS film tick during the interval; the browser audio thread runs normally.
      await p.wait_for_timeout(4950)
      second=await p.evaluate("""()=>{m.update(2718,false);const floor=Math.max(0,...m.heard.values())*1000;const now=performance.timeOrigin+performance.now();m.update(2718,true,1,{untilMs:3518});return {wall:now,contextMs:m.context.currentTime*1000,rememberedMs:floor};}""")
      await p.wait_for_timeout(1450)
      summary=await p.evaluate("""async()=>{m.update(3518,false);return await __p52StopAudio();}""");assert summary['lost']==0 and summary['graphCount']==1
      (folder/'game-mix.webm').write_bytes(b''.join(base64.b64decode(x['base64']) for x in packets if x['kind']=='chunk'))
      (folder/'meta.json').write_text(json.dumps({'build':sha,'role':seat,'observedAuthorizedEntry':b,'first':first,'second':second,'audio':summary,'controlledTicks':[1334,2718,3518]},indent=2));print(mode,seat,summary['chunkCount'],'floor',second['rememberedMs'],flush=True)
     finally:await context.close();await h.close()
    for mode in ('baseline','corrected'):await asyncio.gather(one(mode,'denis'),one(mode,'vera'))
  finally:host.terminate();host.wait()
asyncio.run(main())
