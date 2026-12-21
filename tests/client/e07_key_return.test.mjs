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
const units=json('art/units/E07.json').shots,raw=['P01','P02'].map(key=>json(units['E07.S05.'+key].clip));
const specs=['P01','P02'].map(key=>units['E07.S05.'+key]);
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
const allRoles=['denis','vera','gleb','porterc','porterb'];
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

test('both 16s cameras start on exact M3 footage with the original equipment and carried supports',()=>{
 for(let i=0;i<2;i++){const prev=json('assets/visual/clips/e07_receipt_p0'+(7+i)+'.json');assert.deepEqual(raw[i].camera[0],[0,...prev.camera.at(-1).slice(1)]);assert.equal(c[i].duration,16);
  for(const [role,z]of Object.entries(prev.actors)){assert.deepEqual(raw[i].actors[role].root[0],[0,...z.root.at(-1).slice(1)]);for(const h of ['l','r'])assert.deepEqual(raw[i].actors[role].feet[h][0],[0,...z.feet[h].at(-1).slice(1)]);}
  const gl=meta(specs[i].dressing.model);for(const id of ['receipt_counter','receipt_sheet','owner_key_d','owner_key_v','civic_fob_d','civic_fob_v','wet_service_sign'])assert.equal(gl.nodes.filter(x=>x.name===id).length,1);
 }
 assert.deepEqual(raw[0].actors,raw[1].actors);assert.notDeepEqual(raw[0].camera,raw[1].camera);
});
test('actual palms: load overlap on correct key with no handoff gap; only municipal fobs stay with heroes; sign leaves stand after grip',async()=>{
 const w=await bench(0),deltas={},count={};let min=Infinity,near=null;
 function grip(r,h,world,label){const a=w.actors[r],actual=a.bones['hand_'+h].getWorldPosition(new T.Vector3()).lerp(a.bones['middle_01_'+h].getWorldPosition(new T.Vector3()),.68),d=actual.distanceTo(world);deltas[label]=Math.max(deltas[label]||0,d);count[label]=(count[label]||0)+1;}
 for(let j=0;j<=128;j++){const t=j/8;w.pose(t);
  for(const[who,driver,h,dh,id,sg]of[['denis','gleb','r','l','d',-1],['vera','porterc','l','r','v',1]]){
   const key=w.backdrop.getObjectByName('owner_key_'+id),hero=c[0].actors.get(who),recipient=c[0].actors.get(driver);if(t>=7.2&&t<=10.7)grip(who,h,key.localToWorld(stage.B(-.052,0,.007)),who);
   if(t>=10.15)grip(driver,dh,key.localToWorld(stage.B(.052,0,.012)),driver);
   if(t>=7.2)assert.ok(Math.max(sample(hero.hands[h].keys,t)[3],sample(recipient.hands[dh].keys,t)[3])>.99);
   const p=pos(c[0],'civic_fob_'+id,t),m=block(c[0],who,t,stage.footing,stage.still,{});assert.ok(Math.hypot(p[0]-m.pos.x,p[1]+m.pos.z)<.265,'belt tag left waist '+who);
  }
  if(t>11.35)for(const[h,sg]of[['l',1],['r',-1]])grip('porterb',h,w.backdrop.getObjectByName('wet_service_sign').localToWorld(stage.B(sg*.206,.023,.068)),'sign'+h);
  let xyz=[];for(const [r,a]of c[0].actors){const st=block(c[0],r,t,stage.footing,stage.still),x=st.pos.x,y=-st.pos.z;
   if(['denis','vera'].includes(r)&&y>10.13&&y<10.78)assert.ok(Math.abs(x+2.75)>.60,'hero intersects previous desk '+r+' '+x);
   for(const [other,xx,yy]of xyz){let d=Math.hypot(x-xx,y-yy);if(d<min){min=d;near=[r,other,t]}}xyz.push([r,x,y]);
  }
 }
 console.log('palm target maxima',deltas,'sampled grips',count,'nearest pair',min,near);assert.ok(min>.41);for(const [n,v]of Object.entries(deltas))assert.ok(v<.002,n+' '+v);
});
test('both physical lenses show their own transfer and the wet sign; no observer stands inside the handoff',async()=>{
 for(let i=0;i<2;i++){const w=await bench(i);for(const t of [9.6,10.6,15.2]){
  w.pose(t,true);const key=i?'owner_key_v':'owner_key_d',owner=i?'vera':'denis',driver=i?'porterc':'gleb',sign=w.backdrop.getObjectByName('wet_service_sign');
  if(t<12)w.target(w.backdrop.getObjectByName(key).localToWorld(stage.B(.009,0,.012)),'marked key '+i+' '+t,[key,owner,driver]);
  else w.target(sign.localToWorld(stage.B(0,-.018,.06)),'drying sign '+i,[sign.name]);
 }}
});
