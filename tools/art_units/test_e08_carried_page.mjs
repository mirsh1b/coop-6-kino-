// The visible V presentation of the existing lawful take. The K lens remains separate.
// Companion to test_e08_court_edge.mjs: read the actual posed recipient arm, not an IK target.
import assert from 'node:assert/strict';import fs from 'node:fs';import path from 'node:path';
const root=path.resolve(process.argv[2]||'.');
for(const branch of ['Nsafe_Tpre','Nwound_Tpre']){
 const src=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8').replace("const row=j('art/units/E05.json').shots[sid],sc=","const base=j('art/catalog.json').shots[sid],row={...base,...base.performances."+branch+"},sc=");
 const H=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64')),h=await H.setup('E08.T01.V'),A=h.actors.adultb;
 const px=p=>{const q=p.clone().project(h.cam);return [(1+q.x)*480,(1-q.y)*270];},po=n=>H.world(A.bones[n]);
 let highest=-Infinity,leastClear=Infinity,samples=0;
 for(let i=0;i<=100;i++){const t=60+i*.05;h.present(t);
  const el=po('lowerarm_r'),s=po('upperarm_r'),[x,y]=px(el),[gx,gy]=px(po('hand_r')),[hx,hy]=px(po('head')),dx=gx-x,dy=gy-y;
  const u=Math.min(1,Math.max(0,((hx-x)*dx+(hy-y)*dy)/(dx*dx+dy*dy)));
  highest=Math.max(highest,el.y-s.y);leastClear=Math.min(leastClear,Math.hypot(hx-x-u*dx,hy-y-u*dy));samples++;
 }
 assert(highest<.010,'receiving elbow at or above the face');assert(leastClear>76,'forearm crossing the face projection');
 console.log(JSON.stringify({branch,samples,highestElbowRatioMm:+(highest*1000).toFixed(2),leastHeadToForearmPxAt960:+leastClear.toFixed(2)}));
}
