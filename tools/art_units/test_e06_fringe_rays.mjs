/** Exact deformed eye/fringe rays at the recorded Vera-side working profile.
 * No GL context: structural regression, not a screening. */
import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';
const root=path.resolve(process.argv[2]||'.'),src=fs.readFileSync(root+'/tools/art_units/e05_transfer_metric_helpers.mjs','utf8').replace("j('art/units/E05.json')","j('art/units/E06.json')").replace('const raw=j(row.clip);',"const raw=globalThis.__proposal?JSON.parse(globalThis.__proposal):j(row.performances.R2.clip);").replace("'everyday':'trainee'","'everyday':(['denis','vera'].includes(person.role)?'patrol':'trainee')");
const override=src.replace('let b=fs.readFileSync(path.join(root,p)),n=', 'let b=fs.readFileSync(p.endsWith(\'/actor08.glb\')&&process.argv[3]?process.argv[3]:path.join(root,p)),n=');
const {setup,T,world,round}=await import('data:text/javascript;base64,'+Buffer.from(override).toString('base64'));


// Use the original rig and material data. Never take eye evidence from a cross-seat capture.
const h=await setup('E06.S02.P04'),a=h.actors.asya,find=x=>{let ret;a.mesh.traverse(m=>{if(m.name==='actor08_'+x)ret=m;});assert(ret);return ret;};const eye=find('eyes'),hair=find('hair'),face=find('face');
const eyeRaw=eye.geometry.attributes.position,first=new T.Vector3(),targets=[[],[]];let ray=new T.Raycaster();
for(let i=0;i<eyeRaw.count;i++){first.fromBufferAttribute(eyeRaw,i);if(first.z>.111)targets[first.x>0?1:0].push(i);}
function summary(t){h.present(t);for(let n of [eye,hair,face]){n.computeBoundingBox();n.computeBoundingSphere();}
 let sample=[];
 for(let side of targets){
  let col=[];for(let i of side){let p=new T.Vector3();eye.getVertexPosition(i,p);p.applyMatrix4(eye.matrixWorld);let v=p.clone().sub(h.cam.position);ray.set(h.cam.position,v.clone().normalize());ray.near=h.cam.near;ray.far=v.length();let hairHits=ray.intersectObject(hair),other=ray.intersectObject(face);let phys=hairHits[0];col.push({hair:phys?.faceIndex??null,skin:other[0]?.faceIndex??null,hairBeforeSkin:!!phys&&(!other.length||phys.distance<other[0].distance),eyeFrontPx:[round(p.clone().project(h.cam).x),round(p.clone().project(h.cam).y)]});}
  sample.push(col);}
 return {t,sample};}
let count=0,touched=0;for(let n=0;n<11;n++)for(const perEye of summary(11.5+n*.12).sample)for(const probe of perEye){count++;if(probe.hairBeforeSkin)touched++;}
assert.equal(count,352);assert.equal(touched,0,'opaque hair intersects the playback eye rays: '+touched);
console.log('all 352 animated pupil probes clear of hair throughout the 11 sampled poses');
