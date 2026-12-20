import assert from 'node:assert/strict';import {makeDesk} from './optics_desk.mjs';
const a=await makeDesk('e05_ledger_11'),times=[...new Set([...Array.from({length:47},(_,i)=>i/2),1.7,2.45,2.83,2.85,3.16,4.83,5.65,6.55,7.15,7.77,8.36,9.08,9.54,13.8,14.75,15.6,16.48,17.02,17.79,18.63,19.74])].sort((a,b)=>a-b);
for(const n of [1,2]){
 const c=a.clip('e05_ledger_p0'+n),m={},hits=[],miss=[];
 const contact=(t,start,end,key,r,s,id,ofs)=>{if(t<start||t>end)return;const d=a.gap(r,s,id,ofs);if(!m[key]||d>m[key])m[key]=d;if(d>.012)miss.push([+t.toFixed(2),key,+d.toFixed(4)]);};
 for(const t of times){a.pose(c,t);
  for(const [role,id,sg,width,height,to] of [['denis','intake_box_d',1,.148,.095,2.83],['vera','intake_box_v',1,.120,.080,3.16]]){
   for(const [s,j] of [['l',1],['r',-1]])contact(t,0,to,role+s,role,s,id,[j*width,role==='denis'?.008:.005,height]);}
  contact(t,4.83,7.15,'request','archivist','l','ledger_request',[-.023,-.026,.004]);
  contact(t,7.77,9.54,'inventory','archivist','r','ledger_inventory',[.040,-.024,.004]);
  contact(t,13.8,17.79,'give','archivist','l','ledger_basket',[-.045,-.081,.104]);
  contact(t,17.02,23,'receive','denis','r','ledger_basket',[.047,.081,.104]);
  if(n===1&&t>=15.6&&t<=19.74)hits.push([t,...a.ray('ledger_basket',[.123,0,.104])]);
  if(n===2&&t>=7.77&&t<=9.54)hits.push([t,...a.ray('ledger_inventory',[-.052,.036,.0024])]);
 }
 console.log(n,times.length,JSON.stringify({m,miss,hits}));
 assert(Object.keys(m).length===8&&Object.values(m).every(x=>x<=.012),'actual anatomical contact missed');
 assert(hits.length>=7&&hits.every(([t,ok,x,y])=>ok&&Math.abs(x)<.82&&Math.abs(y)<.80),'staged action blocked by nearer surface');
}
