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
const units=json('art/units/E09.json').shots,raw=['P01','P02','P03','P04','P05','P06'].map(key=>json(units['E09.S02D.'+key].clip));
const specs=['P01','P02','P03','P04','P05','P06'].map(key=>units['E09.S02D.'+key]);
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
const allRoles=['denis','vera','lida','asya','older','adultb','adulta','archivist'];
async function bench(i){
 const s=specs[i],backdrop=(await load(s.model)).clone(true),scene=new T.Scene(),camera=new T.PerspectiveCamera(42,16/9,.06,110);
 stage.attachDressing(backdrop,await load(s.dressing.model));scene.add(backdrop);
 const actors={};for(const r of s.cast)if(allRoles.includes(r.role)){
  const a=actors[r.role]=stage.actorFrom(await load(r.model),r.role,new T.Texture());stage.dressVisible(a,'command');scene.add(a.group);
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

test('the 47s ordinary A route is six continuous private plans in one real space, not another branch',()=>{
 for(let i=0;i<6;i++){
  const local=i%2,prev=i<2?json('assets/visual/clips/e09_print_'+(local?'vera_06':'denis_05')+'.json'):raw[i-2];
  assert.deepEqual(raw[i].camera[0],[0,...prev.camera.at(-1).slice(1)]);assert.equal(c[i].duration,[15,15,17,17,15,15][i]);
  for(const[r,ac]of Object.entries(prev.actors)){assert.deepEqual(raw[i].actors[r].root[0],[0,...ac.root.at(-1).slice(1)]);for(const h of ['l','r'])assert.deepEqual(raw[i].actors[r].feet[h][0],[0,...ac.feet[h].at(-1).slice(1)]);}
  const gl=meta(specs[i].dressing.model);assert.equal(gl.nodes.some(x=>x.name==='print_source_mount'),Boolean(local));assert.equal(gl.nodes.some(x=>x.name==='p09_paper'),Boolean(local));assert.equal(gl.nodes.some(x=>x.name==='p09_gauge'),!local);
  if(local){assert.ok(specs[i].portraits.every(x=>x.visibility==='vera'));}else assert.ok(!specs[i].portraits);
 }
});
test('hands meet physical folio/note/supports on each clip; body centres stay apart, and seated adult remains on the same seat',async()=>{
 const worst={},numb={};let spacing=Infinity,closest=null;
 for(const i of [0,2,4]){const w=await bench(i);
  for(let k=0;k<=c[i].duration*4;k++){const t=k*.25;w.pose(t);
   for(const [role,h,id,off]of[['archivist','l','transfer_folio',[-.10,-.045,.01]],['older','r','folded_pavel_note',[-.031,-.018,.012]],['vera','l','receipt_book',[-.06,.06,.016]]]){
    let v=sample(c[i].actors.get(role).hands[h].keys,t);if(v[3]<.997)continue;
    let a=w.actors[role],gt=w.backdrop.getObjectByName(id).localToWorld(stage.B(...(off||[0,0,.005])));let palm=a.bones['hand_'+h].getWorldPosition(new T.Vector3()).lerp(a.bones['middle_01_'+h].getWorldPosition(new T.Vector3()),.68);
    const d=palm.distanceTo(gt);worst[role]=Math.max(worst[role]||0,d);numb[role]=(numb[role]||0)+1;
   }
   let pts=[];for(const [r,a]of c[i].actors){const st=block(c[i],r,t,stage.footing,stage.still,{});for(const [other,p]of pts){let d=st.pos.distanceTo(p);if(d<spacing){spacing=d;closest=[r,other,i,t];}}pts.push([r,st.pos]);}
  }
 }
 console.log('contacts',numb,worst,'min separation',spacing,closest);
 assert.ok(spacing>.405,JSON.stringify(closest));for(const[r,v]of Object.entries(worst))assert.ok(v<.018, r+' '+v);
});
test('actual scene rays: witness/clock at the outside post, older speaker and seated adult inside; real terminal objectives from both views',async()=>{
 const pts=[[0,11.50,'adultb'],[0,14.4,'older'],[1,6.0,'transfer_folio'],[1,10.05,'clock'],[2,5.0,'note'],[2,12.5,'adultb'],[3,9.7,'clock'],[3,3.8,'screen'],[4,14.95,'adultb'],[5,5.5,'screen'],[5,14.94,'book']];
 for(const [i,t,n] of pts){let w=await bench(i);w.pose(t,true);let q,allowed=[];
  if(n==='older'||n==='adultb'){q=w.actors[n].bones.head.getWorldPosition(new T.Vector3());allowed=[n];}
  if(n==='clock'){q=stage.B(5.17,-1.119,2.14);allowed=['print_wall_clock'];}
  if(n==='screen'){q=stage.B(4.43,-.315,1.068);allowed=['print_source_mount'];}
  if(n==='note'){q=w.backdrop.getObjectByName('folded_pavel_note').localToWorld(stage.B(0,0,.005));allowed=['folded_pavel_note','older'];}
  if(n==='book'){q=w.backdrop.getObjectByName('receipt_book').localToWorld(stage.B(0,0,.016));allowed=['receipt_book'];}
  if(n==='transfer_folio'){q=w.backdrop.getObjectByName(n).localToWorld(stage.B(0,0,.017));allowed=[n,'archivist'];}
  w.target(q,n+' '+i+' '+t,allowed);
 }
});
