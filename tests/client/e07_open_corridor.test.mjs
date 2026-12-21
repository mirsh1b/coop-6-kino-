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
const units=json('art/units/E07.json').shots,raw=['P07','P08'].map(key=>json(units['E07.S05.'+key].clip));
const specs=['P07','P08'].map(key=>units['E07.S05.'+key]);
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
const allRoles=['denis','vera','asya','adulta'];
async function bench(i){
 const s=specs[i],backdrop=(await load(s.model)).clone(true),scene=new T.Scene(),camera=new T.PerspectiveCamera(42,16/9,.06,110);
 stage.attachDressing(backdrop,await load(s.dressing.model));scene.add(backdrop);
 const actors={};for(const r of s.cast)if(allRoles.includes(r.role)){
  const a=actors[r.role]=stage.actorFrom(await load(r.model),r.role,new T.Texture());stage.dressVisible(a,'command');scene.add(a.group);
 }
 const w={n:{},scenery:backdrop,actors};
 function pose(t,rays=false){
  for(const [role,a] of Object.entries(actors)){
   stage.perform(a,block(c[i],role,t,stage.footing,stage.still),{},t,t,s.setup,'R3');a.group.updateMatrixWorld(true);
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

test('canonical healthy branch has no injury props; terminal camera/physical lamp/attendant match released insert while the aircraft remains hidden',async()=>{
 for(let i=0;i<2;i++){
  const air=json('assets/visual/clips/e07_s05_p'+(9+i).toString().padStart(2,'0')+'_transit.json');assert.deepEqual(raw[i].camera.at(-1),[14,...air.camera[0].slice(1)]);assert.equal(c[i].duration,14);
  for(const[name,z]of Object.entries(air.props))for(const[k,v]of Object.entries(z))assert.deepEqual(raw[i].props[name][k].at(-1),[14,...v[0].slice(1)]);
  assert.deepEqual(raw[i].actors.adulta.root.at(-1),[14,...air.actors.adulta.root[0].slice(1)]);assert.deepEqual(raw[i].props.far_airliner.visible,[[0,0],[14,0]]);
  const w=await bench(i);w.pose(14,true);const fr=new T.Frustum().setFromProjectionMatrix(new T.Matrix4().multiplyMatrices(w.camera.projectionMatrix,w.camera.matrixWorldInverse));
  for(const name of ['ward_threshold_built','ward_cart','freed_ward_camera','ward_wheel_ne'])assert.ok(!fr.intersectsBox(new T.Box3().setFromObject(w.backdrop.getObjectByName(name))),'would pop at the edit '+i+' '+name);
 }
 assert.deepEqual(raw[0].actors,raw[1].actors);assert.deepEqual(raw[0].props,raw[1].props);assert.ok(!Object.keys(raw[0].props).some(x=>/wound|splint/.test(x)));
});
test('actor palms actually meet the cart, then the release clip; camera custody overlaps before the giver lets go, with no passage through the cart',async()=>{
 const w=await bench(0),reaches={},count={};let spacing=Infinity;const p=c[0];
 function check(r,h,pt,n){let a=w.actors[r],actual=a.bones['hand_'+h].getWorldPosition(new T.Vector3()).lerp(a.bones['middle_01_'+h].getWorldPosition(new T.Vector3()),.68);let delta=actual.distanceTo(pt);if(!(n in reaches)||reaches[n]<delta)reaches[n]=delta;count[n]=(count[n]||0)+1;}
 for(let k=0;k<=112;k++){let t=k/8;w.pose(t);const cart=w.backdrop.getObjectByName('ward_cart'),obj=w.backdrop.getObjectByName('freed_ward_camera');
  if(t<=5.7){check('denis','r',cart.localToWorld(stage.B(-.235,-.317,1.056)),'cartD');check('vera','l',cart.localToWorld(stage.B(.285,.317,1.056)),'cartV');}
  if(t<=8.85)check('asya','r',obj.localToWorld(stage.B(-.041,.007,.021)),'camGiver');if(t>=8.35)check('vera','r',obj.localToWorld(stage.B(.041,-.010,-.019)),'camReceiver');
  assert.ok(Math.max(sample(p.actors.get('asya').hands.r.keys,t)[3],sample(p.actors.get('vera').hands.r.keys,t)[3])>.99);
  let xyz=[];for(const [r,a]of p.actors){let pt=block(p,r,t,stage.footing,stage.still,{}).pos;for(let [o,v]of xyz)spacing=Math.min(spacing,pt.distanceTo(v));xyz.push([r,pt]);
   if(r!=='adulta'){const [x,y]=pos(p,'ward_cart',t);const d=Math.hypot(Math.max(0,Math.abs(pt.x-x)-.52),Math.max(0,Math.abs(-pt.z-y)-.298));assert.ok(d>.20,'body enters cart '+r+' '+t+' '+d);}
  }
 }
 console.log('healthy route grips',count,'residuals',reaches,'minimum separation',spacing);assert.ok(spacing>.40);for(const[n,v]of Object.entries(reaches))assert.ok(v<.025,n+' '+v);
});
test('the lenses resolve the cart, open corridor return and handoff, before they take the established native positions',async()=>{
 for(let i=0;i<2;i++){let w=await bench(i);for(let t of [2.4,8.63,13.99]){w.pose(t,true);
  if(t<4)w.target(w.backdrop.getObjectByName('ward_cart').localToWorld(stage.B(i?.285:-.235,i?.317:-.317,1.056)),'rescue cart '+i,['ward_cart',i?'vera':'denis']);
  else if(t<10)w.target(w.backdrop.getObjectByName('freed_ward_camera').localToWorld(stage.B(0,-.025,.023)),'returned device '+i,['freed_ward_camera','asya','vera']);
  else w.target(stage.B(i?.02:.25,3.55,2.1),'terminal light '+i,[]);
 }}
});
