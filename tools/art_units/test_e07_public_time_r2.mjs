// CPU only: two existing High sets, actual rig and scene-ray checks, no launch.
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
const end=x=>x.at(-1).slice(1),begin=x=>x[0].slice(1),same=(a,b)=>assert(a.every((x,i)=>Math.abs(x-b[i])<.000015));
const ray=new T.Raycaster(),w=o=>o.getWorldPosition(new T.Vector3()),raws=[];
for(let i=0;i<2;i++){
 const n=3+i,r=i?'vera':'denis',g=G(dest,'E07.S03.P0'+n),prevG=G(source,'E07.S03.P0'+(n-2)),nextG=G(source,'E07.S03.P0'+(n+2));
 assert.deepEqual(g,{...prevG,clip:g.clip});const raw=J(dest,g.clip),old=J(source,prevG.clip),next=J(source,nextG.clip);raws.push(raw);
 assert.equal(raw.duration,23);same(begin(raw.camera),begin(old.camera));same(end(raw.camera),begin(next.camera));
 for(const [role,a] of Object.entries(raw.actors)){
  same(begin(a.root),begin(old.actors[role].root));same(end(a.root),begin(next.actors[role].root));
  for(const s of ['l','r']){same(begin(a.feet[s]),begin(old.actors[role].feet[s]));same(end(a.feet[s]),begin(next.actors[role].feet[s]));}
 }
 assert(!raw.actors.worker.hands,'no inherited R1 removal or mute gestures');assert.deepEqual(raw.props.civic_crate_a,old.props.civic_crate_a);assert.deepEqual(raw.props.civic_crate_b,old.props.civic_crate_b);
 for(const k of ['f7_portable_monitor','f7_power_led']){
  assert(raw.props[k].transform.every(x=>x.slice(1).every((v,i)=>v===old.props[k].transform[0][i+1])));
  assert(raw.props[k].visible.every(x=>x[1]===1),'public cabinet stays mounted and lit');
 }
 const rig=readClip(raw,stage.curve),room=(await mdl(g.model)).clone(true),sc=new T.Scene(),camera=new T.PerspectiveCamera(42,16/9,.06,110);
 stage.attachDressing(room,await mdl(g.dressing.model));sc.add(room);const actors={},cast={};
 for(const a of g.cast){const o=actors[a.role]=stage.actorFrom(await mdl(a.model),a.role,new T.Texture());stage.dressVisible(o,'patrol');sc.add(o.group);cast[a.role]=a;}
 const world={scenery:room,actors,n:{}},node=k=>room.getObjectByName(k),point=(n,p)=>node(n).localToWorld(stage.B(...p));
 const occ=(p,pardon=[])=>{
  const z=p.clone().project(camera);if(Math.abs(z.x)>.90||Math.abs(z.y)>.9||Math.abs(z.z)>=1)return 'frustum';
  const d=p.clone().sub(camera.position);ray.set(camera.position,d.clone().normalize());ray.near=.06;ray.far=d.length()-.048;
  const h=ray.intersectObjects(room.children,true).find(hit=>{for(let o=hit.object;o;o=o.parent)if(!o.visible||pardon.includes(o.name))return false;return true;});
  return h?.object?.name||'';
 };
 let lit=0,walk=0,witness=0,terminalHidden=0,maxGrip=0,minimumPair=9,displacement=0,last=null;const lookFaults=[];
 for(let j=0;j<=115;j++){
  const t=j/5;
  for(const [k,a] of Object.entries(actors)){const m=block(rig,k,t,stage.footing,stage.still);stage.perform(a,m,{},t+54,t,'measured','R2');a.group.updateMatrixWorld(true);}
  applyProps(world,rig,t,T,stage.B);sc.updateMatrixWorld(true);frameCamera(camera,rig,t,T,stage.B);camera.updateMatrixWorld(true);
  const led=point('f7_power_led',[.083,-.075,.048]);
  if(t>1.3&&t<5&&!occ(led,['f7_power_led','f7_portable_monitor']))lit++;
  if(t>=6&&t<=12.6&&!occ(w(actors.timur.bones.head),[]))walk++;
  if(t>=9.6&&t<=14.6&&!occ(w(actors.lida.bones.head),[]))witness++;
  if(t>=21&&occ(led,['f7_power_led','f7_portable_monitor'])==='frustum')terminalHidden++;
  const tm=w(actors.timur.group),li=w(actors.lida.group);
  minimumPair=Math.min(minimumPair,Math.hypot(tm.x-li.x,tm.z-li.z));
  if(last)displacement+=Math.hypot(tm.x-last.x,tm.z-last.z);last=tm;
  for(const [who,id] of [['adulta','a'],['adultb','b']]){
   const h=rig.actors.get(who).hands.l;if(sample(h.keys,t)[3]<.95)continue;
   for(const [s,k] of [['l',-1],['r',1]]){
    const b=actors[who].bones,actual=w(b['hand_'+s]).lerp(w(b['middle_01_'+s]),.68);
    maxGrip=Math.max(maxGrip,actual.distanceTo(point('civic_crate_'+id,[k*.209,0,.139])));
   }
  }
 }
 const stats={role:r,samples:116,lit,walk,witness,terminalHidden,minimumPair,displacement,maxGrip};console.log(JSON.stringify(stats));
 if(!process.env.P52_DIAGNOSTIC){
  assert(lit>=3,'physically visible operating cabinet');
  assert(walk>=9&&witness>=5,'visible walk to the witness');
  assert(terminalHidden>=8,'cabinet leaves the lens before shared cut, no on-screen disappearance');
  assert(displacement>=2.6&&minimumPair>.45&&minimumPair<.80,'departure and a safe conversational distance');
  assert(maxGrip<.027,'preserved case contacts on actual meshes');
 }
}
assert.deepEqual(raws[0].actors,raws[1].actors);assert.deepEqual(raws[0].props,raws[1].props);assert.notDeepEqual(raws[0].camera,raws[1].camera);
