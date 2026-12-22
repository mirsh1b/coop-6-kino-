// Real geometry, not an artistic review: the east camera follows the individual
// after the transfer. Four cut-specific data tickets must have one physical act.
import {opposingPadGap} from './e08_paper_pads.mjs';
import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';
const root=path.resolve(process.argv[2]||'.'),src=path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs');
const source=fs.readFileSync(src,'utf8').replace("const row=j('art/units/E05.json').shots[sid],sc=","const base=j('art/catalog.json').shots[sid];const row={...base,...base.performances.Nwound_Tpre},sc=");
const {setup,world,palm,round,j,T}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
const reference=j('assets/visual/clips/e08_t01_m_2w.json'),safe=j('assets/visual/clips/e08_t01_m_2.json');
const report={poses:0,checks:0,minOtherHeadM:Infinity,closestBodyM:Infinity,paperMaxM:0,visible:[],failed:[]};
const check=(v,why)=>{report.checks++;if(!v)report.failed.push(why);};
for(const [ch,wearer]of [['M','timur'],['R','asya'],['K','denis'],['V','vera']]){
 const h=await setup('E08.T01.'+ch),before=j('assets/visual/clips/e08_t01_'+ch.toLowerCase()+'_1.json');
 assert.deepEqual(h.raw.props,safe.props);assert.deepEqual(h.raw.actors,reference.actors);assert.deepEqual(h.raw.camera[0],before.camera.at(-1));
 assert.equal(h.raw.duration,135);assert.equal(h.raw.clock,'take');assert.equal(h.raw.camera.at(-1)[0],90);
 const n=h.actors.nina;let standing,tailHead;for(let i=0;i<=90;i++){
  const t=45+i*.5;h.present(t);report.poses++;
  const head=world(n.bones.head),nr=world(n.group),people=Object.entries(h.actors);
  if(t===45)standing=head.y;
  if(t>=64)check(head.y<standing-.44&&head.y>standing-.9,[ch,t,'not lowered',round(head.y)]);
  if(t===90)tailHead=head.y;
  for(let ix=0;ix<people.length;ix++){
   const [key,q]=people[ix],g=world(q.group);
   if(key!==wearer){const dist=world(q.bones.head).distanceTo(h.cam.position);report.minOtherHeadM=Math.min(report.minOtherHeadM,round(dist));check(dist>.32,[ch,t,'head',key,round(dist)]);}
   for(const [key2,other] of people.slice(ix+1)){const p=world(other.group),dist=Math.hypot(p.x-g.x,p.z-g.z);report.closestBodyM=Math.min(report.closestBodyM,round(dist));check(dist>.32,[ch,t,'body',key,key2,round(dist)]);}
  }
  if(t>=58.5){const p=h.pt('night_nina_page',.061,-.028,-.004);const dist=h.c.props.get('night_nina_page')?.courtEdge?opposingPadGap(h,'adultb',{T}):palm(h.actors.adultb,'r').distanceTo(p);report.paperMaxM=Math.max(report.paperMaxM,round(dist));check(dist<.055,[ch,t,'recipient grip',round(dist)]);}
  if((ch==='R'||ch==='V')&&[59,62,69,77,85,89].includes(t)){
   const v=head.clone().project(h.cam),hit=h.hit(head,n.group,true);report.visible.push([ch,t,round(v.x),round(v.y),hit??'',!hit&&Math.abs(v.x)<.83&&Math.abs(v.y)<.94&&v.z>-1&&v.z<1]);
  }
 }
}
console.log(JSON.stringify(report));assert.equal(report.failed.length,0);
for(const c of ['R','V'])assert(report.visible.filter(x=>x[0]===c&&x.at(-1)).length>=3,c+' cannot read the response');
