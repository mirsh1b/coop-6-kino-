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



for(let n=1;n<=4;n++){const id='E07.S02.P0'+n+'.HQ',unit=G(dest,id),a=J(dest,unit.clip),raw=J(source,'story/episodes/E07.json').scenes['E07.S02'].shots.find(s=>s.id===id);
const owner=n%2?'timur':'asya',remote=n%2?'denis':'vera';assert.equal(raw.durationMs,17000);assert.equal(raw.cameraId,'hq-'+owner);assert(!a.actors[remote]);assert(unit.cast.every(x=>x.role!==remote));
const c=readClip(a,stage.curve),room=(await mdl(unit.model)).clone(true),sc=new T.Scene(),camera=new T.PerspectiveCamera(42,16/9,.06,110);
stage.attachDressing(room,await mdl(unit.dressing.model));sc.add(room);const actors={};for(const info of unit.cast){const o=actors[info.role]=stage.actorFrom(await mdl(info.model),info.role,new T.Texture());stage.dressVisible(o,info.role==='gleb'?'everyday':'patrol');sc.add(o.group);}
const world={scenery:room,actors,n:{}};
function pose(t,precise){for(const [r,o] of Object.entries(actors)){stage.perform(o,block(c,r,t,stage.footing,stage.still),{},t,t,'measured',raw.variant);o.group.updateMatrixWorld(true);
 if(precise)o.mesh.traverse(m=>{if(m.isSkinnedMesh){m.skeleton.update();m.computeBoundingSphere();if(m.boundingBox)m.computeBoundingBox();}});}
applyProps(world,c,t,T,stage.B);sc.updateMatrixWorld(true);frameCamera(camera,c,t,T,stage.B);camera.updateMatrixWorld(true);}
let checkpoints;
if(n===1)checkpoints=[[6.36,'lida'],[7.25,'lida'],[8.35,'lida']];
if(n===2)checkpoints=[[4.1,'timur'],[5.6,'timur'],[6.28,'timur']];
if(n===3)checkpoints=[[10.60,'asya'],[11.,'asya']];
if(n===4)checkpoints=[[6.36,'civic_rain_lip'],[8.49,'civic_rain_lip'],[10.5,'civic_rain_lip']];
const checks=[];for(const [t,name] of checkpoints){
 pose(t,true);const subject=actors[name],obj=subject?.bones.head||room.getObjectByName(name),q=obj.getWorldPosition(new T.Vector3()),d=q.clone().sub(camera.position),rc=new T.Raycaster(camera.position,d.clone().normalize(),.06,d.length()-.05),ndc=q.clone().project(camera);
 const hit=rc.intersectObjects([room,...Object.entries(actors).filter(([r])=>r!==name).map(([_,a])=>a.mesh)],true).find(h=>{for(let obj=h.object;obj;obj=obj.parent){if(!obj.visible||obj.name===name||obj.name==='civic_windows')return false;}return true;});
 checks.push({t,name,ndc:[ndc.x,ndc.y].map(x=>+x.toFixed(2)),hit:hit?.object.name||null,show:Math.abs(ndc.x)<.91&&Math.abs(ndc.y)<.91&&!hit});}
console.log(n,JSON.stringify(checks));assert(checks.every(r=>r.show),'occluded main subject');
}
