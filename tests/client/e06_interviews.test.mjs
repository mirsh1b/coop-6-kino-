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
const units=json('art/units/E06.json').shots,raw=['P09','P10'].map(key=>json(units['E06.S04.'+key].clip));
const specs=['P09','P10'].map(key=>units['E06.S04.'+key]);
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
const allRoles=['denis','vera','inspector'];
async function bench(i){
 const s=specs[i],backdrop=(await load(s.model)).clone(true),scene=new T.Scene(),camera=new T.PerspectiveCamera(42,16/9,.06,110);
 if(s.dressing)stage.attachDressing(backdrop,await load(s.dressing.model));scene.add(backdrop);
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

test('two actual private rooms have a single physical inspector and one runtime-mountable screen each',async()=>{
 for(let i=0;i<2;i++){
  const w=await bench(i),screen=w.backdrop.getObjectByName('inquiry_private_display');assert.ok(screen.isMesh&&!Array.isArray(screen.material));assert.equal(w.actors.inspector!==undefined,i===0);
  assert.deepEqual(raw[i].camera.at(-1),[16,i?.025:0,-.29,i?1.50:1.52,-.08,.03,.795,24]);
  assert.ok(w.backdrop.getObjectByName('interview_unsigned_form'));assert.deepEqual(specs[i].portraits.map(x=>x.visibility),i?['vera']:['denis','denis']);
  const names=meta(specs[i].model).nodes.map(n=>n.name);assert.ok(names.every(n=>!/stop|continue|mark_reply/.test(n)));
  if(i===0){assert.deepEqual(specs[0].portraits.map(x=>x.when.eq),[['flag.order.06','stop'],['flag.order.06','continue']]);assert.ok(w.actors.inspector.mesh.getObjectByName('inquiry_spectacles'));assert.equal(c[0].actors.get('inspector').costume,'everyday');}
 }
});
test('runtime optics: screen, answering inspector/intercom, then the actual page; empty untouched space around the private sheet',async()=>{
 for(let i=0;i<2;i++){const w=await bench(i);
  for(const [t,p,allowed] of [[2.3,[.36,.40,.928],['inquiry_private_display']],[5,[.36,.40,.928],['inquiry_private_display']],[8,i?[.46,.40,.969]:null,i?['inquiry_private_display']:['inspector']],[15.9,[-.08,.030,.796],['interview_unsigned_form']]]){
   w.pose(t,true);w.target(p?stage.B(...p):w.actors.inspector.bones.head.getWorldPosition(new T.Vector3()),'private subject '+i+' '+t,allowed);
  }
  for(let k=0;k<=64;k++){w.pose(k*.25);if(w.actors.inspector){for(const s of ['l','r']){const palm=w.actors.inspector.bones['hand_'+s].getWorldPosition(new T.Vector3());assert.ok(-palm.z>.56,'interviewer touches the form');}}}
 }
});

test('final real palm hovers at the agreed near edge of the page, without writing or touching a partner',async()=>{
 for(const i of [0,1]){const w=await bench(i),r=i?'vera':'denis';w.pose(16,true);const a=w.actors[r],p=a.bones.hand_r.getWorldPosition(new T.Vector3()).lerp(a.bones.middle_01_r.getWorldPosition(new T.Vector3()),.68);
  const target=stage.B(.152,-.143,.824),residual=p.distanceTo(target);console.log('end palm residual mm',r,residual*1000);
  assert.ok(residual<.002,'near desk edge '+r+' '+residual); }
});
