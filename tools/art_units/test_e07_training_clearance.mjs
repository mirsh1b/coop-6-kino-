/** Separate from the prior face/beam regression. Check actions on both ordinary perspectives. */
import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';
const root=path.resolve(process.argv[2]||'.'),j=p=>JSON.parse(fs.readFileSync(path.join(root,p))),src=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8').replace("j('art/units/E05.json').shots[sid]",'sid'),H=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64')),T=H.T;
const shots=j('art/units/E07.json').shots,raw30=j(shots['E07.S01.P30'].clip),stats={},result={};
for(const id of ['E07.S01.P15','E07.S01.P16']){
 const s=shots[id],h=await H.setup({...s,cast:s.cast.filter(z=>['timur','gleb','vera'].includes(z.role))});result[id]={};
 for(const [role,side,start,end] of [['timur','r',3.3,7.23],['gleb','l',.48,7.37],['vera','r',4.35,7.15]]){
  const a=h.actors[role],tr=h.raw.actors[role].hands[side],oldExit=raw30.actors[role].hands[side].keys.at(-1),first=tr.keys[0];assert.deepEqual(first.slice(1),oldExit.slice(1),'do not replace the first pose at the scene cut');
  let sideMin=9,coreMin=9,probes=0,maxStep=0,maxWrist=0,prev;
  for(let f=0;f<=880;f++){const t=f/80;h.present(t);const p=H.palm(a,side),el=H.world(a.bones['lowerarm_'+side]),wr=H.world(a.bones['hand_'+side]),digit=H.world(a.bones['middle_01_'+side]);maxWrist=Math.max(maxWrist,180-T.MathUtils.radToDeg(el.sub(wr).angleTo(digit.sub(wr))));
   if(prev)maxStep=Math.max(maxStep,p.distanceTo(prev));prev=p.clone();if(t<start||t>end)continue;
   const body=a.group.worldToLocal(p.clone()),sg=side==='l'?1:-1;sideMin=Math.min(sideMin,sg*body.x);const mid=new T.Line3(H.world(a.bones.spine_03),H.world(a.bones.pelvis)).closestPointToPoint(p,true,new T.Vector3());coreMin=Math.min(coreMin,mid.distanceTo(p));probes++;
  }result[id][role]={probes,maxWristDeflectionDeg:+maxWrist.toFixed(3),minLateralM:+sideMin.toFixed(5),minPalmToTrunkAxisM:+coreMin.toFixed(5),maxTravelPer12_5msM:+maxStep.toFixed(5)};
  if(role==='vera')assert(maxWrist<55,'wrist inversion');assert(sideMin>.19&&coreMin>.25&&maxStep<.045,JSON.stringify(result[id][role]));
 }
}
console.log(JSON.stringify(result,null,1))
