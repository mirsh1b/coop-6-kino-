/** Four same-camera frames of the production High stage; isolated stills, not an AV pass. */
import fs from 'node:fs';import path from 'node:path';import {createServer} from 'node:http';import {createRequire} from 'node:module';import {spawnSync} from 'node:child_process';
const require=createRequire(import.meta.url),{chromium}=require('playwright');
const root=path.resolve(process.argv[2]||'.'),before=path.resolve(process.argv[3]),out=path.resolve(process.argv[4]);
const r=spawnSync('python3',['-c',`import json
from server.campaign import Campaign
from server.rules import initial_world
from pathlib import Path
w=initial_world(); w['visited']=['E05.S06']
c=Campaign.from_disk(Path('.')); out={}
for role,i in (('denis',1),('vera',2)):
 s=next(x for x in c.project('E05.S06',role,w,{},lambda p:'/'+p)['shots'] if x['id']==f'E05.S06.P0{i}')
 out[role]={**s['visual'],'shotDurationMs':s['durationMs']}
print(json.dumps(out))
`],{cwd:root,encoding:'utf8'});if(r.status)throw Error(r.stderr);const shots=JSON.parse(r.stdout);
const srv=createServer((req,res)=>{
 const u=new URL(req.url,'http://127.0.0.1');
 if(u.pathname==='/'){res.setHeader('content-type','text/html');res.end('<!doctype html><meta charset=utf-8><style>body{margin:0}canvas{display:block;width:704px;height:396px}</style><canvas width=704 height=396></canvas>');return;}
 const old=u.searchParams.get('hair')==='before'&&['/assets/visual/actor21.glb','/assets/visual/actor22.glb'].includes(u.pathname);
 const f=old?path.join(before,path.basename(u.pathname)):path.resolve(root,'.'+u.pathname);
 if(!old&&!f.startsWith(root+'/assets/visual/')||!fs.existsSync(f)){res.writeHead(404);res.end();return;}
 res.setHeader('content-type',f.endsWith('.mjs')?'text/javascript':'application/octet-stream');fs.createReadStream(f).pipe(res);
});
await new Promise(r=>srv.listen(0,'127.0.0.1',r));let browser;
try{
 browser=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader','--disable-dev-shm-usage']});
 const page=await browser.newPage({viewport:{width:704,height:396}});
 await page.goto('http://127.0.0.1:'+srv.address().port);
 await page.evaluate(async()=>{window.stage=await (await import('/assets/visual/stage.mjs')).createStage(document.querySelector('canvas'));});
 for(const [role,desc] of Object.entries(shots))for(const mode of ['before','after']){
  const d={...desc,cast:desc.cast.map(c=>mode==='before'&&/actor2[12]\.glb$/.test(c.modelUrl)?{...c,modelUrl:c.modelUrl+'?hair=before'}:c)};
  const result=await page.evaluate(async info=>{
   await window.stage.prepare(info);if(!window.stage.draw(0,{sceneTimeMs:0,finalFrame:true}))throw Error('no High draw');
   const src=document.querySelector('canvas'),canvas=document.createElement('canvas');canvas.width=src.width;canvas.height=src.height;
   canvas.getContext('2d',{alpha:false}).drawImage(src,0,0);return {bytes:canvas.toDataURL('image/png').split(',')[1],quality:src.dataset.stageQuality,backend:src.dataset.stageBackend};
  },d);
  if(result.quality!=='high')throw Error('unsupported capture quality');
  const fp=path.join(out,role+'-'+mode+'.png');fs.writeFileSync(fp,Buffer.from(result.bytes,'base64'));
  console.log(JSON.stringify({role,mode,shot:d.shotId,timeMs:0,quality:result.quality,backend:result.backend,basename:path.basename(fp)}));
 }
}finally{await browser?.close();srv.close();}
