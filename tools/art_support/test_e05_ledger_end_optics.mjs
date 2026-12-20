import assert from 'node:assert/strict';import {makeDesk} from './optics_desk.mjs';import {indexPad} from './e05_index_pad.mjs';
const fs=await import('node:fs');const starts={clean:[3.18,6.02,[-.035,-.028,.006]],suspect:[3.56,6.63,[-.037,-.023,.004]],improv:[2.97,6.17,[-.036,-.039,.016]]};
const times=[...new Set([...Array.from({length:61},(_,i)=>i/4),2.97,3.18,3.56,4.92,5.60,6.02,6.08,6.17,6.63,9.28,9.42,9.56,9.72,9.88,10.03,10.18])].sort((a,b)=>a-b);
for(const tone of ['clean','improv','suspect','neutral']){
 const a=await makeDesk('e05_ledger_end_'+tone),finger=indexPad(a.cast.archivist);
 for(const n of [21,22]){
  const c=a.clip('e05_ledger_end_'+tone+'_'+n),hits=[],miss=[];let pad=0,item=0;
  for(const t of times){a.pose(c,t);
   if(t>=9.28&&t<=10.18){const error=finger.surface().distanceTo(a.point('end_power',[.001,0,.004]));pad=Math.max(pad,error);if(error>.002)miss.push([t,'switch',+error.toFixed(5)]);}
   const span=starts[tone];if(span&&t>=span[0]&&t<=span[1]){const g=a.gap('archivist','l','end_returned',span[2]);item=Math.max(item,g);if(g>.012)miss.push([t,'prop',+g.toFixed(5)]);}
   if(span&&t>=4.5&&t<=5.75){const z=tone==='improv'?.0165:tone==='clean'?.006:.005;hits.push([t,'item',...a.ray('end_returned',[n===21?.046:-.046,.029,z])]);}
   if(t>=9.42&&t<=10.03){hits.push([t,'machine',...a.ray('end_stamper',[n===21?.066:-.066,-.04,.154])]);}
   if((t===9.72||t===9.88)&&a.scenery.getObjectByName('end_lamp').visible!==(t===9.72))throw Error('real physical lamp did not go dark at contact');
  }
  console.log(tone,n,times.length,JSON.stringify({pad,item,miss,hits}));
  assert(pad<.002&&item<.012,'finger/prop contact');assert(hits.length>=7&&hits.every(([t,k,yes,x,y])=>yes&&Math.abs(x)<.85&&Math.abs(y)<.84),'closing action visually obstructed');
 }
}
