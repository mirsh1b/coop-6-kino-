import assert from 'node:assert/strict';import fs from 'node:fs';import path from 'node:path';import {pathToFileURL} from 'node:url';
const root=path.resolve(process.argv[2]||'.'),src=path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),base=pathToFileURL(path.join(root,'assets/visual/')+'/').href;
const source=fs.readFileSync(src,'utf8').replace("j('art/units/E05.json')","j('art/units/E07.json')");
const {setup,palm,round,world}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
let poses=0,tests=0,gap=Infinity,near=Infinity,print=[],audience=[],frozen={},bad=[],sealed=[];
const ck=(c,why)=>{tests++;if(!c)bad.push(why);};
for(const n of [30,15,16]){
 const h=await setup('E07.S01.P'+n),raw=h.raw;
 for(const t of Array.from({length:Math.floor(raw.duration*10)+1},(_,i)=>i/10)){
  poses++;h.present(t);
  const a=Object.entries(h.actors);
  for(const [role,z]of a){const ds=round(h.cam.position.distanceTo(world(z.bones.head)));near=Math.min(near,ds);ck(ds>.335,[n,'near',role,t,ds]);}
  for(let i=0;i<a.length;i++)for(let j=i+1;j<a.length;j++){
   const x=world(a[i][1].group),y=world(a[j][1].group),d=round(Math.hypot(x.x-y.x,x.z-y.z));gap=Math.min(gap,d);ck(d>.335,[n,'collision',a[i][0],a[j][0],t,d]);
  }
  if(n===30){
   const q=h.read('lesson_screen',0,4.077,1.97,true),edges=[h.read('lesson_screen',-1.6,4.077,1.12),h.read('lesson_screen',1.60,4.077,2.83)];
   print.push([t,...q]);ck(Math.abs(q[0])<.57&&Math.abs(q[1])<.5&&!q[2]&&edges.every(e=>Math.abs(e[0])<.98&&Math.abs(e[1])<.98),[n,'screen obscured',t,q,edges]);
   const p=palm(h.actors.timur,'r');audience.push([t,round(p.y)]);
   if(t===0||t===1.4)frozen[t]=Object.fromEntries(a.map(([r,z])=>[r,world(z.group).toArray().map(round)]));
  }
  if(n===16&&t>=8.5&&t<=10.8){const q=h.read('lesson_sealed_folder',.04,-.015,.022,true);sealed.push([t,...q]);ck(Math.abs(q[0])<.8&&Math.abs(q[1])<.75&&!q[2],[n,'folder obscured',t,q]);}
  if(n!==30&&t===0){for(const [r,z]of a)ck(JSON.stringify(world(z.group).toArray().map(round))===JSON.stringify(frozen[1.4]?.[r]),[n,'cut discontinuity',r]);}
 }
}
ck(Math.max(...audience.map(v=>v[1]))-Math.min(...audience.map(v=>v[1]))>.18,['projector reaction stationary']);
console.log(JSON.stringify({poses,tests,gap,near,screen:print,handSpan:audience,sealed,badCount:bad.length,bad:bad.slice(0,22)}));if(!process.env.M4_DEBUG)assert.equal(bad.length,0);
