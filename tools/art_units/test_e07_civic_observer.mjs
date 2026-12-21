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


const id='E07.S02.P90', unit=G(dest,id), a=J(dest,unit.clip),raw=J(source,'story/episodes/E07.json').scenes['E07.S02'].shots.find(s=>s.id===id);
assert.equal(raw.durationMs,37000);assert.equal(raw.cameraId,'cam-timur');assert.equal(a.duration,37);
const c=readClip(a,stage.curve),room=(await mdl(unit.model)).clone(true),scene=new T.Scene(),camera=new T.PerspectiveCamera(42,16/9,.06,110);
stage.attachDressing(room,await mdl(unit.dressing.model));scene.add(room);
const actors={};for(const info of unit.cast){const o=actors[info.role]=stage.actorFrom(await mdl(info.model),info.role,new T.Texture());stage.dressVisible(o,['timur','asya','denis','vera','lida'].includes(info.role)?'patrol':'everyday');scene.add(o.group);}
const world={scenery:room,actors,n:{}};
function pose(t,precise){for(const [r,o] of Object.entries(actors)){
 stage.perform(o,block(c,r,t,stage.footing,stage.still),{},t,t,'measured','base');o.group.updateMatrixWorld(true);
 if(precise)o.mesh.traverse(m=>{if(m.isSkinnedMesh){m.skeleton.update();m.computeBoundingSphere();if(m.boundingBox)m.computeBoundingBox();}});
}applyProps(world,c,t,T,stage.B);scene.updateMatrixWorld(true);frameCamera(camera,c,t,T,stage.B);camera.updateMatrixWorld(true);}
function visible(t,n,p){pose(t,true);const target=room.getObjectByName(n).localToWorld(stage.B(...p)),ndc=target.clone().project(camera),d=target.clone().sub(camera.position),rc=new T.Raycaster(camera.position,d.clone().normalize(),.06,d.length()-.035);
 const hits=rc.intersectObjects([room,...Object.values(actors).map(o=>o.mesh)],true).filter(hit=>{for(let obj=hit.object;obj;obj=obj.parent){if(!obj.visible||obj.name===n)return false;}return true;});
 const first=hits[0];return {t,n,frustum:[ndc.x,ndc.y].map(v=>+v.toFixed(2)),hit:first?.object.name||null,visible:Math.abs(ndc.x)<.94&&Math.abs(ndc.y)<.94&&Math.abs(ndc.z)<1&&!first};}

const srcStitch=[5,7].map(n=>readClip(J(source,'assets/visual/clips/ce07s02p0'+n+'.json'),stage.curve));
let footError=0,allSamples=0;
for(let i=0;i<=37*30;i++){const t=i/30,k=t<18?0:1,local=k?t-18:t;
 for(const role of Object.keys(actors)){const v=block(c,role,t,stage.footing,stage.still),old=block(srcStitch[k],role,local,stage.footing,stage.still);
 assert(v.pos.distanceTo(old.pos)<.00001);for(const side of ['r','l'])footError=Math.max(footError,v.feet[side].distanceTo(old.feet[side]));allSamples++;}
}
assert(footError<=.00701);
const q=[];for(const t of [16.65,17.13,17.77])q.push(visible(t,'civic_direction',[0,-.021,0]));
for(const t of [20.3,21.8])q.push(visible(t,'civic_house_number',[.013,0,0]));
console.log(JSON.stringify({allSamples,footErrorM:footError,q}));assert(q.filter(v=>v.visible).length===5,'main evidence concealed');

for(const t of [25.65,27.15,28.70]){pose(t,true);const target=actors.asya.bones.head.getWorldPosition(new T.Vector3()),d=target.clone().sub(camera.position),rc=new T.Raycaster(camera.position,d.clone().normalize(),.06,d.length()-.05),ndc=target.clone().project(camera);
 const occlusion=rc.intersectObjects([room,...Object.entries(actors).filter(([r])=>r!=='asya').map(([r,a])=>a.mesh)],true).find(h=>{for(let obj=h.object;obj;obj=obj.parent)if(!obj.visible)return false;return true;});
 assert(Math.abs(ndc.x)<.80&&Math.abs(ndc.y)<.8&&!occlusion,'permanent escort blocked by '+occlusion?.object.name+' at '+t);
}console.log('Late escort visible with both or either remote principal.');