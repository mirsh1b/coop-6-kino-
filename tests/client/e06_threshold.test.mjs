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
const units=json('art/units/E06.json').shots,raw=['P07','P08'].map(key=>json(units['E06.S04.'+key].clip));
const specs=['P07','P08'].map(key=>units['E06.S04.'+key]);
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
const allRoles=['denis','vera','gleb','marina','older','archivist','worker','portera'];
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

test('no physical jump at 23s, two different private fixtures, and wet mat waits for the rear wheels',()=>{
 assert.deepEqual(raw[0].actors,raw[1].actors);for(let i=0;i<2;i++){
  const prev=json(units['E06.S04.P0'+(5+i)].clip);assert.deepEqual(raw[i].camera[0],[0,...prev.camera.at(-1).slice(1)]);assert.equal(c[i].duration,10);
  for(const [role,a]of Object.entries(prev.actors)){assert.deepEqual(raw[i].actors[role].root[0],[0,...a.root.at(-1).slice(1)]);for(const h of ['l','r'])assert.deepEqual(raw[i].actors[role].feet[h][0],[0,...a.feet[h].at(-1).slice(1)]);}
  const glb=meta(specs[i].dressing.model);assert.equal(glb.nodes.some(x=>x.name==='d_timeface'),i===0);assert.equal(glb.nodes.some(x=>x.name==='v_batt_lamp'),i===1);
 }
 const clip=c[0];for(let j=0;j<=100;j++){let t=j/10;if(t<=7.35)assert.deepEqual(pos(clip,'wet_pad_tip_4',t),pos(clip,'wet_pad_tip_4',0));else assert.ok(pos(clip,'litter_w_11',t)[1]<5.55,'rear wheel on rug');}approach(pos(clip,'wet_pad_tip_4',10)[4],0,1e-6,'settled curled corner');
});
test('real motion: new grips support the four stretcher handles, door, and two individually picked-up cameras',async()=>{
 const w=await bench(0),reaches={};let spacing=Infinity;const worst={};
 function check(r,s,pt,id){const a=w.actors[r];const p=a.bones['hand_'+s].getWorldPosition(new T.Vector3()).lerp(a.bones['middle_01_'+s].getWorldPosition(new T.Vector3()),.68);let d=p.distanceTo(pt);if(!(id in worst)||worst[id]<d)worst[id]=d;reaches[id]=(reaches[id]||0)+1;}
 for(let k=0;k<=80;k++){const t=k/8;w.pose(t);const d=w.backdrop.getObjectByName('transfer_litter');
  for(const[r,sg]of[['worker',-1],['portera',1]])for(const[h,g]of[['l',1],['r',-1]])check(r,h,d.localToWorld(stage.B(g*.245,sg*.691,.783)),r+h);
  for(const[id,h,x,start]of[['dock_cam_1','l',-.030,6.9],['dock_cam_2','r',.030,7.8]])if(t>=start)check('vera',h,w.backdrop.getObjectByName(id).localToWorld(stage.B(x,-.009,-.005)),id);
  if(t>5.55&&t<=9.4)check('gleb','l',w.backdrop.getObjectByName('shelter_inner_leaf').localToWorld(stage.B(.57,-.085,.994)),'leaf');
  let pts=[];for(const[r,a]of c[0].actors){let pt=block(c[0],r,t,stage.footing,stage.still).pos;for(const[p,px]of pts){let amt=px.distanceTo(pt);spacing=Math.min(spacing,amt);if(amt<.39)console.log('cross',p,r,t,amt);}pts.push([r,pt]);}
 }
 console.log('contact residuals',worst,'minimum centre distance',spacing);for(const[id,err]of Object.entries(worst))assert.ok(err<.002,id+' '+err);assert.ok(spacing>.39);
});
test('the actual lenses resolve rescue motion, then a different near-field focal mark from each seat',async()=>{
 for(const i of [0,1]){const w=await bench(i);for(const t of [3.45,5.25,9.81]){w.pose(t,true);
  if(t<6&&!(i&&t>5)){const d=w.backdrop.getObjectByName('transfer_litter');w.target(d.localToWorld(stage.B(i?.245:-.10,t<4?(i?-.48:-.29):.22,.772)),'stretcher '+i+' '+t,['transfer_litter']);}
  else if(i&&t<6)w.target(w.backdrop.getObjectByName('dock_cam_1').localToWorld(stage.B(0,-.029,.024)),'first rack camera',['dock_cam_1']);
  else w.target(i?stage.B(1.38,5.535,.88):stage.B(1.013,5.537,.813),'private signal '+i,i?['v_batt_lamp']:['d_timeface']);
 }}
});
