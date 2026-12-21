import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';const root=path.resolve(process.argv[2]||'.');
const src=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8').replace("j('art/units/E05.json')","j('art/units/E10.json')").replace("?'everyday':'trainee'","?'everyday':(['denis','vera'].includes(person.role)?'elite':'trainee')");
const {setup,palm}=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'));let n=0,max={},clear={},over={};
for(const [i,s]of ['denis','vera'].entries()){const h=await setup('E10.S02.P0'+(i+1));for(let j=0;j<=112;j++){
 const t=j/8;h.present(t);
 for(const [r,side,on,off,id,x,y,z]of [['major','r',0,6.32,'civic_hall_key',.003,0,0],['reserve_lead','l',6.12,8.48,'civic_hall_key',.027,0,0],['reserve_lead','l',10.18,14,'contest_active_box',.207,.085,.15],['reserve_lead','r',10.18,14,'contest_active_box',-.207,.085,.15]]){
 if(t<on||t>off)continue;const goal=h.pt(id,x,y,z),d=palm(h.actors[r],side).distanceTo(goal);n++;const k=r+side+id;if(d>(max[k]||0)){max[k]=d;over[k]=t;}
 if(t>5.5&&t<7.7||t>10.9&&t<12.15){const q=goal.clone().project(h.cam),hit=h.hit(goal,h.obj(id),false);if(Math.abs(q.x)<.94&&Math.abs(q.y)<.94&&!hit)clear[s+id]=(clear[s+id]||0)+1;}
 }}}
console.log(JSON.stringify({n,max,at:over,clear}));assert(n===264);assert(Math.max(...Object.values(max))<.055,'recheck real reach');assert(Object.keys(clear).length===4,'both objects need a readable beat in each camera');
