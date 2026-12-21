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
const units=json('art/units/E06.json').shots,raw=['P01','P02'].map(key=>json(units['E06.S02.'+key].clip));
const specs=['P01','P02'].map(key=>units['E06.S02.'+key]);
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
const allRoles=['denis','vera','worker','adultb','adulta','older','archivist','porterc','porterd','asya','anton'];
async function bench(i){
 const s=specs[i],backdrop=(await load(s.model)).clone(true),scene=new T.Scene(),camera=new T.PerspectiveCamera(42,16/9,.06,110);
 stage.attachDressing(backdrop,await load(s.dressing.model));scene.add(backdrop);
 const actors={};for(const r of s.cast)if(allRoles.includes(r.role)){
  const a=actors[r.role]=stage.actorFrom(await load(r.model),r.role,new T.Texture());stage.dressVisible(a,'command');scene.add(a.group);
 }
 const w={n:{},scenery:backdrop,actors};
 function pose(t,rays=false){
  for(const [role,a] of Object.entries(actors)){
   stage.perform(a,block(c[i],role,t,stage.footing,stage.still),{},t,t,s.setup,'R1');a.group.updateMatrixWorld(true);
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
   if(!visible(x))return false;
   for(let p=x.object;p;p=p.parent)if(allowed.includes(p.name)||allowed.some(name=>p===actors[name]?.mesh||p===actors[name]?.group))return false;
   return true;
  });
  assert.ok(!deepest,n+' occluded by '+deepest?.object?.name);
 }
 return {pose,actors,backdrop,camera,target};
}

test('independent R1 lenses continue exact preceding camera, cast and foot placements; private dressing does not cross the seats',()=>{
 assert.notDeepEqual(raw[0].camera,raw[1].camera);assert.deepEqual(raw[0].actors,raw[1].actors);
 for(let i=0;i<2;i++){
  const prev=json(units['E06.S01.P0'+(5+i)].clip);assert.equal(c[i].duration,18);assert.equal(c[i].clock,'shot');
  assert.deepEqual(raw[i].camera[0],[0,...prev.camera.at(-1).slice(1)]);
  for(const [who,a] of Object.entries(prev.actors)){
   const current=raw[i].actors[who];assert.ok(current);
   for(const k of ['l','r'])assert.deepEqual(current.feet[k][0],[0,...a.feet[k].at(-1).slice(1)]);
   approach(current.root[0][1],a.root.at(-1)[1],.000001,who+' x');approach(current.root[0][2],a.root.at(-1)[2],.000001,who+' y');
  }
  const doc=meta(specs[i].dressing.model),nodes=doc.nodes.map(x=>x.name),imgs=(doc.images||[]).map(x=>x.name);
  assert.equal(nodes.includes('d_call_card'),i===0);assert.equal(nodes.includes('v_private_return'),i===1);assert.equal(imgs.includes('d_yard_plan'),i===0);
  assert.equal(nodes.filter(x=>x==='relief_transfer_seat').length,1);
 }
});

test('one continuous intact chair covers the dry route and four wheel centers stay on its geometry; shared props coincide',()=>{
 let distance=0,last=null;for(let t=0;t<=18;t+=.125){
  const a=pos(c[0],'relief_transfer_seat',t),b=pos(c[1],'relief_transfer_seat',t);assert.deepEqual(a,b);
  if(last){distance+=Math.hypot(a[0]-last[0],a[1]-last[1]);assert.ok(Math.abs(a[5]-last[5])<15,'chair flips during the turn');}
  last=a;
  for(const [suffix,arm,r] of [['fl',.265,.079],['fr',-.265,.079],['rl',.265,.115],['rr',-.265,.115]]){
   const wt=pos(c[0],'relief_transfer_'+suffix,t);approach(wt[2],r,.000001,'wheel touches actual pavement');
   approach(Math.hypot(wt[0]-a[0],wt[1]-a[1]),Math.hypot(arm,suffix[0]==='f'?.276:.235),.003,'axle follows same chair');
   approach(wt[3],-distance/r*180/Math.PI,4,'wheel rotates with path');
  }
 }
 assert.ok(distance>3.1&&distance<3.6);assert.ok(last[1]>5.75&&last[1]<6.15);
 for(const id of ['shelter_folded_platform','board_axle_f','board_axle_r']){
  const a=pos(c[0],id,0);assert.deepEqual(pos(c[0],id,18),a);
 }
});

test('real actor rig: both hands reach the actual handles and the occupant keeps soles on the seat pads',async()=>{
 for(let i=0;i<2;i++){
  const w=await bench(i);
  for(const t of [6.24,6.85,8.95,10.94,12.25,14.4,15.78,16.53]){
   w.pose(t);
   const carrier=w.actors.worker,passenger=w.actors.adultb;
   for(const [s,j] of [['l',1],['r',-1]]){
    const pin=w.backdrop.getObjectByName('relief_transfer_seat');
    const onHandle=pin.localToWorld(stage.B(j*.265,.308,.952));
    const hand=carrier.bones['hand_'+s].getWorldPosition(new T.Vector3()).lerp(carrier.bones['middle_01_'+s].getWorldPosition(new T.Vector3()),.68);
    assert.ok(onHandle.distanceTo(hand)<.090,'handle lost '+i+' '+t+' '+s+' '+onHandle.distanceTo(hand));
    const planted=pin.localToWorld(stage.B(j*.126,-.292,.213));
    const sole=passenger.bones['foot_'+s].getWorldPosition(new T.Vector3());
    assert.ok(planted.distanceTo(sole)<.065,'footplate lost '+i+' '+t+' '+s+' '+planted.distanceTo(sole));
   }
  }
 }
});

test('opening tracks are actually in the two different objectives with chair visible from each lens',async()=>{
 for(const [i,t] of [[0,8.95],[0,11.65],[1,8.15],[1,13.55]]){
  const w=await bench(i);w.pose(t,true);
  const pin=w.backdrop.getObjectByName('relief_transfer_seat'),facing=.266;
  const point=pin.localToWorld(stage.B(facing,-.117,.701));
  w.target(point,'lens '+i+' at '+t,['relief_transfer_seat','adultb']);
 }
});

