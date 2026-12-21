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

const sceneJSON=J(source,'story/episodes/E07.json').scenes['E07.S04'],ROLES=['denis','vera'];
const raw=[],ray=new T.Raycaster(),w=o=>o.getWorldPosition(new T.Vector3());
const eq=(a,b)=>{if(Array.isArray(a)&&Array.isArray(b)){assert.equal(a.length,b.length);for(let i=0;i<a.length;i++)eq(a[i],b[i]);}else if(typeof a=='number'&&typeof b=='number')assert(Math.abs(a-b)<.00001);else assert.deepEqual(a,b);};
for(let i=0;i<2;i++){
 const who=ROLES[i],id='E07.S04.P0'+(3+i),unit=G(dest,id),before=G(source,'E07.S04.P0'+(1+i)),after=G(source,'E07.S04.P0'+(5+i));
 const key=unit.performances.R2.clip,old=J(source,before.performances.R1.clip),next=J(source,after.clip),a=J(dest,key);
 assert(unit.variantOnly&&Object.keys(unit.performances).join()==='R2');assert.equal(a.duration,24);
 assert.equal(sceneJSON.shots.find(x=>x.id===id).durationMs,a.duration*1000);
 assert.deepEqual(a.props,old.props);eq(a.camera.at(-1).slice(1),next.camera[0].slice(1));
 for(const role of ROLES){
  const pos=a.actors[role],before=old.actors[role],following=next.actors[role];
  for(const k of ['root','feet','drop','elevation'])assert.deepEqual(pos[k],before[k]);
  for(const k of ['root','neck','spine']){eq(pos[k][0].slice(1),before[k][0].slice(1));eq(pos[k].at(-1).slice(1),following[k][0].slice(1));}
  for(const side in pos.hands){eq(pos.hands[side].keys.at(-1).slice(1),following.hands[side].keys[0].slice(1));}
 }
 raw.push(a);
 const room=(await mdl(unit.model)).clone(true),sc=new T.Scene(),camera=new T.PerspectiveCamera(42,16/9,.06,110);
 stage.attachDressing(room,await mdl(unit.dressing.model));sc.add(room);
 const actors={};for(const info of unit.cast){const o=actors[info.role]=stage.actorFrom(await mdl(info.model),info.role,new T.Texture());stage.dressVisible(o,'patrol');sc.add(o.group);}
 const rig=readClip(a,stage.curve),world={scenery:room,actors,n:{}},point=(n,p)=>room.getObjectByName(n).localToWorld(stage.B(...p));
 function visible(p,ignore=[]){const ndc=p.clone().project(camera);if(Math.abs(ndc.x)>.98||Math.abs(ndc.y)>.98||Math.abs(ndc.z)>=1)return false;
  const d=p.clone().sub(camera.position);ray.set(camera.position,d.clone().normalize());ray.near=.04;ray.far=d.length()-.045;
  return !ray.intersectObjects(room.children,true).some(hit=>{for(let node=hit.object;node;node=node.parent)if(!node.visible||ignore.includes(node.name))return false;return true;});
 }
 let contacts=0,maxMiss=0,penVisible=0,sourceVisible=0,hoverVisible=0,closest=Infinity,farthest=0;
 for(let j=0;j<=120;j++){
  const t=j/5;
  for(const role of ROLES){const ao=actors[role];stage.perform(ao,block(rig,role,t,stage.footing,stage.still),{},t+54,t,'measured','R2');ao.group.updateMatrixWorld(true);}
  applyProps(world,rig,t,T,stage.B);sc.updateMatrixWorld(true);frameCamera(camera,rig,t,T,stage.B);camera.updateMatrixWorld(true);
  for(const role of ROLES){
   const side=role==='denis'?'r':'l',other=actors[role],val=sample(rig.actors.get(role).hands[side].keys,t);
   const p=w(other.bones['hand_'+side]).lerp(w(other.bones['middle_01_'+side]),.68);
   if(val[3]>=.94){const ds=p.distanceTo(stage.B(...val.slice(0,3)));maxMiss=Math.max(maxMiss,ds);contacts++;}
   if(role==='denis'&&t>=17.1&&t<=20){const h=p.y-1.092;closest=Math.min(closest,h);farthest=Math.max(farthest,h);}
   if(role==='denis'&&t>=17&&t<=20.05&&visible(p))hoverVisible++;
  }
  if(t>2.3&&t<5.4&&visible(point('receipt_pencil',[0,0,0]),['receipt_pencil']))penVisible++;
  if(t>14.45&&t<16.5&&visible(point('receipt_radio',[0,0,.074]),['receipt_radio']))sourceVisible++;
 }
 const stats={who,samples:121,contacts,maxMiss,penVisible,sourceVisible,hoverVisible,closest,farthest};console.log(JSON.stringify(stats));
 if(!process.env.P52_DIAGNOSTIC){
  assert(contacts>25&&maxMiss<.035,'posed palm and authored contact target');assert(hoverVisible>=3,'hand reads without scenery occlusion');
  assert(closest>.005&&farthest<.082,'hand hovers above printed margin without entering it');
  if(who==='denis')assert(penVisible>=4&&sourceVisible>=3,'pen and incoming radio read in own camera');
 }
}
assert.deepEqual(raw[0].actors,raw[1].actors);assert.deepEqual(raw[0].props,raw[1].props);assert.notDeepEqual(raw[0].camera,raw[1].camera);
