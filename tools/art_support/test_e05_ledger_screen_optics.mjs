import assert from 'node:assert/strict';import {makeDesk} from './optics_desk.mjs';
const a=await makeDesk('e05_ledger_12'),times=[...new Set([...Array.from({length:93},(_,i)=>i/4),11.27,12.25,13.17,14.20,15.18,16.02,16.76,17.52,18.38,19.25,20.15,21.6,20.72,21.23,22.07,22.58])].sort((a,b)=>a-b);
for(const n of [3,4]){
 const c=a.clip('e05_ledger_p0'+n),m={},miss=[],hits=[];let seam=0;
 for(const t of times){a.pose(c,t);
  for(const [r,s,id,ofs,f,to,k] of [['archivist','l','screen_batten',[-.164,0,0],11.27,16.76,'give'],['denis','r','screen_batten',[.162,0,0],16.02,23,'receive'],['archivist','r','screen_fold_2',[.157,.041,.002],12.25,15.18,'guide']]){
   if(t<f||t>to)continue;const d=a.gap(r,s,id,ofs);if(!m[k]||d>m[k])m[k]=d;if(d>.012)miss.push([+t.toFixed(2),k,+d.toFixed(4)]);}
  for(let i=0;i<3;i++){for(const xx of [-.22,.22]){const head=a.point('screen_fold_'+i,[xx,.067,0]),next=a.point('screen_fold_'+(i+1),[xx,0,0]);seam=Math.max(seam,head.distanceTo(next));}}
  if(n===3&&t>=18.38&&t<=21.23)hits.push([t,...a.ray('screen_fold_0',[.106,.037,.001])]);
  // The front leaf genuinely covers its neighbour before the fold opens.
  if(n===4&&t>=13.17&&t<=15.18)hits.push([t,...a.ray(t<=13.5?'screen_fold_3':'screen_fold_2',[-.143,.039,.001])]);
 }
 console.log(n,times.length,JSON.stringify({m,seam,miss,hits}));
 assert(seam<.001,'hinge ripped');assert(Object.keys(m).length===3&&Object.values(m).every(x=>x<=.012),'anatomical screen contacts drifted');
 assert(hits.length>=7&&hits.every(([t,ok,x,y])=>ok&&Math.abs(x)<.81&&Math.abs(y)<.82),'screen action hidden in the staged lens');
}
