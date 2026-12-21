// Real actors, articulated palms, dressing meshes and production camera curves;
// no browser, framebuffer, sound or artistic sign-off is claimed by this check.
import assert from 'node:assert/strict';import {makeDesk} from './optics_desk.mjs';
const opening=await makeDesk('e05_r2_outro_opening'), exitD=await makeDesk('e05_r2_outro_exit_d'),exitV=await makeDesk('e05_r2_outro_exit_v');
for(const n of [1,2,5,6]){
 const s=n<=2?opening:n===5?exitD:exitV,c=s.clip('e05_r2_outro_p'+String(n).padStart(2,'0')),tEnd=c.duration,miss={},rays=[];let poses=0;
 function gap(t,r,h,node,p){const k=node+'/'+r+h,g=s.gap(r,h,node,p);if(!miss[k]||g>miss[k][0])miss[k]=[g,t];}
 const events=n===1?[[4.8,'out_lid',[.056,.025,.004]],[5.7,'out_lid',[.056,.025,.004]],[9.2,'out_paper_seal',[.006,.032,.002]]]:n===2?[[9.33,'out_excerpt',[.032,0,.017]],[11.3,'out_extract_tray',[.096,.082,.022]],[13.2,'out_excerpt',[.034,0,.017]],[15.48,'out_extract_tray',[.045,-.084,.028]]]:n===5?[[5.6,'out_stamp1',[.013,0,.079]],[8.65,'out_stamp2',[.011,0,.080]],[10.45,'out_manifest_d',[-.032,-.077,.018]],[11.0,'out_manifest_d',[.044,.041,.018]]]:[[5.6,'out_stamp1',[-.010,.007,.084]],[7.8,'out_stamp2',[-.012,.003,.084]],[10.25,'out_manifest_v',[.029,.025,.018]],[11.40,'out_manifest_v',[.031,.02,.018]]];
 const times=[...new Set([...Array.from({length:Math.round(tEnd*5)+1},(_,i)=>i/5),...events.map(e=>e[0])])].sort((a,b)=>a-b);
 for(const t of times){s.pose(c,t);poses++;
  if(n<=2&&3.66<=t&&t<=5.64)gap(t,'archivist','r','out_lid',[-.067,-.033,.013]);
  if(n<=2&&7.16<=t&&t<=9.10)gap(t,'archivist','r','out_paper_seal',[-.003,-.019,.011]);
  if(n<=2&&9.56<=t&&t<=15.22)for(const [h,dy] of [['l',.085],['r',-.085]])gap(t,'vera',h,'out_extract_tray',[-.057,dy,.026]);
  if(n>2&&11.40<=t&&t<=13.54)gap(t,'denis','r','hall_door',[-1.108,-.172,1.142]);
  if(n>2)for(const [i,st,h] of [[1,4.8,'r'],[2,6.7,'l'],[3,8.7,'r']])if(st<=t&&t<=st+1.12)gap(t,'archivist',h,'out_stamp'+i,[-.015,h==='r'?-.001:.001,.066]);
  for(const [et,id,v] of events)if(et===t)rays.push([et,id,...s.ray(id,v)]);
 }
 console.log(JSON.stringify({n,poses,gaps:Object.fromEntries(Object.entries(miss).map(([k,[m,t]])=>[k,[Math.round(m*1000),t]])),rays}));
 if(!process.argv.includes('--measure')){for(const [k,[m,t]] of Object.entries(miss))assert(m<.044,`P${n} ${k} reachable at ${t}: ${m}`);assert(rays.every(e=>e[2]&&Math.abs(e[3])<.87&&Math.abs(e[4])<.86),'a key physical beat is obstructed or offscreen');}
}
