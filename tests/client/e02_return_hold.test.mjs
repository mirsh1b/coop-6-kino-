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
const units=json('art/units/E02.json').shots,specs=['P03','P04'].map(key=>units['E02.S05.'+key]),raw=specs.map(s=>json(s.performances.R2.clip));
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
const allRoles=['denis','vera','worker','lida'];
async function bench(i){
 const s=specs[i],backdrop=(await load(s.model)).clone(true),scene=new T.Scene(),camera=new T.PerspectiveCamera(42,16/9,.06,110);
 stage.attachDressing(backdrop,await load(s.dressing.model));scene.add(backdrop);
 const actors={};for(const r of s.cast)if(allRoles.includes(r.role)){
  const a=actors[r.role]=stage.actorFrom(await load(r.model),r.role,new T.Texture());stage.dressVisible(a,'trainee');scene.add(a.group);
 }
 const w={n:{},scenery:backdrop,actors};
 function pose(t,rays=false){
  for(const [role,a] of Object.entries(actors)){
   stage.perform(a,block(c[i],role,t,stage.footing,stage.still),{},t,t,s.setup,'R2');a.group.updateMatrixWorld(true);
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

test('continuity at both lawful edges and isolated marks',()=>{
 for(let i=0;i<2;i++){
  const prev=json('assets/visual/clips/ce02s04rp0'+(i+1)+'.json'),nxt=json('assets/visual/clips/e02_carbon_p0'+(i+5)+'.json'),a=raw[i];
  for(const n of ['denis','vera'])for(const h of ['l','r']){
   assert.deepEqual(a.actors[n].feet[h][0],[0,...prev.actors[n].feet[h].at(-1).slice(1)]);
   assert.deepEqual(a.actors[n].feet[h].at(-1),[19,...nxt.actors[n].feet[h][0].slice(1)]);
  }
  assert.equal(Boolean(a.props.sq_display),i===1);assert.equal(Boolean(a.props.decision_drops),i===0);
  assert.notEqual(raw[0].camera[0][1],raw[1].camera[0][1]);
  assert.ok(!a.props.s05_carbon);assert.equal(c[i].duration,19);
 }
});
test('original actual flap grip leads into unchanged room, closed rear, private stock stays on the right geometry',async()=>{
 const b=await bench(1);b.pose(0);const door=b.backdrop.getObjectByName('decision_leftdoor'),seed=sample(c[1].actors.get('vera').hands.l.keys,0),seedLocal=door.worldToLocal(stage.B(...seed));
 let worst={},counts={},closest=Infinity;for(let k=0;k<=19*8;k++){
  const t=k/8;b.pose(t);const v=b.actors.vera;closest=Math.min(closest,v.group.position.distanceTo(b.actors.denis.group.position));
  for(const [id,h,obj,off]of [['front','l','decision_leftdoor',null],['marker','r','s05_marker',[0,0,0]],['form','r','room_docket',[-.081,-.041,-.002]],['formLater','l','room_docket',[.077,-.064,-.004]]]){
   if(id==='front'&&t>8||id==='marker'&&t<15.2||id==='form'&&t>11||id==='formLater'&&t<11.5)continue;const key=sample(c[1].actors.get('vera').hands[h].keys,t);if(key[3]<.99)continue;
   const o=b.backdrop.getObjectByName(obj);const goal=o.localToWorld(off?stage.B(...off):seedLocal.clone()),p=v.bones['hand_'+h].getWorldPosition(new T.Vector3()).lerp(v.bones['middle_01_'+h].getWorldPosition(new T.Vector3()),.68);
   const d=p.distanceTo(goal);if(d>(worst[id]?.[0]||0))worst[id]=[d,t];counts[id]=(counts[id]||0)+1;
  }
 }
 console.log('contacts',counts,worst,'body clearance',closest);assert.ok(closest>.390);for(const n of ['front','marker','form','formLater'])assert.ok(counts[n]>8&&worst[n][0]<.055,n+' '+worst[n]);
});
test('lawful geometric lens samples: different local observations, one shared departure',async()=>{
 const b=[await bench(0),await bench(1)],bad=[];
 for(const [i,t,n,x,y,z]of [[0,1.55,'decision_note',0,-.015,.007],[0,2.65,'decision_note',0,-.015,.020],[0,17.4,null,2.65,4.59,1.2],[1,1.5,'street_bus',.1,.94,1.55],[1,9.7,'arrival_car',0,-.8,1.12],[1,12.25,'arrival_car',0,-.8,1.12],[1,17.18,'s05_marker',0,0,0],[1,18.75,'vera',0,0,0]]){
  const w=b[i];w.pose(t,true);let q,allowed;
  if(w.actors[n]){q=w.actors[n].bones.head.getWorldPosition(new T.Vector3());allowed=[n];}else if(n){q=w.backdrop.getObjectByName(n).localToWorld(stage.B(x,y,z));allowed=[n];if(n==='decision_note')allowed.push('denis');if(n==='s05_marker')allowed.push('vera');if(n==='arrival_car')for(const s of ['decision_leftdoor','s05_rear_left','s05_rear_right','decision_pane','arrival_cabin'])allowed.push(s);}else{q=stage.B(x,y,z);allowed=['room_clipboard','room_checkdesk','room_counter'];}
  try {w.target(q,n+' '+i+' '+t,allowed);}catch(e){bad.push(e.message.split('\n')[0]);}
 }
 assert.deepEqual(bad,[]);
});
