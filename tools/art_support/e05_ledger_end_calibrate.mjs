// Production rig retargeting at a real, small power rocker. Run after generating
// the raw desk takes; regenerate the JSON takes again following calibration.
import {makeDesk} from './optics_desk.mjs';import {indexPad} from './e05_index_pad.mjs';import fs from 'node:fs';
const w=await makeDesk('e05_ledger_end_neutral'),pad=indexPad(w.cast.archivist),c=w.clip('e05_ledger_end_neutral_21'),marks=[9.28,9.42,9.56,9.72,9.88,10.03,10.18],out=[];
for(const t of marks){
 const row=c.actors.get('archivist').hands.r.keys.find(q=>q[0]===t);if(!row)throw Error('missing contact key');
 for(let i=0;i<18;i++){
  w.pose(c,t);const desired=w.point('end_power',[.001,0,.004]),actual=pad.surface(),d=desired.sub(actual);
  if(d.length()<.00015)break;row[1]+=.78*d.x;row[2]-=.78*d.z;row[3]+=.78*d.y;
 }
 w.pose(c,t);const gap=pad.surface().distanceTo(w.point('end_power',[.001,0,.004]));if(gap>.0015)throw Error('index calibration failed '+t+': '+gap);
 out.push(row.map(v=>+v.toFixed(7)));
}
fs.writeFileSync('art/support/e05_ledger_switch_index.json',JSON.stringify({surface:'three actual high-weight distal skin vertices, actor13 index_r',palmKeys:out})+'\n');console.log(pad.count,'weighted candidates; calibrated',marks.length,'keys');
