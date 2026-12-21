/** Rebuild the authorized stop images from the real stage source.
 * Use browser system Chromium + playwright; no fake archive, new animation, or screen recording.
 * Each plate is an isolated source still, not a QA two-client run. Pass variants (e.g. BCD) to rebuild only new plates.
 */
import fs from 'node:fs';import path from 'node:path';import {createServer} from 'node:http';import {createRequire} from 'node:module';import {spawnSync} from 'node:child_process';
const require=createRequire(import.meta.url),{chromium}=require('playwright'),root=path.resolve(process.argv[2]||'.');
const variants=process.argv[3]||'ABCD';if(!/^[A-D]+$/.test(variants)||new Set(variants).size!==variants.length)throw Error('choose distinct A-D');
const output=spawnSync('python3',['-c',`import json
from server.campaign import Campaign
from server.rules import initial_world
from pathlib import Path
c=Campaign.from_disk(Path('.'))
out=[]
for variant in ${JSON.stringify(variants)}:
 w=initial_world(); w['visited']=['E01.S01',f'E01.S02{variant}','E07.S01']; w['flags']['opening.publicClip']=variant
 for seat in ('denis','vera'):
  s=next(x for x in c.project(f'E01.S02{variant}',seat,w,{},lambda p:'/'+p)['shots'] if x['atMs']==10600)
  a=next(x for x in c.project('E07.S01',seat,w,{},lambda p:'/'+p)['shots'] if x['atMs']==10600)
  assert s['visual']==a['visual'] and s['variant']==a['variant']==variant
  assert not s['visual'].get('portraits') and not s['visual'].get('cardUrl')
  out.append([variant,seat,{**s['visual'],'shotDurationMs':s['durationMs'],'archiveDurationMs':a['durationMs']}])
print(json.dumps(out))
`],{cwd:root,encoding:'utf8'});if(output.status!==0)throw Error(output.stderr);const shots=JSON.parse(output.stdout);
const srv=createServer((req,res)=>{if(req.url==='/'){res.setHeader('content-type','text/html');res.end('<!doctype html><meta charset=utf-8><style>html,body{margin:0}canvas{display:block;width:640px;height:360px}</style><canvas width=640 height=360></canvas>');return;}const f=path.resolve(root,'.'+req.url);if(!f.startsWith(root+'/assets/visual/')||!fs.existsSync(f)){res.writeHead(404);res.end();return;}res.setHeader('content-type',f.endsWith('.mjs')?'text/javascript':'application/octet-stream');fs.createReadStream(f).pipe(res);});
await new Promise(r=>srv.listen(0,'127.0.0.1',r));
let browser;try{
 browser=await chromium.launch({executablePath:process.env.CHROMIUM||'/usr/bin/chromium',headless:true,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader','--disable-dev-shm-usage']});
 const page=await browser.newPage({viewport:{width:640,height:360}});
 await page.goto('http://127.0.0.1:'+srv.address().port);
 await page.evaluate(async()=>{window.stage=await (await import('/assets/visual/stage.mjs')).createStage(document.querySelector('canvas'));});
 for(const [variant,role,d] of shots){
  const frame=sha=>page.evaluate(async sha=>{await window.stage.prepare(sha);if(!window.stage.draw(2980,{sceneTimeMs:13580,finalFrame:true}))throw Error('source frame was not drawn');
    const src=document.querySelector('canvas');const c=document.createElement('canvas');c.width=src.width;c.height=src.height;const g=c.getContext('2d',{alpha:false});g.drawImage(src,0,0);const rgba=g.getImageData(0,0,c.width,c.height).data;
    let sum=0,sq=0,n=0;for(let i=0;i<rgba.length;i+=16){const x=(rgba[i]+rgba[i+1]+rgba[i+2])/3;sum+=x;sq+=x*x;n++;}
    return{bytes:c.toDataURL('image/webp',.94).split(',')[1],sd:Math.sqrt(sq/n-(sum/n)**2),quality:src.dataset.stageQuality,backend:src.dataset.stageBackend};
  },sha);
  const result=await frame(d);const archive=await frame({...d,shotDurationMs:d.archiveDurationMs});
  if(result.bytes!==archive.bytes)throw Error('archive cut changed source staging '+role);
  if(result.sd<12||result.quality!=='high')throw Error('blank or non-High source frame');
  fs.writeFileSync(path.join(root,'assets/visual/portraits/e07_archive_'+variant.toLowerCase()+'_'+role[0]+'.webp'),Buffer.from(result.bytes,'base64'));
  console.log(JSON.stringify({role,variant,source:d.shotId,sceneTime:13580,shotTime:2980,sourceDuration:d.shotDurationMs,archiveDuration:d.archiveDurationMs,exactSourceMatch:true,sd:result.sd,backend:result.backend,quality:result.quality}));
 }
}finally{await browser?.close();srv.close();}
