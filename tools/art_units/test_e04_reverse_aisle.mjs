import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';
// Shared GLB loader/real camera and IK fixture. Redirect only its unit manifest;
// the view under examination is the original approved reverse, not a new ticket.
const root=path.resolve(process.argv[2]||'.'),p=path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs');
const source=fs.readFileSync(p,'utf8'),key="j('art/units/E05.json').shots[sid]";
assert.ok(source.includes(key));const module=source.replace(key,"j('art/units/E04.json').shots[sid]");
const {T,setup,world}=await import('data:text/javascript;base64,'+Buffer.from(module).toString('base64'));
const h=await setup('E04.S03.P06'),ray=new T.Raycaster(),points=[...new Set([...Array.from({length:33},(_,i)=>i/2),2.48])].sort((a,b)=>a-b);
let samples=0,grid=0,headClear=0,caseClear=0,closest=Infinity;
for(const t of points){
 h.present(t);const meshes=[];h.scene.traverseVisible(o=>{if(o.isMesh){if(o.isSkinnedMesh){o.skeleton.update();o.computeBoundingSphere();}meshes.push(o);}});
 const first=()=>ray.intersectObjects(meshes,false).find(q=>{const m=Array.isArray(q.object.material)?q.object.material[q.face.materialIndex]:q.object.material;return !(m?.transparent&&m.opacity<.65);});
 for(const x of [-.78,0,.78])for(const y of [-.66,0,.66]){
   ray.setFromCamera(new T.Vector2(x,y),h.cam);ray.near=h.cam.near;ray.far=9;const q=first();grid++;
   if(q){closest=Math.min(closest,q.distance);assert.ok(q.distance>.88,`reverse blocked by ${q.object.name} at ${q.distance}m / ${t}s`);}
 }
 for(const [kind,v,pad] of [['face',world(h.actors.older.bones.head),.14],['case',h.pt('e04_case'),.14]]){
   const proj=v.clone().project(h.cam),dir=v.clone().sub(h.cam.position);assert.ok(Math.abs(proj.x)<.94&&Math.abs(proj.y)<.86,`${kind} cropped @${t}`);
   ray.set(h.cam.position,dir.clone().normalize());ray.near=h.cam.near;ray.far=dir.length()-pad;assert.ok(!first(),`${kind} hidden @${t}`);
   if(kind==='face')headClear++;else caseClear++;
 }samples++;
}
console.log(JSON.stringify({samples,grid,headClear,caseClear,closest:+closest.toFixed(5)}));
