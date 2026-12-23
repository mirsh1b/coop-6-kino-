"""Finite six-chapter sampled resource-residency experiment, not a full playthrough."""
import sys,contextlib,json,threading,os,time,argparse
from pathlib import Path
q=argparse.ArgumentParser(description=__doc__);q.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[2]);q.add_argument('--out',type=Path,required=True)
q.add_argument('--browser',type=Path,help='Optional browser binary/wrapper; defaults to this checkout’s mesa_high.sh, using P52_QA_CHROMIUM and P52_QA_MESA_CACHE')
args=q.parse_args();src=args.root.resolve();out=args.out.resolve();reset='none'
if out==src or src in out.parents:raise SystemExit('write raw counters outside the checkout')
sys.path.insert(0,str(src/'tools/qa'));sys.path.insert(0,str(src));from checkpoint_preflight import prepare
from server.main import LANServer,COOKIE
from playwright.sync_api import sync_playwright
sids=['E01.S06','E02.S03','E03.S01','E04.S01','E05.S01','E06.S01']
hook="""
const st={};for(const kind of ['Buffer','Texture','Framebuffer','Renderbuffer','Program','VertexArray']){
 const p=WebGL2RenderingContext.prototype,cr=p['create'+kind],de=p['delete'+kind],live=new WeakSet();st[kind]={made:0,deleted:0};
 p['create'+kind]=function(...x){const a=cr.apply(this,x);if(a){live.add(a);st[kind].made++};return a};
 p['delete'+kind]=function(a){if(a&&live.has(a)){live.delete(a);st[kind].deleted++};return de.call(this,a)};
}globalThis.usage=()=>Object.fromEntries(Object.entries(st).map(([k,v])=>[k,v.made-v.deleted]));
"""
js="""async({reset,render})=>{const state=await(await fetch('/api/state?fresh=1')).json();const {Picture}=await import('/core/picture.mjs');const pic=window.pp||=new Picture({canvas:document.querySelector('canvas'),still:document.createElement('img'),film:document.createElement('video')});if(reset==='boundary'&&pic.scene&&pic.scene.chapter!==state.scene.chapter)pic.reset();if(!render)return;const start=performance.now();await pic.prepare(state.scene,state.self);const t=state.scene.durationMs*.48, shot=pic.pick(t);await pic.activate(shot);const displayed=pic.draw(t,{playing:true,forceFinalFrame:true});await new Promise(r=>setTimeout(r,75));return {id:state.scene.id,chapter:state.scene.chapter,submitted:!!pic.presentation&&displayed===shot,glLive:usage(),prepareSeconds:+((performance.now()-start)/1000).toFixed(2),heapMiB:Math.round((performance.memory?.usedJSHeapSize||0)/1048576),q:document.querySelector('canvas').dataset.stageQuality};}"""
with sync_playwright() as pw, contextlib.ExitStack() as stack:
 browser=pw.chromium.launch(executable_path=str((args.browser or src/'tools/qa/mesa_high.sh').resolve()),args=['--disable-dev-shm-usage']);ctx=browser.new_context(viewport={'width':800,'height':450});ctx.add_init_script(hook);p=ctx.new_page();rows=[]
 fixtures=[stack.enter_context(prepare(src,i,'a',extended_cut=True)) for i in sids]
 server=LANServer(('127.0.0.1',0),src,fixtures[0].game);thread=threading.Thread(target=server.serve_forever,args=(.05,),daemon=True);thread.start()
 host='http://127.0.0.1:'+str(server.server_port);p.route('**/scoped-qa-canvas',lambda route:route.fulfill(content_type='text/html',body='<canvas width="800" height="450" style="width:800px;height:450px"></canvas>'));p.goto(host+'/scoped-qa-canvas')
 try:
  for i,fix in zip(sids,fixtures):
   server.game=fix.game;ctx.add_cookies([dict(name=COOKIE,value=fix.credential_for('denis'),url=host,httpOnly=True,sameSite='Strict')])
   row=p.evaluate(js,{'render':True,'reset':reset});rows.append(row);print(i,row['glLive'],row['heapMiB'],flush=True);out.write_text(json.dumps(rows,indent=2))
 finally:ctx.close();browser.close();server.shutdown();server.server_close()
