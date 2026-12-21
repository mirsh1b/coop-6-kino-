import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as T from '../../assets/visual/vendor/three.mjs';
import {GLTFLoader} from '../../assets/visual/vendor/gltf.mjs';
import {readClip,sample,frameCamera,applyProps,block} from '../../assets/visual/motion.mjs';

const root=new URL('../../',import.meta.url),visual=new URL('assets/visual/',root);
const read=p=>fs.readFileSync(new URL(p,root)),json=p=>JSON.parse(read(p));
const src=read('assets/visual/stage.mjs').toString().replace(/(['"])\.\//g,'$1'+visual.href)
 +'\nexport {curve,footing,still,actorFrom,perform,B,dressVisible};';
const stage=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'));
const units=json('art/units/E09.json').shots,raw=['P01','P02','P19','P20'].map(key=>json(units['E09.S06.'+key].clip));
const specs=['P01','P02','P19','P20'].map(key=>units['E09.S06.'+key]);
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
const allRoles=['denis','vera','lida','asya','older','adultb','adulta','archivist','porterd','marina','gleb'];
async function bench(i){
 const s=specs[i],backdrop=(await load(s.model)).clone(true),scene=new T.Scene(),camera=new T.PerspectiveCamera(42,16/9,.06,110);
 stage.attachDressing(backdrop,await load(s.dressing.model));scene.add(backdrop);
 const actors={};for(const r of s.cast)if(allRoles.includes(r.role)){
  const a=actors[r.role]=stage.actorFrom(await load(r.model),r.role,new T.Texture());stage.dressVisible(a,'elite');scene.add(a.group);
 }
 const w={n:{},scenery:backdrop,actors};
 function pose(t,rays=false){
  for(const [role,a] of Object.entries(actors)){
   stage.perform(a,block(c[i],role,t,stage.footing,stage.still),{},t,t,s.setup,'ID');a.group.updateMatrixWorld(true);
   if(rays)a.mesh.traverse(o=>{if(o.isSkinnedMesh){o.skeleton.update();o.computeBoundingSphere();if(o.boundingBox)o.computeBoundingBox();}});
  }
  applyProps(w,c[i],t,T,stage.B);scene.updateMatrixWorld(true);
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
 return {pose,actors,backdrop,camera,target};
}

test('one continuous printworks on each seat; only its own late slot can show confirmation',()=>{
 for(let i=0;i<4;i++){
  const p=i<2?json('assets/visual/clips/e09_exit_p'+(i?'10':'09')+'.json'):raw[i-2];if(i>=2)assert.deepEqual(raw[i].camera[0],[0,...p.camera.at(-1).slice(1)]);else assert.notDeepEqual(raw[i].camera[0].slice(1,4),p.camera.at(-1).slice(1,4));
  for (const [r,v]of Object.entries(p.actors)){assert.deepEqual(raw[i].actors[r].root[0],[0,...v.root.at(-1).slice(1)]);for(const h of ['l','r'])assert.deepEqual(raw[i].actors[r].feet[h][0],[0,...v.feet[h].at(-1).slice(1)]);}
  assert.equal(c[i].duration,i<2?10:22);assert.equal(c[i].props.has('last_post_image'),i%2===1);assert.equal(Boolean(specs[i].portraits),i===3);
  assert.ok([...c[i].props.keys()].filter(k=>k.startsWith('dry_step_')).length>=4);
 }
 for(const [id,z]of [['record_pouch',1.064],['field_recorder',1.0525],['p09_exit_lamp',1.086]]){const tr=c[2].props.get(id).transform;for(const t of [0,5,12,22])assert.ok(Math.abs(sample(tr,t)[2]-z)<1e-8);}
 assert.equal(sample(c[3].props.get('last_post_image').visible,10.5)[0],0);assert.equal(sample(c[3].props.get('last_post_image').visible,13)[0],1);assert.equal(sample(c[3].props.get('last_post_image').visible,21)[0],0);
});
test('real rig contacts with field recorder, case, lamp and both desk buttons; body clearance',async()=>{
 const worst={},numb={};let spacing=Infinity,closest=null;
 for(const i of [0,2]){
  const w=await bench(i);for(let k=0;k<=c[i].duration*4;k++){
   let t=k/4;w.pose(t);
   for(const [role,h,id,off]of (i===0?[['asya','l','record_pouch',[.036,0,-.012]],['asya','r','field_recorder',[-.036,0,-.012]],['vera','l','p09_exit_lamp',[0,0,.105]]]:[['denis','r','p09_mic_a',[-.034,-.026,.037]],['vera','l','p09_mic_b',[.034,-.026,.037]]])){
    if(i===0&&t>9.86||id.includes('lamp')&&t>1.65)continue;const key=sample(c[i].actors.get(role).hands[h].keys,t);if(key[3]<.997)continue;
    let a=w.actors[role],gt=w.backdrop.getObjectByName(id).localToWorld(stage.B(...off));let palm=a.bones['hand_'+h].getWorldPosition(new T.Vector3()).lerp(a.bones['middle_01_'+h].getWorldPosition(new T.Vector3()),.68);
    const d=palm.distanceTo(gt);if(d>(worst[id]?.[0]||0))worst[id]=[d,t];numb[id]=(numb[id]||0)+1;
   }
   let pts=[];for(const [r,a]of c[i].actors){const st=block(c[i],r,t,stage.footing,stage.still,{});for(const [other,p]of pts){let d=st.pos.distanceTo(p);if(d<spacing){spacing=d;closest=[r,other,i,t];}}pts.push([r,st.pos]);}
  }
 }
 console.log('contacts',numb,worst,'min separation',spacing,closest);
 assert.ok(spacing>.40,JSON.stringify(closest));for(const[r,v]of Object.entries(worst))assert.ok(v[0]<.021,r+' '+v);assert.equal(Object.keys(numb).length,5);
});
test('both witnesses see actual bodies and evidence through the real set',async()=>{
 let issues=[];const benches=await Promise.all([0,1,2,3].map(bench));
 const pts=[[0,0,'asya'],[0,4.9,'asya'],[0,8,'adultb'],[1,.4,'asya'],[1,8.35,'asya'],[2,4.2,'older'],[2,16,'p09_mic_a'],[2,22,'rim'],[3,4.4,'older'],[3,14,'screen'],[3,18,'screen']];
 for(const [i,t,n]of pts){const w=benches[i];w.pose(t,true);let q,allowed;
  if(w.actors[n]){q=w.actors[n].bones.head.getWorldPosition(new T.Vector3());allowed=[n];}
  else if(n==='screen'){q=stage.B(.84,.669,.980);allowed=['last_post_image','last_post_receiver'];}
  else if(n==='rim'){q=stage.B(-3.98,-1.46,.86);allowed=['p09_rain','p09_ripple','print_rain_cart'];}
  else {q=w.backdrop.getObjectByName(n).localToWorld(stage.B(0,0,.04));allowed=[n,'denis'];}
  try {w.target(q,n+' '+i+' '+t,allowed);}catch(e){issues.push(e.message.split('\n')[0]);}
 }
 assert.deepEqual(issues,[]);
});
