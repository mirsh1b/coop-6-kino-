/* Actual High meshes + the runtime kinematics, no competing browser render. */
import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
const root=path.resolve(process.argv[2]||'.');
const src=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8');
let results={};
for(const who of ['denis','vera']){
 const key='room/remote/'+who+'/'+who;
 const code=src.replace("j('art/units/E05.json').shots[sid]",`j('art/units/E10.json').shots[sid].callTakes[${JSON.stringify(key)}]`)
               .replace("?'everyday':'trainee'","?'everyday':(['denis','vera'].includes(person.role)?'elite':'trainee')");
 const {setup,palm,world}=await import('data:text/javascript;base64,'+Buffer.from(code).toString('base64'));
 for(const n of [1,2,5,6]){
  const h=await setup('E10.S04.P0'+n),own=(who==='denis')===(n===1||n===5),len=n<3?12:14.5;
  let max=0,contacts=0,propSight=0,faceSight=0;
  if(own)assert.deepEqual(Object.keys(h.actors),[who]);
  else {assert.ok(h.actors.major);assert.ok(h.row.dressing);assert.ok(!h.sc.getObjectByName('ward_outpost_table'));}
  const j=h.raw.props.call_phone_receiver.transform;
  if(!own)assert.deepEqual(j.map(row=>row.slice(1)),[j[0].slice(1),j[0].slice(1)]);
  for(let t=0;t<=len;t+=.25){
   h.present(t);
   if(own&&(n<3&&t>=9.5||n>4&&t<=13.00)){
    max=Math.max(max,palm(h.actors[who],who==='denis'?'r':'l').distanceTo(h.pt('call_phone_receiver',-.019,.025,-.004)));
    contacts++;
   }
   const q=h.read('call_phone_receiver',0,0,.020,false);
   if(Math.abs(q[0])<.97&&Math.abs(q[1])<.97&&!q[2])propSight++;
   if(own){
    const p=world(h.actors[who].bones.head);
    const v=p.clone().project(h.cam);
    if(Math.abs(v.x)<.95&&Math.abs(v.y)<.95&&!h.hit(p))faceSight++;
   }
  }
  results[who+n]={max,contacts,propSight,faceSight};
  if(own)assert.ok(contacts>10&&max<.040&&faceSight>12,JSON.stringify(results));
  assert.ok(propSight>=8,JSON.stringify(results));
 }
}
console.log(results);
