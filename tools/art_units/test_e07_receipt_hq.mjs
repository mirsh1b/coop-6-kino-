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


const src=J(source,'story/episodes/E07.json').scenes['E07.S04'],book=J(dest,'art/units/E07.json').shots,raw={};
for(let n=1;n<=6;n++){
 const key='E07.S04.P0'+n+'.HQ',sh=src.shots.find(s=>s.id===key),u=book[key],a=raw[n]=J(dest,u.clip),c=readClip(a,stage.curve);
 assert.equal(a.duration*1000,sh.durationMs);assert.equal(c.camera[0][0],0);assert.equal(c.camera.at(-1)[0],a.duration);
 const act=Object.keys(a.actors);assert.deepEqual(act,u.cast.map(r=>r.role));assert(!act.includes('denis')&&!act.includes('vera'));
 for(const r of act) {const rig=stage.actorFrom(await mdl(u.cast.find(x=>x.role===r).model),r,new T.Texture());let previous=null;
  for(let i=0;i<=a.duration*4;i++){const t=i/4,p=block(c,r,t,stage.footing,stage.still);stage.perform(rig,p,{},t,t,'measured',sh.variant);rig.group.updateMatrixWorld(true);
   const v=rig.bones.head.getWorldPosition(new T.Vector3());assert(Number.isFinite(v.length()));if(previous)assert(v.distanceTo(previous)<.66,'head discontinuity: '+r);previous=v;}
 }
}
for(const [a,b] of [[1,5],[2,6],[3,5],[4,6]]) {
 assert.deepEqual(raw[a].camera.at(-1).slice(1),raw[b].camera[0].slice(1));
 for(const [role,p] of Object.entries(raw[a].actors))for(const k of ['root','neck','spine','elevation']){
  if(p[k])assert.deepEqual(p[k].at(-1).slice(1),raw[b].actors[role][k][0].slice(1));}
}
for(const [a,b] of [[1,2],[3,4],[5,6]]){assert.deepEqual(raw[a].actors,raw[b].actors);assert.deepEqual(raw[a].props,raw[b].props);assert.notDeepEqual(raw[a].camera,raw[b].camera);}
assert.notDeepEqual(raw[1].actors.timur.hands.r,raw[3].actors.timur.hands.r);console.log('6 cuts; 5 actual rigs; 4 Hz all poses; 4 continuity joins; two different physical responses.');
