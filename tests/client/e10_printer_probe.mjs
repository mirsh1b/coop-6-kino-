import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as T from '../../assets/visual/vendor/three.mjs';
import {GLTFLoader} from '../../assets/visual/vendor/gltf.mjs';
import {readClip,sample,frameCamera,applyProps,block} from '../../assets/visual/motion.mjs';

const root=new URL('../../',import.meta.url),visual=new URL('assets/visual/',root);
const read=p=>fs.readFileSync(new URL(p,root)),json=p=>JSON.parse(read(p));
const src=read('assets/visual/stage.mjs').toString().replace(/(['"])\.\//g,'$1'+visual.href)
 +'\nexport {curve,footing,still,actorFrom,perform,B,dressVisible,cameraFor,paperAndProps,sheetFrame};';
const stage=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'));
const specs=[json('art/catalog.json').shots['E10.PR.MA']],raw=[json(specs[0].clip)];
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
 stage.attachDressing(backdrop,await load(s.dressing.model));scene.add(backdrop);
 const actors={};for(const r of s.cast)if(allRoles.includes(r.role)){
  const a=actors[r.role]=stage.actorFrom(await load(r.model),r.role,new T.Texture());stage.dressVisible(a,'elite');scene.add(a.group);
 }
 const vp=backdrop.getObjectByName('sheet'),w={n:{sheet:{o:vp,p:vp.position.clone(),q:vp.quaternion.clone()}},scenery:backdrop,actors,paper:new T.Mesh(new T.PlaneGeometry(.2,.3))};
 function pose(t,rays=false){
  for(const [role,a] of Object.entries(actors)){
   stage.perform(a,block(c[i],role,t,stage.footing,stage.still),{},t,t,s.setup,'ID');a.group.updateMatrixWorld(true);
   if(rays)a.mesh.traverse(o=>{if(o.isSkinnedMesh){o.skeleton.update();o.computeBoundingSphere();if(o.boundingBox)o.computeBoundingBox();}});
  }
  stage.paperAndProps(w,s,t,t);applyProps(w,c[i],t,T,stage.B);scene.updateMatrixWorld(true);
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
 return {pose,actors,backdrop,camera,target,w};
}

const b=await bench(0);b.pose(0,true);
const cam=b.camera.position.clone(),tris=[],ray=new T.Ray(),hit=new T.Vector3(),aabb=(x)=>new T.Box3().setFromPoints(x);
b.backdrop.traverse(m=>{if(!m.isMesh)return;for(let n=m;n;n=n.parent)if(!n.visible||['sheet','final_form_ink'].includes(n.name))return;
 const geo=m.geometry,arr=geo.getAttribute('position'),idx=geo.index,vecs=Array.from({length:arr.count},(_,i)=>new T.Vector3().fromBufferAttribute(arr,i).applyMatrix4(m.matrixWorld));
 for(let k=0;k<(idx?.count||arr.count);k+=3){let vs=[0,1,2].map(j=>vecs[idx?idx.getX(k+j):k+j]);let box=aabb(vs);if(box.max.x<cam.x||box.min.x>-.9||box.min.y>1.55||box.max.y<.85||box.max.z<-1.30||box.min.z>cam.z)continue;tris.push([vs,box,m.material.side]);}});
function tree(t){const box=new T.Box3();for(const q of t)box.union(q[1]);if(t.length<=12)return {box,t};let sz=box.getSize(new T.Vector3()),axis=sz.x>sz.z&&sz.x>sz.y?'x':sz.y>sz.z?'y':'z';
 t.sort((a,b)=>(a[1].min[axis]+a[1].max[axis])-(b[1].min[axis]+b[1].max[axis]));let i=t.length>>1;return{box,k:[tree(t.slice(0,i)),tree(t.slice(i))]};}
const geom=tree(tris);function blocked(node,max){if(!ray.intersectsBox(node.box))return false;if(node.k)return node.k.some(x=>blocked(x,max));return node.t.some(([[a,b,c],bb,side])=>{
 if(!ray.intersectsBox(bb))return false;let p=side===T.BackSide?ray.intersectTriangle(c,b,a,true,hit):ray.intersectTriangle(a,b,c,side!==T.DoubleSide,hit);return p&&p.distanceTo(cam)<max;});}
const qs=[];for(let x=0;x<9;x++)for(let y=0;y<9;y++)qs.push(stage.B(-.11+.0275*x,-.141+.03525*y,.00165));
const leaf=b.backdrop.getObjectByName('sheet');let seen=false,surfaces=[],first=0;
for(let k=0;k<=20*30;k++){let t=k/30;b.pose(t);const ok=[];for(const z of qs){const q=leaf.localToWorld(z.clone()),d=q.clone().sub(cam);ray.set(cam,d.clone().normalize());if(!blocked(geom,d.length()-.001))ok.push(q);}
 if(ok.length&&!seen){b.pose(t,true);for(const q of ok)try{b.target(q,'early',['sheet','final_form_ink']);seen=true;first=t;console.log('first',t,'xyz',q.toArray(),'grid',ok.length);break;}catch{}}
 if(k%30===0)surfaces.push([t,ok.length]);}
console.log('fixed scenery + original printer',surfaces);
for(const t of [first,10,11.38,15,19.7]){b.pose(t,true);let v=0;for(const i of [0,4,8,18,22,26,36,40,44,54,58,62,72,76,80])try{b.target(leaf.localToWorld(qs[i].clone()),'verify',['sheet','final_form_ink']);v++;}catch{};console.log('15 probes including the two real bodies',t,v);}
