// World-space proof on shipped actor rigs. Protect the transfer, independently of
// whether a software renderer reports a submitted nonempty frame. Not an AV pass.
import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';
const root=path.resolve(process.argv[2]||'.');
const src=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8').replace("j('art/units/E05.json')","j('art/units/E10.json')").replace("?'everyday':'trainee'","?'everyday':(['denis','vera'].includes(person.role)?'elite':'trainee')");
const {setup,T}=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64')); const files=n=>JSON.parse(fs.readFileSync(path.join(root,'assets/visual/clips/'+n+'.json')));
const ray=new T.Raycaster(),ndc=new T.Vector2();let rays=0,poses=0;
async function probe(id,times){
 const h=await setup(id);const actors=Object.values(h.actors).map(a=>a.mesh);for(const t of times){h.present(t);h.cam.updateMatrixWorld(true);
 for(const a of actors)a.traverse(o=>{if(o.isSkinnedMesh){o.skeleton.update();o.computeBoundingSphere();if(o.boundingBox)o.computeBoundingBox();}});
 for(const x of [-.32,0,.32])for(const y of [-.25,0,.25]){ray.setFromCamera(ndc.set(x,y),h.cam);ray.near=.04;ray.far=.19;
 const hit=ray.intersectObjects(actors,true).find(q=>{for(let o=q.object;o;o=o.parent)if(!o.visible)return false;return true;});assert(!hit,id+' @'+t+' near lens intersects '+hit?.object?.name);rays++;}poses++;
 if(id.endsWith('P01')||id.endsWith('P02')){if(!id.startsWith('E10.S02')||t<6||t>7)continue;const key=h.pt('civic_hall_key',0,0,0),uv=key.clone().project(h.cam);assert(Math.abs(uv.x)<.85&&Math.abs(uv.y)<.85,'key outside central field');
 // The pinching fingers may cover part of the small key; a torso 0.5 m nearer must not.
 const before=key.clone().lerp(h.cam.position,.16/key.distanceTo(h.cam.position));assert(!h.hit(before,h.obj('civic_hall_key'),true),id+' @'+t+' transfer blocked before hands');}
 }}
await probe('E10.S02.P01',[.5,2.4,3.3,4,4.5,6.15,6.7,7,9,13.2]);
await probe('E10.S02.P02',[.5,2.4,6.15,6.7,7,9.5,10,12.5,13,13.9]);
await probe('E10.S02.P13',[16.7,17,17.7,18]);
for(const [n,side] of [['13','d'],['14','v']]){assert.deepEqual(files('e10_s02_cell_'+side).camera.at(-1).slice(1),files('ce10s02p'+n).camera[0].slice(1),'screen-to-desk seam drift');await probe('E10.S02.P'+n,[0,.15,.4,.7,1.1,1.6]);}
for(const n of ['01','03']){const incoming=files('ce10s03p'+n);assert.deepEqual(files('ce10s02p13').camera.at(-1).slice(1),incoming.camera[0].slice(1),'joined view changes at cut');await probe('E10.S03.P'+n,[0,.1,1.8,2.6]);}
await probe('E10.S03.P05',[2.4,3.3,3.75,4,4.15,4.28,4.4,4.65,4.9,5.25,5.6,6,6.65]);
await probe('E10.S03.P06',[7.20,7.63,8.5,9.3,10.2,10.49,10.8,11.22,11.5,12,12.5,13,13.8,14]);
console.log(`E10 exchange: ${poses} poses; ${rays} central rays; both role transfers and both joined incoming views clear.`);
