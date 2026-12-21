import assert from 'node:assert/strict';import fs from 'node:fs';import path from 'node:path';import {pathToFileURL} from 'node:url';
const root=path.resolve(process.argv[2]||'.'),src=path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs');
const source=fs.readFileSync(src,'utf8').replace("j('art/units/E05.json')","j('art/units/E10.json')").replace("raw.actors[person.role]?.costume==='everyday'?'everyday':'trainee'","raw.actors[person.role]?.costume==='everyday'?'everyday':(['denis','vera'].includes(person.role)?'elite':'trainee')");
const {setup,palm,round,world}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
let poses=0,maxBox=0,maxHand=0,boxSamples=0,paperSamples=0;const marks={5:0,6:0,9:0,10:0};const paper={9:[],10:[]};
for(const n of [5,6,9,10]){
 const h=await setup('E10.S01.P'+String(n).padStart(2,'0')),lo=n<9?10:26,hi=n<9?26:38;
 if(n<9){assert(!h.actors.reserve_lead);assert(!h.sc.getObjectByName('contest_receipt_d'));}
 for(let f=0;f<=Math.round(4*(hi-lo));f++){
  const t=lo+f/4;h.present(t);poses++;
  if(n<9&&t>=10.57&&t<=15.92)for(const [side,k]of [['l',1],['r',-1]]){
   const d=palm(h.actors.denis,side).distanceTo(h.pt('contest_active_box',k*.208,.098,.157));maxBox=Math.max(d,maxBox);boxSamples++;assert(d<.042);
  }
  if(n>=9&&t>=28.3&&t<=32.22){const d=palm(h.actors.major,'l').distanceTo(h.pt('contest_public_leaf',-.057,-.060,.007));maxHand=Math.max(d,maxHand);paperSamples++;
   const r=h.read('contest_public_leaf',-.016,-.048,.0021,true);if(!r[2]&&Math.abs(r[0])<.88&&Math.abs(r[1])<.88)marks[n]++;paper[n].push([t,round(d),r]);}
  if(n<9&&t>=13&&t<=22){const r=n===5?h.read('contest_active_box',.01,-.062,.25,true):h.read('contest_register_v',.022,0,.0013,true);if(!r[2]&&Math.abs(r[0])<.9&&Math.abs(r[1])<.9)marks[n]++;}
 }
}
console.log(JSON.stringify({poses,boxSamples,paperSamples,maxBox, maxHand,marks, detail:process.env.WAITING_DEBUG?paper:undefined}));
assert(maxHand<.048);assert(Object.values(marks).every(x=>x>=2));
