// Regression for the receiver's elbow snapping across its pole while approaching,
// before either fingertip grips the paper. Use the actual posed GLB in both takes.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';

const root=path.resolve(process.argv[2]||'.');
const helper=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8');
for(const branch of ['Nsafe_Tpre','Nwound_Tpre']){
 const source=helper.replace("const row=j('art/units/E05.json').shots[sid],sc=",
  `const base=j('art/catalog.json').shots[sid],row={...base,...base.performances[${JSON.stringify(branch)}]},sc=`);
 const {setup,world}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
 const h=await setup('E08.T01.V'),bones=h.actors.adultb.bones;
 let last=null,elbow=0,wrist=0,clear=Infinity,samples=0;
 for(let i=0;i<=194;i++){
  const t=52.75+i*.01;
  h.present(t);
  const shoulder=world(bones.upperarm_r);
  // Remove world movement so travelling through the set cannot hide a local flip.
  const e=world(bones.lowerarm_r).sub(shoulder),w=world(bones.hand_r).sub(shoulder);
  if(t>=53.4 && t<=53.8)clear=Math.min(clear,world(bones.head).y-world(bones.hand_r).y);
  if(last){elbow=Math.max(elbow,e.distanceTo(last.e));wrist=Math.max(wrist,w.distanceTo(last.w));}
  last={e,w};samples++;
 }
 assert(elbow<.012,'elbow discontinuity during approach: '+elbow);
 assert(wrist<.012,'wrist discontinuity during approach: '+wrist);
 assert(clear>.12,'receiving hand rose to the forehead before reaching the page');
 console.log(JSON.stringify({branch,minMidHeadClearanceMm:+(1000*clear).toFixed(2),samples,stepMs:10,maxElbowMm:+(1000*elbow).toFixed(2),maxWristMm:+(1000*wrist).toFixed(2)}));
}
