// Physical continuity of the reached alternate take: actual posed bones and simple props.
import assert from 'node:assert/strict';import fs from 'node:fs';import path from 'node:path';
const root=path.resolve(process.argv[2]||'.'),src=path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs');
const source=fs.readFileSync(src,'utf8').replace("const row=j('art/units/E05.json').shots[sid],sc=","const base=j('art/catalog.json').shots[sid];const row={...base,...base.performances.Nloss_Tpre},sc=");
const {setup,world,palm,round,j,bl}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
const ref=j('assets/visual/clips/e08_t01_m_2l.json'),report={poses:0,freezeDrift:0,restHeight:[],paperSeparation:0,clear:[],nearCamera:2,failed:[]};
for(const [ch,holder] of [['M','timur'],['R','asya'],['K','denis'],['V','vera']]){
 const h=await setup('E08.T01.'+ch),prev=j('assets/visual/clips/e08_t01_'+ch.toLowerCase()+'_1.json');assert.deepEqual(h.raw.camera[0],prev.camera.at(-1));assert.deepEqual(h.raw.actors,ref.actors);assert.deepEqual(h.raw.props,ref.props);
 const n=h.actors.nina,marks=['head','spine_03','upperarm_l','upperarm_r','hand_l','hand_r','thigh_l','calf_l','foot_l','foot_r'];let anchor;
 for(let i=0;i<=180;i++){
  const t=45+i*.25;h.present(t);report.poses++;
  const head=world(n.bones.head),pp=h.pt('night_nina_page'),pen=h.pt('take_graphite',.01,0,.007);
  if(t===55.25)anchor=marks.map(s=>world(n.bones[s]));
  if(t>=55.25){
   marks.forEach((s,i)=>{const a=world(n.bones[s]);report.freezeDrift=Math.max(report.freezeDrift,round(a.distanceTo(anchor[i])));});
   if(t===56&&ch==='V')report.restHeight=marks.map((k,i)=>[k,...bl(anchor[i])]);
   if(pp.y<-.001||pp.y>.016||pen.y<-.005||pen.y>.03)report.failed.push([ch,t,'float',round(pp.y),round(pen.y)]);
   report.paperSeparation=round(pp.distanceTo(pen));
  }
  for(const [role,a]of Object.entries(h.actors))if(role!==holder)report.nearCamera=Math.min(report.nearCamera,round(world(a.bones.head).distanceTo(h.cam.position)));
  if((ch==='R'||ch==='V')&&[50,52.5,53.75,55.25,56.5,58.5,61,65,68.5,72].includes(t)){
   const pan=(ch==='V'&&t===61),point=pan?h.pt('night_nina_page'):head,target=pan?h.obj('night_nina_page'):n.group;const v=point.clone().project(h.cam),hit=h.hit(point,target,true);
   report.clear.push([ch,t,round(v.x),round(v.y),hit??'',!hit&&Math.abs(v.x)<.90&&Math.abs(v.y)<.94&&v.z>-1&&v.z<1]);
  }
 }
}
console.log(JSON.stringify(report));assert(!report.failed.length);assert(report.freezeDrift<.0004);assert(report.paperSeparation>.14);assert(report.nearCamera>.32);
assert(report.restHeight.find(x=>x[0]==='head').at(-1)<.45);for(const q of report.restHeight)assert(q.at(-1)>.015,'penetrating '+q[0]);
for(const c of ['V','R'])assert(report.clear.filter(x=>x[0]===c&&x.at(-1)).length>=4,c+' cannot read the response');
