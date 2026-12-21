/** Rebuild the two seat-scoped footage atlases from the real stage source.
 * Use browser system Chromium + playwright; no fake archive, new animation, or screen recording.
 * This is two isolated archive bakes, not a QA two-client run.
 */
import fs from 'node:fs';import path from 'node:path';import {createServer} from 'node:http';import {createRequire} from 'node:module';import {spawnSync} from 'node:child_process';
const require=createRequire(import.meta.url),root=path.resolve(process.argv[2]||'.');
// The default invocation still builds the original 'cell' asset. All modes bake
// only the two authentic, already-produced public pictures from the selected branch.
const variants=['cell','lens','correction'];
const variant=process.argv[3]||'cell', index=variants.indexOf(variant);
if(index<0)throw Error('Unknown archive variant');
const destination=path.resolve(process.argv[4]||path.join(root,'assets/visual/portraits'));
const inspect=process.argv.includes('--inspect');
const output=spawnSync('python3',['-c',`import json
from server.campaign import Campaign
from server.rules import initial_world
from pathlib import Path
import sys
index=int(sys.argv[1]); decision='D'+str(index+1)
w=initial_world(); w['visited']=['E01.S04']; w['flags']['E01.C02.denis']=decision
c=Campaign.from_disk(Path('.'));out={}
for i,seat in enumerate(('denis','vera')):
 sid=f'E01.S04.P{1+index*2+i:02}'
 s=next(x for x in c.project('E01.S04',seat,w,{},lambda p:'/'+p)['shots'] if x['id']==sid)
 assert s['variant']==decision and not s['visual'].get('portraits') and not s['visual'].get('cardUrl')
 out[seat]={**s['visual'],'shotDurationMs':s['durationMs']}
print(json.dumps(out))
`,String(index)],{cwd:root,encoding:'utf8',env:{...process.env,PYTHONDONTWRITEBYTECODE:'1'}});if(output.status!==0)throw Error(output.stderr);const shots=JSON.parse(output.stdout);
if(inspect){console.log(JSON.stringify(Object.fromEntries(Object.entries(shots).map(([role,shot])=>[role,{source:shot.shotId,clip:shot.clipUrl,durationMs:shot.shotDurationMs}]))));process.exit(0);}
fs.mkdirSync(destination,{recursive:true});
const {chromium}=require('playwright');
const srv=createServer((req,res)=>{if(req.url==='/'){res.setHeader('content-type','text/html');res.end('<!doctype html><meta charset=utf-8><style>html,body{margin:0}canvas{display:block;width:640px;height:360px}</style><canvas width=640 height=360></canvas>');return;}const f=path.resolve(root,'.'+req.url);if(!f.startsWith(root+'/assets/visual/')||!fs.existsSync(f)){res.writeHead(404);res.end();return;}res.setHeader('content-type',f.endsWith('.mjs')?'text/javascript':'application/octet-stream');fs.createReadStream(f).pipe(res);});
await new Promise(r=>srv.listen(0,'127.0.0.1',r));
let browser;try{
 browser=await chromium.launch({executablePath:process.env.CHROMIUM||'/usr/bin/chromium',headless:true,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader','--disable-dev-shm-usage']});
 const page=await browser.newPage({viewport:{width:640,height:360}});
 await page.goto('http://127.0.0.1:'+srv.address().port);
 await page.evaluate(async()=>{window.stage=await (await import('/assets/visual/stage.mjs')).createStage(document.querySelector('canvas'));});
 for(const [role,d] of Object.entries(shots)){
  const result=await page.evaluate(async({d})=>{
   const atlas=document.createElement('canvas'),sw=320,sh=180;atlas.width=sw*10;atlas.height=sh*12;
   const g=atlas.getContext('2d',{alpha:false}),src=document.querySelector('canvas');await window.stage.prepare(d);
   for(let f=0;f<120;f++){const ms=200+f*1000/12;if(!window.stage.draw(ms,{sceneTimeMs:ms,finalFrame:true}))throw Error('no source frame');
    g.drawImage(src, (f%10)*sw, Math.floor(f/10)*sh,sw,sh);
   }
   if(src.dataset.stageQuality!=='high')throw Error('no actual High source');
   return atlas.toDataURL('image/webp',.94).split(',')[1];
  },{d});
  fs.writeFileSync(path.join(destination,'e10_'+variant+'_'+role[0]+'.webp'),Buffer.from(result,'base64'));
  console.log(role+' '+variant+': 120 genuine High frames from '+d.shotId+'; no dialogue or GUI in texture');

 }
}finally{await browser?.close();srv.close();}
