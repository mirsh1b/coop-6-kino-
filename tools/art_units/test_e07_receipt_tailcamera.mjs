// Uses production Three, the measured actor rigger and authored geometry, not a QA overlay.
import fs from 'node:fs';import path from 'node:path';import {pathToFileURL} from 'node:url';import assert from 'node:assert/strict';
const dest=path.resolve(process.argv[2]||'.'),source=path.resolve(process.argv[3]||dest),v=path.join(source,'assets/visual'),prefix=pathToFileURL(v+'/').href;
const T=await import(prefix+'vendor/three.mjs'),{GLTFLoader}=await import(prefix+'vendor/gltf.mjs'),{readClip,block,applyProps,frameCamera,sample}=await import(prefix+'motion.mjs');
const staged=fs.readFileSync(path.join(v,'stage.mjs'),'utf8').replace(/(['"])\.\//g,'$1'+prefix)+'\nexport {curve,footing,still,actorFrom,perform,B,dressVisible};';
const stage=await import('data:text/javascript;base64,'+Buffer.from(staged).toString('base64'));
const J=(root,p)=>JSON.parse(fs.readFileSync(path.join(root,p))),G=(x,p)=>J(x,'art/units/E07.json').shots[p];
const load=new Map();
async function mdl(file){
 if(load.has(file))return load.get(file);
 const raw=fs.readFileSync(path.join(source,file)),len=raw.readUInt32LE(12),doc=JSON.parse(raw.subarray(20,20+len));
 delete doc.images;delete doc.textures;delete doc.samplers;
 for(const mat of doc.materials||[])for(const field of [mat,mat.pbrMetallicRoughness||{}])for(const k of Object.keys(field))if(k.toLowerCase().includes('texture'))delete field[k];
 const json=Buffer.from(JSON.stringify(doc)),n=(json.length+3)&~3,head=Buffer.alloc(20+n,32);raw.copy(head,0,0,20);head.writeUInt32LE(n,12);json.copy(head,20);
 const full=Buffer.concat([head,raw.subarray(20+len)]);full.writeUInt32LE(full.length,8);
 const r=(await new GLTFLoader().parseAsync(full.buffer.slice(full.byteOffset,full.byteOffset+full.byteLength),'')).scene;load.set(file,r);return r;
}


const id='E07.S04.P90', unit=G(dest,id), a=J(dest,unit.clip),raw=J(source,'story/episodes/E07.json').scenes['E07.S04'].shots.find(s=>s.id===id);
assert.equal(raw.durationMs,39000);assert.equal(raw.cameraId,'cam-asya');assert.equal(a.duration,39);
const c=readClip(a,stage.curve),room=(await mdl(unit.model)).clone(true),scene=new T.Scene(),camera=new T.PerspectiveCamera(42,16/9,.06,110);
stage.attachDressing(room,await mdl(unit.dressing.model));scene.add(room);
const actors={};for(const info of unit.cast){const o=actors[info.role]=stage.actorFrom(await mdl(info.model),info.role,new T.Texture());stage.dressVisible(o,info.role==='asya'?'patrol':'civil');scene.add(o.group);}
const world={scenery:room,actors,n:{}};
function pose(t,precise){for(const [r,o] of Object.entries(actors)){
 stage.perform(o,block(c,r,t,stage.footing,stage.still),{},t,t,'measured','base');o.group.updateMatrixWorld(true);
 if(precise)o.mesh.traverse(m=>{if(m.isSkinnedMesh){m.skeleton.update();m.computeBoundingSphere();if(m.boundingBox)m.computeBoundingBox();}});
}applyProps(world,c,t,T,stage.B);scene.updateMatrixWorld(true);frameCamera(camera,c,t,T,stage.B);camera.updateMatrixWorld(true);}
let min=Infinity,observed=[];
for(let n=0;n<=195;n++){const t=n/5;pose(t,false);const people=Object.keys(actors).filter(r=>r!=='gleb').map(r=>actors[r].group.position);
 for(let i=0;i<people.length;i++)for(let j=i+1;j<people.length;j++)min=Math.min(min,Math.hypot(people[i].x-people[j].x,people[i].z-people[j].z));}
assert(min>.50,'pedestrian roots overlap:'+min);
function visible(t,n,p){pose(t,true);const target=room.getObjectByName(n).localToWorld(stage.B(...p)),ndc=target.clone().project(camera),d=target.clone().sub(camera.position),rc=new T.Raycaster(camera.position,d.clone().normalize(),.06,d.length()-.035);
 const hits=rc.intersectObjects([room,...Object.values(actors).map(o=>o.mesh)],true).filter(hit=>{for(let obj=hit.object;obj;obj=obj.parent){if(!obj.visible||obj.name===n)return false;}return true;});
 const first=hits[0];return {t,n,frustum:[ndc.x,ndc.y].map(v=>+v.toFixed(2)),hit:first?.object.name||null,visible:Math.abs(ndc.x)<.94&&Math.abs(ndc.y)<.94&&Math.abs(ndc.z)<1&&!first};}
for(const t of [9.6,11.5,13.3])observed.push(visible(t,'civic_mirror',[-1.06,.714,1.172]));
for(const t of [19.25,21.5])observed.push(visible(t,'civic_direction',[0,-.021,0]));
console.log(JSON.stringify({samples:196,minimumPedestrianDistanceM:min,observed}));
assert(observed.slice(0,3).every(x=>x.visible),'side mirror occluded');assert(observed.slice(3).every(x=>x.visible),'public sign occluded');
