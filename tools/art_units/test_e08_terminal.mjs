// Native GLBs, film-time clock, rig and staging. Measured physical rehearsal,
// not production 1× paired sound or acceptance. Supply reached variant explicitly.
import assert from 'node:assert/strict';import fs from 'node:fs';import path from 'node:path';
const root=path.resolve(process.argv[2]||'.'),variant=process.argv[3]||'Nwound_Tsafe',previous=variant.split('_')[0]+'_Tpre',src=path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs');
async function mod(key){const source=fs.readFileSync(src,'utf8').replace("const row=j('art/units/E05.json').shots[sid],sc=","const base=j('art/catalog.json').shots[sid];const row={...base,...base.performances."+key+"},sc=");return import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));}
const {setup,world,round,j}=await mod(variant),old=await mod(previous),report={variant,poses:0,joinMax:0,propJoinMax:0,minOtherHead:9,visible:[],failed:[],freezeDrift:0};
let reference;
for(const [ch,holder] of [['M','timur'],['R','asya'],['K','denis'],['V','vera']]){
 const h=await setup('E08.T01.'+ch),p=await old.setup('E08.T01.'+ch);assert.deepEqual(h.raw.camera[0],p.raw.camera.at(-1));assert.equal(h.raw.camera.at(-1)[0],135);assert.equal(h.raw.duration,135);
 if(reference){assert.deepEqual(h.raw.actors,reference.actors);assert.deepEqual(h.raw.props,reference.props);}else reference=h.raw;
 p.present(90);h.present(90);
 for(const [role,a]of Object.entries(h.actors))for(const b of ['head','hand_l','hand_r','foot_l','foot_r']){const d=world(a.bones[b]).distanceTo(world(p.actors[role].bones[b]));report.joinMax=Math.max(report.joinMax,round(d));if(d>.008)report.failed.push([ch,90,role,b,round(d)]);}
 for(const key of Object.keys(p.raw.props)){const d=h.pt(key).distanceTo(p.pt(key));report.propJoinMax=Math.max(report.propJoinMax,round(d));if(d>.0008)report.failed.push([ch,90,'prop',key,round(d)]);}
 const anchor=world(h.actors.nina.bones.head);
 for(let i=0;i<=90;i++){
  const t=90+i*.50;h.present(t);report.poses++;
  const head=world(h.actors.nina.bones.head);
  if(variant.startsWith('Nloss_'))report.freezeDrift=Math.max(report.freezeDrift,round(head.distanceTo(anchor)));
  if(variant.startsWith('Nwound_')&&(head.y<.85||head.y>1.17))report.failed.push([ch,t,'east height',round(head.y)]);
  for(const [k,a] of Object.entries(h.actors))if(k!==holder)report.minOtherHead=Math.min(report.minOtherHead,round(world(a.bones.head).distanceTo(h.cam.position)));
  if(ch==='V'&&[94,98,105,109,114,119,124,128,134].includes(t)){
   const subject=variant.startsWith('Nloss')?'asya':variant.startsWith('Nwound')?(t<122?'nina':'adultb'):'nina',target=h.actors[subject],g=world(target.bones.head),point=g.clone().project(h.cam),hit=h.hit(g,target.group,true);
   report.visible.push([ch,t,subject,round(point.x),round(point.y),hit??'',!hit&&Math.abs(point.x)<.91&&Math.abs(point.y)<.96&&point.z>-1&&point.z<1]);
  }
 }
}
console.log(JSON.stringify(report));assert(!report.failed.length);assert(report.freezeDrift<.0004);assert(report.minOtherHead>.27);
assert(report.visible.filter(x=>x.at(-1)).length>=5);
