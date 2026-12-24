import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';
const root=path.resolve(process.argv[2]||'.');
const code=fs.readFileSync(root+'/tools/art_units/e05_transfer_metric_helpers.mjs','utf8').replace("j('art/units/E05.json')","j('art/units/E08.json')").replace('j(row.clip)','j(row.clip||row.performances.R3.clip)').replace("'everyday':'trainee'","'everyday':(['denis','vera'].includes(person.role)?'elite':'trainee')");
const H=await import('data:text/javascript;base64,'+Buffer.from(code).toString('base64')),T=H.T;
for(const n of [5,6]){
 const h=await H.setup('E08.S06.P0'+n),r=new T.Raycaster(),stat={n,poses:0,near:0,head:Infinity,peak:0,visible:0,earlyOwn:0,anyPrincipal:0};let last;
 const start=JSON.parse(fs.readFileSync(root+'/assets/visual/clips/e08_canopy_s05p0'+n+'.json')).camera.at(-1),end=h.raw.camera[0];assert.deepEqual(start.slice(1),end.slice(1));
 for(let i=0;i<=Math.ceil((n===5?12.48:10.4)/.15);i++){
  const t=i*.15;h.present(t);h.cam.updateMatrixWorld(true);stat.poses++;
  if(last)stat.peak=Math.max(stat.peak,last.angleTo(h.cam.quaternion)*180/Math.PI/.15);last=h.cam.quaternion.clone();
  for(const a of Object.values(h.actors)){stat.head=Math.min(stat.head,H.world(a.bones.head).distanceTo(h.cam.position));a.mesh.traverse(o=>{if(o.isSkinnedMesh)o.skeleton.update();});}
  for(const x of [-.18,0,.18])for(const y of [-.18,0,.18]){r.setFromCamera(new T.Vector2(x,y),h.cam);r.near=.04;r.far=.3;const hit=r.intersectObjects(Object.values(h.actors).map(a=>a.mesh),true).find(k=>k.object.visible);if(hit)stat.near++;}
  const lead=n===5?'denis':'vera',a=h.actors[lead],p=H.world(a.bones.head);const uv=p.clone().project(h.cam);if(Math.abs(uv.x)<1&&Math.abs(uv.y)<1&&!h.hit(p,a.group,true)){stat.visible++;if(t<=2.75)stat.earlyOwn++;}const visiblePrincipal=['denis','vera'].some(key=>{const a=h.actors[key],p=H.world(a.bones.head),uv=p.clone().project(h.cam);return Math.abs(uv.x)<1&&Math.abs(uv.y)<1&&!h.hit(p,a.group,true)});stat.anyPrincipal+=Number(visiblePrincipal);
 }
 console.log(JSON.stringify(stat));assert.equal(stat.near,0,'camera inside near character');assert.ok(stat.head>.3);assert.ok(stat.peak<82,'abrupt camera spin');assert.ok(stat.earlyOwn>=16,'opening own reaction not visible');assert.ok(stat.anyPrincipal>stat.poses*.70,'both primary characters missing for excessive transition duration');
}
