/** Sample actual geometry/hand rigs without browser render or artistic acceptance. */
import assert from 'node:assert/strict';import fs from 'node:fs';import {makeDesk} from './optics_desk.mjs';
const catalog=JSON.parse(fs.readFileSync('art/units/E05.json')).shots;
const only=process.argv[2];const out={};
for(const [n,dressing,seat] of [[3,'loan','d'],[4,'loan','v'],[7,'counter_d','d'],[8,'counter_v','v']]){
 if(only&&only!=='--measure'&&Number(only)!==n)continue;
 const s=await makeDesk('e05_outro_'+dressing),id='e05_r2_outro_p0'+n,c=s.clip(id);
 const c1=JSON.parse(fs.readFileSync('assets/visual/clips/'+id+'.json'));
 const match=JSON.parse(fs.readFileSync(catalog['E05.S05.P0'+(n%2?1:2)].clip));
 const out2=JSON.parse(fs.readFileSync(catalog['E05.S05.P0'+(n%2?5:6)].clip));
 for(const role of Object.keys(match.actors)){
  const [a,b]=[c1.actors[role],out2.actors[role]];
  for(const k of ['root','neck','spine'])assert.deepEqual(a[k].at(-1).slice(1),b[k][0].slice(1),role+' '+k);
  for(const side of ['r','l'])assert.deepEqual(a.feet[side].at(-1).slice(1),b.feet[side][0].slice(1),role+side+' foot');
  for(const side of Object.keys(a.hands))assert.deepEqual(a.hands[side].keys.at(-1).slice(1),b.hands[side].keys[0].slice(1),role+side+' hand');
 }
 for(const i of [0,-1])assert.deepEqual(c1.camera.at(i),match.camera.at(i));
 const rules=n<5?[
 ['archivist','r','s05_return_wallet',[-.064,-.070,.038],3.95,19.5],['archivist','l','s05_return_wallet',[-.060,.073,.040],3.95,19.5],['vera','r','s05_short_tray',[-.057,-.085,.026],9.56,15.22],['vera','l','s05_short_tray',[-.057,.085,.026],9.56,15.22]
 ]:[
 ['archivist','r','s05_dry_stamp',[-.012,-.005,.074],3.95,12.4],['vera','r','s05_common_copy_tray',[-.079,-.079,.024],9.3,10.05],['vera','l','s05_common_copy_tray',[-.069,.082,.026],9.3,10.05],
 ...(n===7?[['denis','r','s05_empty_promise',[.053,-.022,.013],15.2,17.1]]:[])
 ];
 const markers=n===3?[[4.6,'s05_return_wallet',[0,0,.057]],[6.1,'s05_return_wallet',[0,0,.057]],[8.8,'s05_empty_rail',[.146,0,.023]],[11.3,'s05_empty_rail',[.146,0,.023]]]:n===4?[[9.8,'s05_short_excerpt',[.041,.001,.017]],[10.8,'s05_short_excerpt',[.040,.001,.017]],[11.3,'s05_short_tray',[.106,.084,.013]],[12.4,'s05_short_tray',[.106,.084,.013]],[15.2,'s05_short_tray',[.106,.084,.013]]]:n===7?[[4.6,'s05_dry_stamp',[0,0,.101]],[5.7,'s05_dry_stamp',[0,0,.102]],[15.2,'s05_empty_promise',[0,0,.002]],[16.3,'s05_empty_promise',[0,0,.002]],[17.1,'s05_empty_promise',[0,0,.002]]]:[[7.8,'s05_common_copy',[.045,0,.0165]],[10.45,'s05_dry_stamp',[0,0,.102]],[11.3,'s05_dry_index_b',[.011,0,.003]],[11.8,'s05_dry_index_b',[.011,0,.003]],[13.3,'s05_common_original',[.063,.008,.0165]],[15.2,'s05_common_copy',[.045,0,.0165]]];
 const times=[...new Set([...Array.from({length:111},(_,i)=>i/5),...rules.flatMap(x=>x.slice(4)),...markers.map(x=>x[0])])].sort((a,b)=>a-b);
 const gap={},rays=[];
 if(n!==7)assert.ok(!s.scenery.getObjectByName('s05_empty_promise'));
 if(n<5){assert.ok(!s.scenery.getObjectByName('s05_common_original'));assert.ok(!s.scenery.getObjectByName('s05_dry_index_a'));}
 for(const t of times){s.pose(c,t);for(const [r,h,k,ofs,a,b] of rules)if(t>=a&&t<=b){
  const key=k+'/'+r+h,g=s.gap(r,h,k,ofs);if(!gap[key]||g>gap[key][0])gap[key]=[g,t];}
  for(const [a,id,loc] of markers)if(a===t)rays.push([a,id,...s.ray(id,loc)]);
 }
 const pass={};for(const [,id,ok,px,py] of rays)if(ok&&Math.max(Math.abs(px),Math.abs(py))<.96)pass[id]=(pass[id]??0)+1;
 out[n]={poses:times.length,gap:Object.fromEntries(Object.entries(gap).map(([k,[v,t]])=>[k,[Math.round(v*1000),t]])),rays,pass};
}
console.log(JSON.stringify(out,null,1));
if(only!=='--measure')for(const [n,a] of Object.entries(out)){assert.ok(Object.values(a.gap).every(v=>v[0]<=95),'pose gap '+n);const expected={3:['s05_return_wallet','s05_empty_rail'],4:['s05_short_tray','s05_short_excerpt'],7:['s05_dry_stamp','s05_empty_promise'],8:['s05_common_copy','s05_dry_stamp','s05_common_original','s05_dry_index_b']}[n];assert.ok(expected.every(k=>a.pass[k]),'missing timed view '+n);}
