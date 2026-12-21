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
 const raw=fs.readFileSync(fs.existsSync(path.join(dest,file))?path.join(dest,file):path.join(source,file)),len=raw.readUInt32LE(12),doc=JSON.parse(raw.subarray(20,20+len));
 delete doc.images;delete doc.textures;delete doc.samplers;
 for(const mat of doc.materials||[])for(const field of [mat,mat.pbrMetallicRoughness||{}])for(const k of Object.keys(field))if(k.toLowerCase().includes('texture'))delete field[k];
 const json=Buffer.from(JSON.stringify(doc)),n=(json.length+3)&~3,head=Buffer.alloc(20+n,32);raw.copy(head,0,0,20);head.writeUInt32LE(n,12);json.copy(head,20);
 const full=Buffer.concat([head,raw.subarray(20+len)]);full.writeUInt32LE(full.length,8);
 const r=(await new GLTFLoader().parseAsync(full.buffer.slice(full.byteOffset,full.byteOffset+full.byteLength),'')).scene;load.set(file,r);return r;
}


const sh=J(source,'story/episodes/E07.json').scenes['E07.S04'].shots,bs=J(dest,'art/units/E07.json').shots,raw=[];
for(const [n,wearer] of [[7,'timur'],[8,'asya']]){
 const id='E07.S04.P0'+n+'.HQ',u=bs[id],a=J(dest,u.clip);raw.push(a);assert.equal(sh.find(x=>x.id===id).cameraId,'hq-'+wearer);
 const room=(await mdl(u.model)).clone(true),scene=new T.Scene(),camera=new T.PerspectiveCamera(42,16/9,.06,110);
 stage.attachDressing(room,await mdl(u.dressing.model));scene.add(room);
 const actors={};for(const info of u.cast){const o=actors[info.role]=stage.actorFrom(await mdl(info.model),info.role,new T.Texture());stage.dressVisible(o,'patrol');scene.add(o.group);}
 const c=readClip(a,stage.curve),world={scenery:room,actors,n:{}},w=o=>o.getWorldPosition(new T.Vector3()),stats={};
 for(let i=0;i<=140;i++){const t=i/10;for(const [r,o] of Object.entries(actors)){stage.perform(o,block(c,r,t,stage.footing,stage.still),{},t,t,'measured','HQ');o.group.updateMatrixWorld(true);}
 applyProps(world,c,t,T,stage.B);scene.updateMatrixWorld(true);frameCamera(camera,c,t,T,stage.B);camera.updateMatrixWorld(true);
 for(const [role,side,delta] of [['timur','r',0],['asya','l',4.25]]){
  const k=t-delta;if(k<2.01||k>5.55)continue;const o=actors[role],gap=w(o.bones['hand_'+side]).lerp(w(o.bones['middle_01_'+side]),.68).distanceTo(room.getObjectByName('return_rec_'+role).localToWorld(stage.B(role==='timur'?.012:-.012,-.034,.006)));
  const e=stats[role]??={max:0,t:0,seen:0};if(gap>e.max){e.max=gap;e.t=t;}
  if(i%5!==0)continue;const target=room.getObjectByName('return_rec_'+role),q=w(target),ndc=q.clone().project(camera),d=q.clone().sub(camera.position),rc=new T.Raycaster(camera.position,d.clone().normalize(),.06,d.length()-.048);
  for(const a of Object.values(actors))a.mesh.traverse(n=>{if(n.isSkinnedMesh){n.skeleton.update();n.computeBoundingSphere();if(n.boundingBox)n.computeBoundingBox();}});
  const hit=rc.intersectObjects([room,...Object.values(actors).map(x=>x.mesh)],true).find(h=>{for(let obj=h.object;obj;obj=obj.parent){if(!obj.visible||obj===target||obj===o.mesh)return false;}return true;});
  if(!hit&&Math.abs(ndc.x)<.98&&Math.abs(ndc.y)<.98&&Math.abs(ndc.z)<1)e.seen++;
 }
 }console.log(wearer,stats);for(const [r,e] of Object.entries(stats)){assert(e.max<.037,r+' unreal grip '+e.max+' at '+e.t);assert(e.seen>=3,'occluded '+r);}
}
assert.deepEqual(raw[0].actors,raw[1].actors);assert.deepEqual(raw[0].props,raw[1].props);assert.notDeepEqual(raw[0].camera,raw[1].camera);
