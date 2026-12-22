import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import {armPair,foot} from './rig_pose_metrics.mjs';
// Numerical old/new diagnostics on the real office skeletons, both cameras.
// node tools/art_units/test_e01_office_steps.mjs . [previous stage.mjs]
const root=path.resolve(process.argv[2]||'.'), oldStage=process.argv[3]||null;
const code=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8')
  .replace('perform,dressVisible,B};','perform,dressVisible,B,motion,cameraFor,sheetFrame};')
  .replace('dressVisible,B,attachDressing}','dressVisible,B,motion,cameraFor,sheetFrame,attachDressing}')
  .concat('\nexport {model};');
const open=s=>import('data:text/javascript;base64,'+Buffer.from(s).toString('base64'));
const H=await open(code), P=oldStage?await open(code.replace("fs.readFileSync(path.join(vs,'stage.mjs'),'utf8')",`fs.readFileSync(${JSON.stringify(path.resolve(oldStage))},'utf8')`)):null;
const T=H.T, vis={denis:'assets/visual/actor01.glb',vera:'assets/visual/actor02.glb'};
async function cameraStage(m){
 const a={};for(const [r,f] of Object.entries(vis))a[r]=m.actorFrom(await m.model(f),r,new T.Texture());
 return {m,a,cam:new T.PerspectiveCamera(42,16/9,.06,110)};
}
const after=await cameraStage(H),prior=P?await cameraStage(P):null;
const frame=(v,setup,seat,variant,t)=>{
 const q={};
 for(const [role,a] of Object.entries(v.a)){
  const m=v.m.motion(role,'office',setup,t,t,variant);q[role]=m;
  v.m.perform(a,m,{speaker:null,mouth:0},t,t,setup,variant);
 }
 v.m.cameraFor(v.cam,{actors:v.a},{role:seat,set:'office',setup,variant,shotId:setup==='printer'?'E01.S01.P01':'E01.S01.P05',shotDurationMs:setup==='printer'?6600:10600},t,t);
 v.cam.updateMatrixWorld();
 return q;
};
// A now releases the working latch and yields to the right jamb before its planted turn.
const markers=[['printer','denis',5.40,4.90,5.84,['base']],['exit','vera',4.20,3.70,4.76,['C','D']],['exit','vera',5.49,4.71,6.28,['A','B']]];
const results=[];
for(const [setup,role,marker,lo,hi,variants] of markers)for(const seat of ['denis','vera'])for(const variant of variants){
 const sameHistoricMarks=prior && !(setup==='exit'&&['A','B'].includes(variant));
 let maxFeet=0,maxHands=0,maxYaw=0,maxPlantSlip=0,oriOnScreen=0,rootMotion=0,pivotFoot=0;
 let oldAt=null,afterAt=null,last=null;
 const take=(v,t)=>{
  const m=frame(v,setup,seat,variant,t)[role],a=v.a[role];
  const p=armPair(a),f=[foot(a,'l',m.feet?.l),foot(a,'r',m.feet?.r)],head=a.bones.head.getWorldPosition(new T.Vector3()).project(v.cam);
  return {m,h:[p.left.wrist,p.right.wrist],f,head,c:v.cam.position.clone(),q:v.cam.quaternion.clone(),fov:v.cam.fov};
 };
 const step=(a,b)=>{const yaw=(Math.atan2(Math.sin(b.m.yaw-a.m.yaw),Math.cos(b.m.yaw-a.m.yaw)))*180/Math.PI;
  return {yaw:Math.abs(yaw),feet:Math.max(...a.f.map((p,i)=>p.anchor.distanceTo(b.f[i].anchor))),hands:Math.max(...a.h.map((p,i)=>p.distanceTo(b.h[i])))};
 };
 for(let i=0;i<=Math.ceil((hi-lo+.14)*60);i++){
  const t=lo-.07+i/60,cur=take(after,t);
  if(last){
   const {yaw,feet,hands}=step(last,cur);maxFeet=Math.max(maxFeet,feet);maxHands=Math.max(maxHands,hands);maxYaw=Math.max(maxYaw,yaw);
   const v=['l','r'].map(k=>last.m.feet?.[k]&&cur.m.feet?.[k]&&last.m.feet[k].distanceTo(cur.m.feet[k])<1e-8);
   if(v.every(Boolean))pivotFoot++;else if(t>lo+.0167&&t<hi)assert.ok(v.some(Boolean),'leave a single exact supporting mark');
   for(let i=0;i<2;i++)if(v[i])maxPlantSlip=Math.max(maxPlantSlip,last.f[i].anchor.distanceTo(cur.f[i].anchor));
  }
  if(Math.abs(cur.head.x)<1&&Math.abs(cur.head.y)<1&&cur.head.z>-1&&cur.head.z<1)oriOnScreen++;
  if(sameHistoricMarks){
   const b=take(prior,t);
   rootMotion=Math.max(rootMotion,b.m.pos.distanceTo(cur.m.pos));
   assert.ok(b.c.distanceTo(cur.c)<1e-12&&b.q.angleTo(cur.q)<1e-7&&b.fov===cur.fov,'all camera parameters are unchanged');
   if(t<lo||t>=hi){
    assert.ok(Math.abs(b.m.yaw-cur.m.yaw)<1e-10);
    assert.ok(b.f.every((p,i)=>p.anchor.distanceTo(cur.f[i].anchor)<1e-10),'original first/last plants outside authored window');
    assert.ok(b.h.every((p,i)=>p.distanceTo(cur.h[i])<1e-10),'original hands outside authored window');
   }
  }
  last=cur;
 }
 afterAt=step(take(after,marker-1/60),take(after,marker));
 if(sameHistoricMarks)oldAt=step(take(prior,marker-1/60),take(prior,marker));
 assert.ok(rootMotion<1e-12&&oriOnScreen>=10&&pivotFoot>=2);
 assert.ok(maxYaw<2.8&&maxFeet<.038&&maxHands<.023&&maxPlantSlip<.0085,
  JSON.stringify({setup,role,seat,variant,maxYaw,maxFeet,maxHands,maxPlantSlip}));
 if(oldAt){assert.ok(afterAt.yaw<oldAt.yaw/15&&afterAt.feet<oldAt.feet/12&&afterAt.hands<oldAt.hands/12);}
 results.push({setup,role,seat,variant,marker,oldAt,afterAt,maxFeet,maxHands,maxYaw,maxPlantSlip,rootMotion,oriOnScreen});
}
if(P)for(const set of ['office','square','location'])for(const setup of ['printer','exit','radio','partner','record','square-left','square-right','measured'])
 for(const role of ['denis','vera','anton','worker','major','lida','asya','nina','adulta','adultb','timur','archivist'])
 for(const variant of ['A','B','C','D','base'])for(let i=0;i<=100;i++){
  const t=i*.15;
  if(set==='office'&&setup==='exit'&&['A','B'].includes(variant)&&['denis','vera'].includes(role))continue; // separately covered by the A latch/clearance test
  if(set==='office'&&((setup==='printer'&&role==='denis'&&t>=4.90&&t<5.84)||(setup==='exit'&&role==='vera'&&t>=3.70&&t<4.76)))continue;
  const a=H.motion(role,set,setup,t,t,variant),b=P.motion(role,set,setup,t,t,variant);
  assert.deepEqual(JSON.parse(JSON.stringify(a)),JSON.parse(JSON.stringify(b)),'all other motion setups byte-identical');
 }
console.log(JSON.stringify(results));
