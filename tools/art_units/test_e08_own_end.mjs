// Physical own-mount continuity and observed subjects, not an A/V acceptance.
import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';
const root=path.resolve(process.argv[2]||'.'),src=path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs');
const source=fs.readFileSync(src,'utf8').replace("const row=j('art/units/E05.json').shots[sid],sc=","const base=j('art/catalog.json').shots[sid];const row={...base,...base.performances.Nsafe_Tsafe},sc=");
const {setup,world,round,j}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
const report={poses:0,minHead:Infinity,mountError:0,visible:[],failed:[]},ref=j('assets/visual/clips/e08_t01_m_3.json');
for(const [ch,holder] of [['K','denis'],['V','vera']]){
 const h=await setup('E08.T01.'+ch),prev=j('assets/visual/clips/e08_t01_'+ch.toLowerCase()+'_2.json');
 assert.deepEqual(h.raw.actors,ref.actors);assert.deepEqual(h.raw.props,ref.props);assert.deepEqual(h.raw.camera[0],prev.camera.at(-1));assert.equal(h.raw.camera.at(-1)[0],135);
 for(let i=0;i<=180;i++){
  const t=90+i*.25;h.present(t);report.poses++;
  const pos=h.cam.position,base=world(h.actors[holder].group),dist=Math.hypot(pos.x-base.x,pos.z-base.z),err=Math.abs(dist-.252);report.mountError=Math.max(report.mountError,round(err));
  for (const [id,a]of Object.entries(h.actors))if(id!==holder){const d=world(a.bones.head).distanceTo(pos);report.minHead=Math.min(report.minHead,round(d));if(d<.32)report.failed.push([ch,t,'near head',id,round(d)]);}
  const subject=ch==='K'?(t>=105?'adulta':'timur'):'nina';
  if(![94,98,106,109,114,119,124,127,131,134].includes(t))continue;
  const target=h.actors[subject],head=world(target.bones.head),point=head.clone().project(h.cam),hit=h.hit(head,target.group,true);
  report.visible.push([ch,t,subject,round(point.x),round(point.y),hit??'',!hit&&Math.abs(point.x)<.90&&Math.abs(point.y)<.94&&point.z>-1&&point.z<1]);
 }
}
console.log(JSON.stringify(report));assert(report.mountError<.007);assert.equal(report.failed.length,0);
for(const c of ['K','V'])assert(report.visible.filter(x=>x[0]===c&&x.at(-1)).length>=6);
