import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import {armPair,foot} from './rig_pose_metrics.mjs';
// Actual authored/dressed models, exact stage solver, no browser/acceptance.
const root=path.resolve(process.argv[2]||'.'),baseline=process.argv[3]||null;
const code=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8').replace("j('art/units/E05.json').shots[sid]",'sid');
const H=await import('data:text/javascript;base64,'+Buffer.from(code).toString('base64'));
const units=JSON.parse(fs.readFileSync(path.join(root,'art/units/E02.json'))).shots;
const limits={denis:[.72,14.4],asya:[10.03,18.86],timur:[11.04,18.90]};
const marks={denis:[2.4,4.4,5.6,7.1,10.6,12.4],asya:[13.4,15.95],timur:[14.4,17]};
const report=[];
for(const i of [3,4]){
 const id='E02.S02.P0'+i,cfg=units[id],h=await H.setup(cfg);
 const old=baseline?await H.setup({...cfg,clip:path.relative(root,path.join(baseline,path.basename(cfg.clip)))}):null;
 if(old){
  const n=structuredClone(h.raw);
  for(const [role,o] of Object.entries(old.raw.actors))if(limits[role]){
   n.actors[role].feet=o.feet;
   n.actors[role].hands=o.hands;
   if(!o.hands)delete n.actors[role].hands;
   const blank=old.raw.actors[role].hands||{};
   for(const [k,q] of Object.entries(blank)){
    if(q.keys.some(a=>a.at(-1)>0))assert.deepEqual(h.raw.actors[role].hands[k],q);
    else assert.deepEqual(h.raw.actors[role].hands[k].grip,q.grip);
   }
  }
  assert.deepEqual(n,old.raw,'only the three measured foot tracks and their free hands may change');
 }
 for(const [role,[first,last]] of Object.entries(limits)){
  const a=h.actors[role],free=role==='denis'?['right']:['left','right'];
  const s0={foot:0,slip:0,wrist:0,wristSharp:0,frames:0,steps:0,swings:[],active:{}};
  const s1={...s0,swings:[],active:{}};let lastV=null,lastB=null,finishContact=0,pivotMax=0,gaitChange=0;
  function one(ctx,t,s){
   const b=ctx.actors[role],m=H.block(ctx.c,role,t,H.footing,H.still);
   H.perform(b,m,{speaker:null,mouth:0},t,t,'measured','base');
   const f={l:foot(b,'l',m.feet.l),r:foot(b,'r',m.feet.r)},w=armPair(b);
   if(t>=first&&t<=last){
     s.foot=Math.max(s.foot,f.l.contactError,f.r.contactError);s.frames++;
   }
   return {b,m,f,w};
  }
  function delta(prior,v,s,t){
    if(t<first||t>last)return;
    for(const k of ['l','r']){
      const blocked=prior.m.feet[k].y<.080&&v.m.feet[k].y<.080&&prior.m.feet[k].distanceTo(v.m.feet[k])<1e-8;
      if(blocked)s.slip=Math.max(s.slip,prior.f[k].anchor.distanceTo(v.f[k].anchor));
      if(prior.m.feet[k].y<=.095&&v.m.feet[k].y>.095){s.steps++;s.active[k]=t;}
      if(prior.m.feet[k].y>.095&&v.m.feet[k].y<=.095&&s.active[k]!=null){s.swings.push(t-s.active[k]);delete s.active[k];}
    }
    assert.ok(v.m.feet.l.y<.09||v.m.feet.r.y<.09,'at least one leg remains planted');
    for(const k of free){
     const n=prior.w[k].wrist.distanceTo(v.w[k].wrist);s.wrist=Math.max(s.wrist,n);
     if(marks[role].some(x=>Math.abs(x-t)<.017))s.wristSharp=Math.max(s.wristSharp,n);
    }
  }
  for(let n=0;n<=1140;n++){
   const t=n/60,v=one(h,t,s1),b=old?one(old,t,s0):null;
   if(lastV)delta(lastV,v,s1,t);if(lastB&&b)delta(lastB,b,s0,t);
   if(old&&role==='denis')finishContact=Math.max(finishContact,v.w.left.palm.distanceTo(b.w.left.palm));
   if(old){
    if(t<first||t>last)for(const k of ['l','r'])pivotMax=Math.max(pivotMax,v.f[k].anchor.distanceTo(b.f[k].anchor));
    for(const k of ['l','r'])gaitChange=Math.max(gaitChange,Math.abs(v.m.feet[k].y-b.m.feet[k].y));
   }
   lastV=v;lastB=b;
  }
  assert.ok(pivotMax<1e-6&&finishContact<1e-10,JSON.stringify({id,role,pivotMax,finishContact}));
  assert.ok(s1.steps>=2&&s1.frames>300);
  if(old)assert.ok(gaitChange>(role==='denis'?.006:.011)&&s1.wristSharp<s0.wristSharp*.75&&s1.foot<=s0.foot+.002&&s1.slip<=s0.slip+.001,JSON.stringify({id,role,gaitChange,s0,s1}));
  report.push({id,role,before:s0,after:s1,pivotMax,finishContact,gaitChange});
 }
}
console.log(JSON.stringify(report));
