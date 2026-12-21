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
   stage.perform(a,block(c[i],role,t,stage.footing,stage.still),{},t,t,s.setup,'MA');a.group.updateMatrixWorld(true);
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

test('same canonical set, lens, lens axis, physical paper feed/pause; zero duplicate synthetic leaves',async()=>{
 const src=json('art/catalog.json').shots['E01.S01.P01'];assert.equal(src.model,specs[0].model);const set=await bench(0),ep01c=set.camera.clone(),leaf=set.backdrop.getObjectByName('sheet'),orig=leaf.position.clone();
 stage.cameraFor(ep01c,set.w,{...src,role:'denis'},0,0);ep01c.updateMatrixWorld(true);const printed=set.backdrop.getObjectByName('final_form_ink');let past;
 for(const t of [0,.28,.32,1.4,3.8,4.35,6.6,7.6,8.2,12.0,20]){
  set.pose(t);assert.ok(!set.w.paper.visible&&leaf.visible&&printed.visible);assert.ok(set.camera.position.equals(ep01c.position));assert.ok(set.camera.quaternion.angleTo(ep01c.quaternion)<1e-6);assert.ok(Math.abs(set.camera.fov-ep01c.fov)<1.e-8);
  if(t<=7.6){const em=stage.sheetFrame(t).origin;assert.ok(leaf.getWorldPosition(new T.Vector3()).distanceTo(em)<.00025,'E01 feed at '+t);}
  if(t===4.35)past=leaf.position.clone();if(t===7.6)assert.ok(leaf.position.distanceTo(past)<1e-7);
  const a=leaf.localToWorld(stage.B(-.05,-.068,.00165));const yaw=138*Math.PI/180,x=-.05*Math.cos(yaw)+.068*Math.sin(yaw),y=-.05*Math.sin(yaw)-.068*Math.cos(yaw);const b=printed.localToWorld(stage.B(x,y,.00165));assert.ok(a.distanceTo(b)<1e-6,'ink stays on the original sheet at '+t);
 }
 const control=await bench(0),d={...src,role:'denis'};for(const [t,h]of [[4.35,false],[7.81,true]]){stage.paperAndProps(control.w,d,t,t);assert.equal(control.w.paper.visible,h);assert.equal(control.backdrop.getObjectByName('sheet').visible,!h);}
});
test('elite hands meet different sides of one paper corner; no hovering through handoff, minimum body clearance',async()=>{
 const b=await bench(0);let max={},count={},separation=Infinity,handdist=Infinity;
 for (let k=0;k<=20*8;k++){
  const t=k/8;b.pose(t);const leaf=b.backdrop.getObjectByName('sheet');let pts=[];separation=Math.min(separation,b.actors.denis.group.position.distanceTo(b.actors.vera.group.position));
  for (const [r,h,off]of [['denis','l',[-.005,-.132,.005]],['vera','r',[-.101,-.116,.0045]]]){
   const v=sample(c[0].actors.get(r).hands[h].keys,t);if(v[3]<.997)continue;
   const a=b.actors[r],p=a.bones['hand_'+h].getWorldPosition(new T.Vector3()).lerp(a.bones['middle_01_'+h].getWorldPosition(new T.Vector3()),.68);let target=t<.27?stage.B(-1.566,.687,.925):leaf.localToWorld(stage.B(...off));let dist=p.distanceTo(target);if(dist>(max[r]?.[0]||0))max[r]=[dist,t];count[r]=(count[r]||0)+1;pts.push(p);
  }
  if(pts.length===2)handdist=Math.min(handdist,pts[0].distanceTo(pts[1]));
 }
 console.log('contacts',count,max,'centres',separation,'separate palms',handdist);
 assert.ok(separation>.55&&handdist>.075);for(const r of ['denis','vera'])assert.ok(count[r]>80&&max[r][0]<.021,r+' '+max[r]);
});
test('locked camera sees both faces, sheet and double hold in the actual set',async()=>{
 const b=await bench(0),issues=[];for(const [t,n]of [[1.4,'denis'],[1.4,'vera'],[7.4,'vera'],[10.5,'edge'],[11.38,'denis'],[11.38,'vera'],[13.3,'palm_d'],[13.3,'palm_v'],[14,'denis'],[18,'vera'],[19.8,'paper']]){
  b.pose(t,true);let q,allowed;if(n==='denis'||n==='vera'){q=b.actors[n].bones.head.getWorldPosition(new T.Vector3());allowed=[n];}else if(n.startsWith('palm_')){const side=n.endsWith('d')?'l':'r',id=n.endsWith('d')?'denis':'vera',a=b.actors[id];q=a.bones['hand_'+side].getWorldPosition(new T.Vector3()).lerp(a.bones['middle_01_'+side].getWorldPosition(new T.Vector3()),.68);allowed=[id,'sheet','final_form_ink'];}else{q=b.backdrop.getObjectByName('sheet').localToWorld(stage.B(...(n==='edge'?[-.105,-.134,.003]:[.04,-.10,.002])));allowed=['final_form_ink','sheet'];}
  try{b.target(q,t+' '+n,allowed);}catch(e){issues.push(e.message.split('\n')[0]);}
 }
 assert.deepEqual(issues,[]);
});

test('regression evidence: original machine hides the early output and the first visible edge does not pass acceptance',async()=>{
 const b=await bench(0),leaf=b.backdrop.getObjectByName('sheet');for(const t of [.32,4.35,7.44,9.3]){b.pose(t,true);assert.throws(()=>b.target(leaf.localToWorld(stage.B(.110,-.141,.00165)),'early physical lip',['sheet','final_form_ink']),/occluded by/);}
 b.pose(293/30,true);b.target(leaf.localToWorld(stage.B(.110,-.141,.00165)),'first verified lip',['sheet','final_form_ink']);
});
