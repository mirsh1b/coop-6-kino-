import assert from 'node:assert/strict';import fs from 'node:fs';import path from 'node:path';import {pathToFileURL} from 'node:url';
const root=path.resolve(process.argv[2]||'.'),src=path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs');
const source=fs.readFileSync(src,'utf8').replace("j('art/units/E05.json')","j('art/units/E10.json')");
const {setup,palm,round,world}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
let poses=0,tests=0,near=Infinity,maxGrip=0,clues=[],bad=[];
const ck=(c,why)=>{tests++;if(!c)bad.push(why);};
for(const n of [7,8]){
 const h=await setup('E10.S02.P0'+n),m=h.actors;
 ck(Object.keys(m).join(',')==='major',[n,'archive characters duplicated as live actors']);
 for(let i=0;i<=40;i++){
  const t=14+i/4;poses++;h.present(t);
  const a=m.major;const d=round(world(a.bones.head).distanceTo(h.cam.position));near=Math.min(near,d);ck(d>.36,[n,t,'camera',d]);
  for(const [s,k] of [['l',1],['r',-1]]){
   const ds=round(palm(a,s).distanceTo(h.pt('contest_archive_copy',k*.079,.031,.009)));
   maxGrip=Math.max(maxGrip,ds);ck(ds<.046,[n,t,'copy grip',s,ds]);
  }
  if(t<=19){
   const q=h.read('contest_screen',.06,6.408,2.16,true);let area=0;
   for(const dx of [-1.25,-.6,0,.62,1.2])for(const dz of [-.54,0,.52]){
    const v=h.read('contest_screen',.06+dx,6.408,2.16+dz,true);
    if(Math.abs(v[0])<.98&&Math.abs(v[1])<.98&&!v[2])area++;
   }
   clues.push([n,t,'monitor',q,area]);
   ck(Math.abs(q[0])<.7&&Math.abs(q[1])<.62&&!q[2]&&area>=13,[n,t,'unreadable history screen',q,area]);
  }
  if(t>=23.25){const q=h.read('contest_archive_folder',.010,0,.030,true);clues.push([n,t,'folder',q]);ck(Math.abs(q[0])<.8&&Math.abs(q[1])<.85&&!q[2],[n,t,'unreadable forward match',q]);}
 }
}
console.log(JSON.stringify({poses,tests,near,maxGrip,clues,badCount:bad.length,bad:bad.slice(0,39)}));if(!process.env.M4_DEBUG)assert.equal(bad.length,0);
