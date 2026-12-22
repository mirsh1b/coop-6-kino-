"""One fixed pair of authorized High lenses; native full-pixel before/after buffers.
Diagnostic only, not a two-human A/V test. Independent fresh contexts, same GL and art.
"""
import argparse,base64,json,sys,tempfile,threading,hashlib,time
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlparse
from PIL import Image,ImageChops
import numpy as np
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser();p.add_argument('checkout',type=Path);p.add_argument('before',type=Path);p.add_argument('after',type=Path);p.add_argument('recipe',type=Path);p.add_argument('browser',type=Path);p.add_argument('out',type=Path);p.add_argument("--control",type=Path);a=p.parse_args();root=a.checkout.resolve();a.out.mkdir(parents=True,exist_ok=False);sys.path[:0]=[str(root),str(root/'tools/qa')];import checkpoint_preflight as cp
c=cp.Campaign.from_disk(root);w,*_=cp._prefix(c,json.loads(a.recipe.read_bytes()),'E08.S03');shots={};assets=set()
for role in ('denis','vera'):
 sc=c.project('E08.S03',role,w,{},lambda path:'/'+path.lstrip('/'));s=sc['shots'][0];v=s['visual'];shots[role]=dict(v,shotDurationMs=s['durationMs'],character=w['actors'][role],takeId=sc['takeId'],takeOffsetMs=sc['takeOffsetMs'],takeDurationMs=sc['takeDurationMs']);assets|={v['modelUrl'],v['clipUrl'],v['dressing']['modelUrl'],*[p['modelUrl'] for p in v['cast']]}
class Serve(BaseHTTPRequestHandler):
 def log_message(self,*_):pass
 def do_GET(self):
  p=urlparse(self.path).path;kind='application/octet-stream'
  if p=='/': b=b'<!doctype html><meta charset=utf-8><style>body{margin:0}canvas{display:block;width:960px;height:540px}</style><canvas width=960 height=540></canvas>';kind='text/html'
  elif p in assets:b=(root/p.lstrip('/')).read_bytes()
  else:
   part=p.split('/');valid=part[:2] in (['','before'],['','after']);rel='/'.join(part[2:]);engine={'stage.mjs','look.mjs','motion.mjs','portrait_atlas.mjs','skin_frusta.mjs','reading_box_surface.mjs','vendor/three.mjs','vendor/gltf.mjs','vendor/geometry.mjs','vendor/skeleton.mjs'}
   if not valid or rel not in engine:self.send_error(404);return
   src=(a.before if part[1]=='before' else a.after)/rel
   if not src.is_file():src=root/'assets/visual'/rel
   if not src.is_file():self.send_error(404);return
   b=src.read_bytes();kind='text/javascript'
   # Read-only observation of the exact native Three counters for each frame.
   if rel=='stage.mjs':
    needle=b'renderer.render(w.scene,camera);';assert b.count(needle)==1;b=b.replace(needle,needle+b'canvas.dataset.abTriangles=String(renderer.info.render.triangles);canvas.dataset.abCalls=String(renderer.info.render.calls);');
  self.send_response(200);self.send_header('Content-Type',kind);self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
sv=ThreadingHTTPServer(('127.0.0.1',0),Serve);threading.Thread(target=sv.serve_forever,daemon=True).start();stats=[]
try:
 with sync_playwright() as pw:
  browser=pw.chromium.launch(executable_path=str(a.browser.resolve()),args=['--disable-dev-shm-usage','--enable-unsafe-swiftshader','--disable-renderer-backgrounding']);
  for ver in (['before'] if a.control else ['before','after']):
   page=browser.new_page(viewport={'width':960,'height':540},device_scale_factor=1);page.goto(f'http://127.0.0.1:{sv.server_port}/');page.evaluate('''async ver=>{window.canvas=document.querySelector('canvas');window.stage=await (await import('/'+ver+'/stage.mjs')).createStage(canvas);}''',ver);
   for role,d in shots.items():
    page.evaluate('d=>stage.prepare(d)',d);
    for t in (250,15250,30125):
     q=page.evaluate('''({t,offset})=>{const gl=canvas.getContext('webgl2'),begin=performance.now();if(!stage.draw(t,{sceneTimeMs:t,takeTimeMs:t+offset,finalFrame:true,speaker:null,mouth:0}))throw Error('no High frame');gl.finish();const ms=performance.now()-begin;const ext=gl.getExtension('WEBGL_debug_renderer_info');const png=canvas.toDataURL('image/png').split(',')[1];if(canvas.dataset.stageQuality!=='high'||canvas.width!==960||canvas.height!==540)throw Error('not native High');return {renderer:gl.getParameter(ext.UNMASKED_RENDERER_WEBGL),ms,triangles:+canvas.dataset.abTriangles,calls:+canvas.dataset.abCalls,png};}''',{'t':t,'offset':d['takeOffsetMs']});(a.out/f'{ver}-{role}-{t}.png').write_bytes(base64.b64decode(q.pop('png')));q.update(role=role,ver=ver,t=t);stats.append(q);print(ver,role,t,q['triangles'],round(q['ms']),flush=True)
   page.close()
  browser.close()
finally:sv.shutdown();sv.server_close()
if a.control:
 results=[]
 for role in shots:
  for t in (250,15250,30125):
   arr=lambda path:np.asarray(Image.open(path).convert('RGB')).astype('int16');name=f'before-{role}-{t}.png';pre=arr(a.control/name);post=arr(a.out/name);d=abs(pre-post);other=arr(a.control/f'after-{role}-{t}.png');diff2=abs(other-post);results.append({'role':role,'ms':t,'unchangedBuildChangedPixels':int((d.max(axis=2)>0).sum()),'unchangedBuildMaxDelta':int(d.max()),'afterVsRepeatChangedPixels':int((diff2.max(axis=2)>0).sum()),'afterVsRepeatMaxDelta':int(diff2.max())})
 (a.out/'report.json').write_text(json.dumps(results,indent=2));print(json.dumps(results));raise SystemExit
results=[]
for role in shots:
 for t in (250,15250,30125):
  pre=np.asarray(Image.open(a.out/f'before-{role}-{t}.png').convert('RGB')).astype('int16');post=np.asarray(Image.open(a.out/f'after-{role}-{t}.png').convert('RGB')).astype('int16');diff=abs(pre-post);a0,b0=[x for x in stats if x['role']==role and x['t']==t];results.append({'role':role,'ms':t,'pixelCount':int(diff.shape[0]*diff.shape[1]),'changedPixels':int((diff.max(axis=2)>0).sum()),'maxChannelDelta':int(diff.max()),'beforeTris':a0['triangles'],'afterTris':b0['triangles'],'beforeCalls':a0['calls'],'afterCalls':b0['calls']});
report={'scope':'native High fixed physical cameras with actual shadows; not a realtime or A/V certification','buffers':[960,540],'diagnostic':stats,'comparison':results};(a.out/'report.json').write_text(json.dumps(report,indent=2));print(json.dumps(results));
