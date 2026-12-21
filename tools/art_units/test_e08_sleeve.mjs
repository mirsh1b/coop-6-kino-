// Measured distinct contact wearer's cuff and responder's hand, ground and
// immobile world/camera on one absolute take; does not certify playback.
import assert from 'node:assert/strict';import fs from 'node:fs';import path from 'node:path';
const root=path.resolve(process.argv[2]||'.'),variant=process.argv[3]||'Nsafe_Tloss',src=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8').replace("const row=j('art/units/E05.json').shots[sid],sc=","const base=j('art/catalog.json').shots[sid];const row={...base,...base.performances."+variant+"},sc=");
const {setup,world,palm,round,bl}=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64')),h=await setup('E08.T01.M'),w=h.actors.timur,d=h.actors.denis;
let r={contacts:[],closest:2,ground:[],worldMotion:0,cameraMotion:0,occlusion:[],cameraHeight:0,liveDrift:0},lock=null,live=null;
const search=['upperarm_l','upperarm_r','lowerarm_l','lowerarm_r','hand_l','hand_r','spine_03','spine_02'];
for(const t of [99.2,99.5,99.8,100,100.2,100.4,100.54,100.6,100.8,100.89,100.93,101.1,101.3,101.6,102,104.05,105,109,113.1,115.5,122,127,132,135]){
 h.present(t);
 if(t<102){
  const pp=palm(d,'l'),cl=h.pt('take_cloth_edge');let min=9,name;
  for(const s of search){const p=world(w.bones[s]),parent=world(w.bones[s].parent);for(let n=0;n<11;n++){const q=p.clone().lerp(parent,n/10).distanceTo(pp);if(q<min){min=q;name=s;}}}
  if(t>99.79&&t<=100.93)r.closest=Math.min(r.closest,round(min));
  r.contacts.push([t,name,round(min),bl(pp),round(pp.distanceTo(cl))]);
 }else if(t>=104.05){
  const keys=['head','spine_03','upperarm_l','upperarm_r','lowerarm_l','lowerarm_r','hand_l','hand_r','thigh_l','calf_l','foot_l','foot_r'];
  const b=keys.map(k=>world(w.bones[k]));
  if(!lock){lock=[...b,h.cam.position.clone(),h.cam.quaternion.clone()];live=world(d.bones.head);r.ground=keys.map((k,i)=>[k,...bl(b[i])]);r.cameraHeight=round(h.cam.position.y);}
  b.forEach((v,i)=>{r.worldMotion=Math.max(r.worldMotion,round(v.distanceTo(lock[i])));});r.cameraMotion=Math.max(r.cameraMotion,round(h.cam.position.distanceTo(lock.at(-2))),round(h.cam.quaternion.angleTo(lock.at(-1))));r.liveDrift=Math.max(r.liveDrift,round(world(d.bones.head).distanceTo(live)));
  const p=world(d.bones.head),point=p.clone().project(h.cam),hit=h.hit(p,d.group,true);r.occlusion.push([t,round(point.x),round(point.y),hit??'']);
 }
}
console.log(JSON.stringify(r));assert.equal(r.worldMotion,0);assert(r.cameraMotion<.004);assert(r.liveDrift>.15);assert(r.closest<.052,'no sleeve contact');assert(r.contacts.find(x=>x[0]===100.54)[2]<.065,'seam does not release at sleeve');assert(r.cameraHeight>.065);for(const q of r.ground)assert(q.at(-1)>.006,'penetration: '+q[0]);
