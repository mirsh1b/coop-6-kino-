import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as T from '../../assets/visual/vendor/three.mjs';
import {GLTFLoader} from '../../assets/visual/vendor/gltf.mjs';
import {readClip,sample,frameCamera,applyProps,block} from '../../assets/visual/motion.mjs';

const root=new URL('../../',import.meta.url),visual=new URL('assets/visual/',root);
const read=p=>fs.readFileSync(new URL(p,root)),json=p=>JSON.parse(read(p));
const src=read('assets/visual/stage.mjs').toString().replace(/(['"])\.\//g,'$1'+visual.href)
 +'\nexport {curve,footing,still,actorFrom,perform,B,dressVisible,sceneLights};';
const stage=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'));
const specs=['P05','P06'].map(k=>json('art/units/E04.json').shots['E04.S05.'+k]),raw=specs.map(x=>json(x.clip));
const c=raw.map(x=>readClip(x,stage.curve));
const pos=(clip,k,t)=>sample(clip.props.get(k).transform,t),approach=(x,y,n,p)=>assert.ok(Math.abs(x-y)<=n,p+' '+x+' vs '+y);
function meta(p){const b=read(p);return JSON.parse(b.subarray(20,20+b.readUInt32LE(12)));}
const glbs=new Map();
async function load(p){
 if(!glbs.has(p))glbs.set(p,(async ()=>{
  const b=read(p),o=20+b.readUInt32LE(12),doc=meta(p);
  delete doc.images;delete doc.textures;delete doc.samplers;
  for(const mat of doc.materials||[])for(const field of [mat,mat.pbrMetallicRoughness||{}])for(const k of Object.keys(field))if(k.toLowerCase().includes('texture'))delete field[k];
  const j=Buffer.from(JSON.stringify(doc)),n=(j.length+3)&~3,h=Buffer.alloc(20+n,32);b.copy(h,0,0,20);h.writeUInt32LE(n,12);j.copy(h,20);
  const bytes=Buffer.concat([h,b.subarray(o)]);bytes.writeUInt32LE(bytes.length,8);
  return (await new GLTFLoader().parseAsync(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),'')).scene;
 })());
 return glbs.get(p);
}
const allRoles=['denis','vera'];
async function bench(i){
 const s=specs[i],backdrop=(await load(s.model)).clone(true),scene=new T.Scene(),camera=new T.PerspectiveCamera(42,16/9,.06,110);
 scene.add(backdrop);backdrop.traverse(o=>{if(o.userData?.stageGrantOnly===true)o.visible=false;});const lamp=stage.sceneLights(scene,true,null,'night_duty');
 const actors={};for(const r of s.cast)if(allRoles.includes(r.role)){
  const a=actors[r.role]=stage.actorFrom(await load(r.model),r.role,new T.Texture());stage.dressVisible(a,'trainee');scene.add(a.group);
 }
 const w={n:{},scenery:backdrop,actors};
 function pose(t,rays=false){
  for(const [role,a] of Object.entries(actors)){
   stage.perform(a,block(c[i],role,t,stage.footing,stage.still),{},t,t,s.setup,'ID');a.group.updateMatrixWorld(true);
   if(rays)a.mesh.traverse(o=>{if(o.isSkinnedMesh){o.skeleton.update();o.computeBoundingSphere();if(o.boundingBox)o.computeBoundingBox();}});
  }
  applyProps(w,c[i],t,T,stage.B);lamp.update(w);scene.updateMatrixWorld(true);
  frameCamera(camera,c[i],t,T,stage.B);camera.updateMatrixWorld(true);
 }
 const visible=h=>{for(let obj=h.object;obj;obj=obj.parent)if(!obj.visible)return false;return true;};
 function target(q,n,allowed=[]){
  const v=q.clone().project(camera);assert.ok(Math.abs(v.x)<.94&&Math.abs(v.y)<.94&&Math.abs(v.z)<1,n+' projection '+v.toArray());
  const d=q.clone().sub(camera.position),rc=new T.Raycaster(camera.position,d.clone().normalize(),.06,d.length()-.043);
  const hits=rc.intersectObjects([backdrop,...Object.values(actors).map(a=>a.mesh)],true);
  const deepest=hits.find(x=>{
   if(!visible(x)||x.object.material?.transparent&&x.object.material.opacity<.15)return false;
   for(let p=x.object;p;p=p.parent)if(allowed.includes(p.name)||allowed.some(name=>p===actors[name]?.mesh||p===actors[name]?.group))return false;
   return true;
  });
  assert.ok(!deepest,n+' occluded by '+deepest?.object?.name);
 }
 return {pose,actors,backdrop,camera,target,scene};
}

test('the exterior holds end empty and neither chair or adjacent private action moves into the office cut',()=>{
 for(let i=0;i<2;i++){
  const prev=json('assets/visual/clips/e04_e04_s05_p0'+(3+i)+'.json');assert.ok(prev.props.e04_wet_chair_l&&prev.props.e04_wet_chair_r);
  for(const a of Object.values(prev.actors))for(const h of Object.values(a.hands))assert.equal(h.keys.at(-1).at(-1),0);
  assert.equal(c[i].duration,8);assert.equal(specs[i].model,'assets/visual/e04_duty.glb');assert.ok(!specs[i].dressing&&!specs[i].portraits&&!specs[i].card);
  assert.equal(c[i].props.has('e04_wet_chair_l'),false);assert.equal(c[i].props.has('e04_duty_pen'),i===0);assert.equal(c[i].props.has('e04_duty_mailflap'),i===1);
 }
 const panel=c[1].props.get('e04_duty_mailflap').transform;assert.equal(sample(panel,0)[3],-59);assert.equal(sample(panel,1.12)[3],0);
 assert.notDeepEqual(raw[0].camera[0],raw[1].camera[0]);
 for (const role of allRoles)assert.deepEqual(raw[0].actors[role].root,raw[1].actors[role].root);
});
test('real pen, original mail flap and common switch action; models never overlap through the open corridor',async()=>{
 const worst={},numb={};let spacing=Infinity,closest=null;
 for(const i of [0,1]){
  const w=await bench(i);for(let t0=0;t0<=128;t0++){
   const t=t0/16;w.pose(t);
   for(const [role,h,id,off]of (i===0?[['denis','r','e04_duty_pen',[.005,0,.002]]]:[['vera','r',t<2?'e04_duty_mailflap':'e04_duty_switch',t<2?[.052,-.026,-.036]:[.012,-.024,.012]]])){
    const key=sample(c[i].actors.get(role).hands[h].keys,t);if(key[3]<.997)continue;
    let a=w.actors[role],gt=w.backdrop.getObjectByName(id).localToWorld(stage.B(...off));let palm=a.bones['hand_'+h].getWorldPosition(new T.Vector3()).lerp(a.bones['middle_01_'+h].getWorldPosition(new T.Vector3()),.68);
    const d=palm.distanceTo(gt);if(d>(worst[id]?.[0]||0))worst[id]=[d,t];numb[id]=(numb[id]||0)+1;
   }
   const D=w.actors.denis.group.position,V=w.actors.vera.group.position;if(D.distanceTo(V)<spacing){spacing=D.distanceTo(V);closest=[i,t,D.toArray(),V.toArray()];}
   for(const a of Object.values(w.actors))if(Math.abs(a.group.position.z+3.67)<.05)assert.ok(a.group.position.x>2.00&&a.group.position.x<2.58,'centres walk through open portal aperture');
  }
  w.pose(4.69);const p=()=>w.scene.children.filter(n=>n.isPointLight&&n.intensity>0).map(n=>n.intensity);const on=p();w.pose(5.5);assert.ok(p().every((n,k)=>n<on[k]*.11));
 }
 console.log('contacts',numb,worst,'clearance',spacing,closest);
 assert.ok(spacing>.405,JSON.stringify(closest));assert.equal(Object.keys(numb).length,3);for(const[id,v]of Object.entries(worst))assert.ok(v[0]<.025,id+' '+v);
});
test('both distinct lenses see physical actions and their lit sign, without an unauthorized text insert',async()=>{
 let issues=[];const benches=await Promise.all([0,1].map(bench));
 const pts=[[0,.65,'e04_duty_pen'],[0,2.1,'e04_duty_log'],[0,5,'e04_duty_letter'],[0,5.47,'e04_duty_letter'],[0,7.44,'denis'],[1,.76,'e04_duty_mailflap'],[1,2.7,'vera'],[1,5.17,'e04_duty_switch'],[1,6.52,'vera'],[1,7.91,'denis']];
 const targets={e04_duty_pen:[.059,0,.003],e04_duty_log:[.101,-.010,.012],e04_duty_letter:[0,-.013,.003],e04_duty_mailflap:[.052,-.029,-.035],e04_duty_switch:[.012,-.023,.014]};
 for(const [i,t,n]of pts){const w=benches[i];w.pose(t,true);let q,allowed;
  if(w.actors[n]){q=w.actors[n].bones.head.getWorldPosition(new T.Vector3());allowed=[n];}
  else {q=w.backdrop.getObjectByName(n).localToWorld(stage.B(...targets[n]));allowed=[n];if(n==='e04_duty_pen')allowed.push('denis');if(n.includes('mailflap')||n.includes('switch'))allowed.push('vera');}
  try {w.target(q,n+' '+i+' '+t,allowed);}catch(e){issues.push(e.message.split('\n')[0]);}
 }
 assert.deepEqual(issues,[]);
});
