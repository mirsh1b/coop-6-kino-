// Test the affected wearer and the observer separately in the real mounted rig.
import assert from 'node:assert/strict';import fs from 'node:fs';import path from 'node:path';
const root=path.resolve(process.argv[2]||'.'),variant=process.argv[3]||'Nsafe_Twound';const src=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8').replace("const row=j('art/units/E05.json').shots[sid],sc=","const base=j('art/catalog.json').shots[sid];const row={...base,...base.performances."+variant+"},sc=");
const {setup,world,round,palm}=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'));
let report={variant,poses:0,face:[],wearer:[],headSpan:[],still:0,violations:[],grip:[]};let bottom=9,top=0;
for(const [ch,target]of [['K','timur'],['M','denis']]){
 const h=await setup('E08.T01.'+ch);let frozen=null;
 for(let i=0;i<=180;i++){
  const t=90+i*.25;h.present(t);report.poses++;const a=h.actors.timur,head=world(a.bones.head),cam=h.cam.position;
  if(t>103&&variant.endsWith('Twound')){bottom=Math.min(bottom,head.y);top=Math.max(top,head.y);if(ch==='M'&&t>=104){const p=world(a.group),r=Math.hypot(p.x-cam.x,p.z-cam.z);if(r<.279||r>.294||cam.y<.95||cam.y>1.16)report.violations.push([ch,t,'detached',round(r),round(cam.y)]);}}
  if(t>=108&&variant.endsWith('Tloss')){
   if(!frozen)frozen=[head.clone(),cam.clone(),h.cam.quaternion.clone()];
   if(ch==='M'){report.still=Math.max(report.still,round(head.distanceTo(frozen[0])),round(cam.distanceTo(frozen[1])),round(h.cam.quaternion.angleTo(frozen[2])));}
  }
  if([100,101.5,102.5,105,107,109,112,115,123,128,134].includes(t)){
   const a=h.actors[target],p=world(a.bones.head),uv=p.clone().project(h.cam),hit=h.hit(p,a.group,true);
   const item=[ch,t,target,round(uv.x),round(uv.y),hit??'',!hit&&Math.abs(uv.x)<.91&&Math.abs(uv.y)<.96&&uv.z>-1&&uv.z<1];
   report[ch==='M'?'wearer':'face'].push(item);
  }
  if(variant.endsWith('Tloss')&&t>102&&t%2===0){const cloth=h.pt('take_cloth_edge'),hand=palm(h.actors.denis,'l'),d=cloth.distanceTo(hand);report.grip.push(round(d));}
 }
}
report.headSpan=[round(bottom),round(top)];console.log(JSON.stringify(report));assert(!report.violations.length);
if(variant.endsWith('Twound')){assert(bottom>.85&&top<1.20);assert(report.face.filter(q=>q.at(-1)).length>=4);assert(report.wearer.filter(q=>q.at(-1)).length>=4);}
else{assert(report.still<.0002);assert(Math.max(...report.grip)<.12);}
