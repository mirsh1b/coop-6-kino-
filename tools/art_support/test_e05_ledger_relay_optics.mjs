import assert from 'node:assert/strict';import {makeDesk} from './optics_desk.mjs';
const beats=[[1.04,2.98,3.54,5.75],[6.13,8.07,8.63,10.84],[11.79,13.73,14.29,16.5]],times=[...new Set([...Array.from({length:73},(_,i)=>i/4),...beats.flat(),...beats.flatMap(([p,g,r,e])=>[+(p+.47).toFixed(2),+(p+1.12).toFixed(2),+(r+.58).toFixed(2),+(r+1.23).toFixed(2),+(e-.5).toFixed(2)])])].sort((a,b)=>a-b);
for(const n of [19,20]){
 const a=await makeDesk('e05_ledger_rack_'+(n===19?'d':'v'));const c=a.clip('e05_ledger_p'+n),m={},miss=[],hits=[];
 for(const t of times){a.pose(c,t);for(const [i,[p,g,r,e]] of beats.entries()){
  const id='ledger_folio_'+(i+1),rec=i===1?'vera':'denis',s=i===1?'l':'r';
  for(const [role,side,ofs,f,to,k] of [['archivist','l',[-.036,-.095,.096],p,r,'give'],[rec,s,[.036,.095,.096],g,e,'take']]){
   if(t<f||t>to)continue;const d=a.gap(role,side,id,ofs);if(!m[k+i]||d>m[k+i])m[k+i]=d;if(d>.012)miss.push([+t.toFixed(2),k+i,+d.toFixed(4)]);}
  if(n===19&&i===0&&t>=2.75&&t<=3.75){const ray=a.ray(id,[.129,-.032,.046]);assert(/^ledger_(dust|charcoal)/.test(ray[4]),'the actual mounted photo is not first: '+JSON.stringify([t,ray]));hits.push([i,t,...ray]);}
  if(t>=g-.46&&t<=r+.23)hits.push([i,t,...a.ray(id,[n===19?.122:-.122,-.031,.118])]);
 }}
 console.log(n,times.length,JSON.stringify({m,miss,hits}));
 assert(Object.keys(m).length===6&&Object.values(m).every(x=>x<=.012),'anatomical carrier contact drift');
 assert(hits.length>=15&&hits.every(([i,t,ok,x,y])=>ok&&Math.abs(x)<.83&&Math.abs(y)<.82),'physical handoff cannot be read from this seat');
}
