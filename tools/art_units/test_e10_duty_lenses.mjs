// Detect an eyelid crossing the shooting pupil or a completely hidden partner's receiver.
// Uses posed meshes and the physical lenses; authentic native screenshot checks remain separate.
import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';
const root=path.resolve(process.argv[2]||'.'),r=JSON.parse(fs.readFileSync(root+'/art/units/E10.json')).shots;
const src=fs.readFileSync(root+'/tools/art_units/e05_transfer_metric_helpers.mjs','utf8').replace("j('art/units/E05.json').shots[sid]","sid.row").replace("?'everyday':'trainee'","?'everyday':'elite'").replace("t,t,'measured','base'","t,t+sid.offset,'measured','base'");
const {T,setup,world}=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64')),ray=new T.Raycaster(),v=()=>new T.Vector3(),result={};
for(const [n,t] of [[1,9.9],[2,11.8],[6,6.27]]){
 const row=r['E10.S04.P0'+n].callTakes['room/field/denis/denis'],h=await setup({row,offset:n===6?30:0});h.present(t);
 for(const role of ['timur','asya','lida'])h.actors[role].group.visible=false;
 const cam=h.cam,caller=h.actors.denis,head=world(caller.bones.head),hand=world(caller.bones.hand_r),cup=h.pt('call_phone_receiver',-.104,.014,-.014);
 cam.updateMatrixWorld(true);const eye=caller.mesh.getObjectByName('actor01_eyes'),face=caller.mesh.getObjectByName('actor01_face');for(const m of [eye,face])m.computeBoundingSphere();
 let nearHead=0,nearEye=0;
 for(let y=-.9;y<=.91;y+=.1)for(let x=-.95;x<=.951;x+=.1){ray.setFromCamera({x,y},cam);ray.near=cam.near;ray.far=.34;const hits=ray.intersectObjects([eye,face],false);
  if(hits.length)nearHead++;if(hits.some(h=>h.object===eye))nearEye++;}
 const area=q=>{const p=q.clone().project(cam);return [p.x,p.y,p.z].map(x=>+x.toFixed(3));};
 result[n]={eyeSamples:nearEye,headSamples:nearHead,head:area(head),cup:area(cup),wrist:area(hand)};
}
console.log(JSON.stringify(result));
if(process.argv.includes('--check')){
 assert.equal(result[1].eyeSamples,0,'lens still cuts through the caller’s eye');
 for(const n of [2,6])for(const target of ['head','cup','wrist']){
  const [x,y,z]=result[n][target];assert.ok(Math.abs(x)<.95&&Math.abs(y)<.98&&z>0&&z<1,'caller and receiver fall outside the partner’s picture');}
}
