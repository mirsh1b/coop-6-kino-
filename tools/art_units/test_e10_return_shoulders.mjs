// Final post-IK posed geometry; focused, deterministic office performance test.
import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';import test from 'node:test';
const root=path.resolve(process.argv[2]||'.');
const s=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8')
 .replace("j('art/units/E05.json').shots[sid]","j('art/catalog.json').shots[sid]")
 .replace("?'everyday':'trainee'","?'everyday':'elite'").replace("t,t,'measured','base'","t,t,row.setup,'MB'")
 .replace('export {curve,footing,still,actorFrom,perform,dressVisible,B};','export {curve,footing,still,actorFrom,perform,dressVisible,B,refineReturnSheet,syncSubmittedPose};')
 .replace('B,attachDressing}','B,attachDressing,refineReturnSheet,syncSubmittedPose}')
 .replace('applyProps(ctx,c,t,T,B);frameCamera','applyProps(ctx,c,t,T,B);for(const g of c.props.get("sheet").edgePinch||[])refineReturnSheet(actors[g.actor],ctx.n.sheet.o,g.hand,g.x,t);for(const a of Object.values(actors))syncSubmittedPose(a);frameCamera');
const {T,setup,readClip,curve}=await import('data:text/javascript;base64,'+Buffer.from(s).toString('base64'));
const clips=path.join(root,'assets/visual/clips'),raw=JSON.parse(fs.readFileSync(path.join(clips,'e10_final_printer_ma.json')));
test('only the two-person office lift opts in; uncontrolled movements are refused',()=>{
 for(const id of fs.readdirSync(clips).filter(k=>k.endsWith('.json'))){const d=JSON.parse(fs.readFileSync(path.join(clips,id)));if(id!=='e10_final_printer_ma.json')assert(!Object.values(d.actors||{}).some(a=>a.shoulderLead),id);}
 for(const mutate of [a=>a.shoulderLead.focus='other',a=>a.shoulderLead.l[1][1]=250,a=>a.shoulderLead.r[0][0]=-1,a=>a.shoulderLead.l[0]=[0,'x',0]]){const c=structuredClone(raw);mutate(c.actors.denis);assert.throws(()=>readClip(c,curve));}
});
test('both working shoulders anticipate the grasp, counterbalance mildly, maintain bone lengths and return exactly on seek',async()=>{
 const h=await setup('E10.PR.MB');for(const [role,a]of Object.entries(h.actors)){
  const working=role==='denis'?'l':'r',counter=working==='l'?'r':'l',b=a.bones,chest=b.spine_03,cl=b['clavicle_'+working],ua=b['upperarm_'+working],opp=b['clavicle_'+counter];
  const pos=o=>o.getWorldPosition(new T.Vector3()),inChest=o=>chest.worldToLocal(pos(o)).multiplyScalar(a.scale);
  h.present(0);const home=inChest(ua),len=pos(cl).distanceTo(pos(ua));let excursion=0,opposing=0,during=0,largestStep=0,old=home;const poses=[];
  for(let i=0;i<=200;i++){const t=i/10;h.present(t);const v=inChest(ua),degrees=T.MathUtils.radToDeg(cl.quaternion.angleTo(a.rests[cl.name])),oppDeg=T.MathUtils.radToDeg(opp.quaternion.angleTo(a.rests[opp.name]));excursion=Math.max(excursion,degrees);opposing=Math.max(opposing,oppDeg);
   if(t>=7&&t<=8.4)during=Math.max(during,v.distanceTo(home));assert(Math.abs(pos(cl).distanceTo(pos(ua))-len)<1e-6);
   largestStep=Math.max(largestStep,v.distanceTo(old));old=v;poses.push(v);
   if(t<=5||t>=14)assert(v.distanceTo(home)<1e-6,'track leaks outside authored movement');
  }
  assert(excursion>6&&excursion<12.5);assert(opposing>1&&opposing<5);assert(during>=.015&&during<.035);assert(largestStep<.007);
  h.present(7.7);const afterRewind=inChest(ua);assert(afterRewind.distanceTo(poses[77])<1e-8);
  console.log(role,{excursionDegrees:+excursion.toFixed(2),counterDegrees:+opposing.toFixed(2),travelMm:+(during*1000).toFixed(2),largest100msStepMm:+(largestStep*1000).toFixed(2)});
 }
});
