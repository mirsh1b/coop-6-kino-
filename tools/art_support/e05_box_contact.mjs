// Production rig and GLB checks for the closed-box handoff, not a render/audio sign-off.
// node tools/art_support/e05_box_contact.mjs [checkout] [optional directory of old clip JSONs]
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';

const root=path.resolve(process.argv[2]||'.'),visual=path.join(root,'assets/visual');
const href=p=>pathToFileURL(path.resolve(visual,p)).href;
const T=await import(href('vendor/three.mjs'));
const {GLTFLoader}=await import(href('vendor/gltf.mjs'));
const {readClip,block,applyProps,frameCamera}=await import(href('motion.mjs'));
// Keep the real file URL so Node resolves every stage dependency natively,
// regardless of quote style, line breaks, comments or import syntax. Expose
// private rig functions in this test query only; shipped modules stay intact.
const {register}=await import('node:module');
const auditedStage=href('stage.mjs')+'?box-contact-audit';
const hook=`export async function load(url,context,nextLoad){
  const module=await nextLoad(url,context);
  if(url!==${JSON.stringify(auditedStage)})return module;
  return {...module,source:Buffer.from(module.source).toString('utf8')+
    '\\nexport {actorFrom,perform,curve,footing,still,dressVisible};'};
}`;
register('data:text/javascript;base64,'+Buffer.from(hook).toString('base64'),import.meta.url);
const stage=await import(auditedStage);
const read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const B=(x,y,z)=>new T.Vector3(x,z,-y);
const modelCache=new Map();

function noImages(b){
 const n=b.readUInt32LE(12),doc=JSON.parse(b.subarray(20,20+n));
 delete doc.images;delete doc.textures;delete doc.samplers;
 // Only pixel/material data is stripped; positions, weights and all binds remain original.
 doc.materials=doc.materials.map(({name})=>({name,doubleSided:true}));
 const data=Buffer.from(JSON.stringify(doc)),chunk=Buffer.concat([data,Buffer.alloc((4-data.length%4)%4,32)]);
 const header=Buffer.from(b.subarray(0,20));header.writeUInt32LE(20+chunk.length+b.length-20-n,8);header.writeUInt32LE(chunk.length,12);
 const out=Buffer.concat([header,chunk,b.subarray(20+n)]);
 return out.buffer.slice(out.byteOffset,out.byteOffset+out.byteLength);
}
async function load(rel){
 if(!modelCache.has(rel))modelCache.set(rel,new Promise((yes,no)=>new GLTFLoader().parse(noImages(fs.readFileSync(path.join(root,rel))),'',s=>yes(s.scene),no)));
 return modelCache.get(rel);
}
const fingerPattern={l:/^(thumb|index|middle|ring|pinky)_0[1-3]_l$/,r:/^(thumb|index|middle|ring|pinky)_0[1-3]_r$/};
function weights(mesh){
 const bones=mesh.skeleton.bones,si=mesh.geometry.attributes.skinIndex,sw=mesh.geometry.attributes.skinWeight;
 const side={l:{hand:[],sleeve:[]},r:{hand:[],sleeve:[]}};
 for(let i=0;i<si.count;i++)for(const s of ['l','r']){
  let hand=0,sleeve=0;
  for(let j=0;j<4;j++){
   const name=bones[si.getComponent(i,j)]?.name,w=sw.getComponent(i,j);
   if(name==='hand_'+s||fingerPattern[s].test(name))hand+=w;
   if(name==='lowerarm_'+s)sleeve+=w;
  }
  if(hand>=.38)side[s].hand.push(i);else if(sleeve>=.32)side[s].sleeve.push(i);
 }
 return side;
}
function signed(q,box){
 return Math.max(box.min.x-q.x,q.x-box.max.x,box.min.y-q.y,q.y-box.max.y,box.min.z-q.z,q.z-box.max.z);
}
const boxRange=new T.Box3(),lidRange=new T.Box3(),tableRange=new T.Box3(),q=new T.Vector3();
const unit=read(path.join(root,'art/units/E05.json'));
const oldFolder=process.argv[3],report={metric:'skinned geometry; no pictures or audio',views:{}};
const mm=d=>Math.round(d*100000)/100;
for(const sid of ['E05.S06.P01','E05.S06.P02']){
 const spec=unit.shots[sid],sc=(await load(spec.model)).clone(true),actors={};
 for(const d of spec.cast){
  const a=stage.actorFrom(await load(d.model),d.role,null);stage.dressVisible(a,'trainee');actors[d.role]=a;
 }
 const clip=readClip(read(oldFolder?path.join(oldFolder,path.basename(spec.clip)):path.join(root,spec.clip)),stage.curve);
 assert.equal(clip.duration,12);
 const rig=actors.hall_lev,meshes=[],camera=new T.PerspectiveCamera(42,16/9,.025,100);
 rig.group.traverseVisible(mesh=>{if(mesh.isSkinnedMesh)meshes.push({mesh,side:weights(mesh)});});
 const eligible=side=>meshes.reduce((n,r)=>n+r.side[side].hand.length,0);
 assert.ok(eligible('l')>150&&eligible('r')>150,'hand skin must be measured, not just joint positions');
 const world={n:{},scenery:sc,actors};
 const body=sc.getObjectByName('return_box'),lid=sc.getObjectByName('box_lid');
 const tableMesh=[];sc.getObjectByName('table').traverse(o=>{if(o.isMesh)tableMesh.push(o);});
 sc.updateMatrixWorld(true);for(const mesh of tableMesh)tableRange.union(new T.Box3().setFromObject(mesh,true));
 const summary={samples:0,insideHandMm:{l:0,r:0},handWorstAt:{},deskWorstAt:null,insideSleeveMm:{l:0,r:0},closestStartMm:{},heldGapMm:{l:0,r:0},deskIntersectionMm:0,carryFootErrorMm:0,footAfterCarryMm:0,peakLiftMm:0,startLiftMm:null,landingLiftMm:null,releaseGapMm:{},boxFramedSamples:0,minVisibleHandPct:{l:100,r:100},gripSightSamples:0,carryLimits:null};
 for(const t of [...new Set([0,.16,.55,1.095,1.16,1.42,2.60,3.12,3.72,4.1,...Array.from({length:494},(_,i)=>i/120)])].sort((a,b)=>a-b)){
  const m=block(clip,'hall_lev',t,stage.footing,stage.still);stage.perform(rig,m,{},t,t,spec.setup,null);
  // Match renderer matrix update: SkinnedMesh bindMatrixInverse must be current.
  rig.group.updateMatrixWorld(true);
  for(const s of ['l','r']){
   const k=t<=1.42?'carryFootErrorMm':'footAfterCarryMm';
   summary[k]=Math.max(summary[k],mm(rig.bones['foot_'+s].getWorldPosition(q).distanceTo(m.feet[s])));
  }
  applyProps(world,clip,t,T,B);sc.updateMatrixWorld(true);
  boxRange.setFromObject(body,true);lidRange.setFromObject(lid,true);
  frameCamera(camera,clip,t,T,B);camera.updateMatrixWorld();
  const screen=boxRange.getCenter(q).project(camera);
  if(Math.abs(screen.x)<1&&Math.abs(screen.y)<1&&Math.abs(screen.z)<1)summary.boxFramedSamples++;
  const lift=mm(boxRange.min.y-tableRange.max.y);
  summary.peakLiftMm=Math.max(summary.peakLiftMm,lift);
  if(t===0)summary.startLiftMm=lift;
  if(t===1.16)summary.landingLiftMm=lift;
  assert.ok(lift>=-1,'carton beneath table surface');
  const near={l:Infinity,r:Infinity},exposed={l:0,r:0},probe=sid.endsWith('P01')&&t<=1.42;
  const ray=new T.Ray(),hit=new T.Vector3(),screenPoint=new T.Vector3();
  if(probe){
   summary.gripSightSamples++;
   const limits=summary.carryLimits||={lowestCarton:1,widestCarton:0,highestCrownProxy:-1};
   const ext=boxRange.clone().union(lidRange);
   for(const x of [ext.min.x,ext.max.x])for(const y of [ext.min.y,ext.max.y])for(const z of [ext.min.z,ext.max.z]){
    const p=screenPoint.set(x,y,z).project(camera);limits.lowestCarton=Math.min(limits.lowestCarton,p.y);limits.widestCarton=Math.max(limits.widestCarton,Math.abs(p.x));
   }
   const crown=rig.bones.head.getWorldPosition(screenPoint);crown.y+=.22;limits.highestCrownProxy=Math.max(limits.highestCrownProxy,crown.project(camera).y);
  }
  for(const {mesh,side} of meshes){if(!mesh.visible)continue;mesh.skeleton.update();
   for(const s of ['l','r'])for(const kind of ['hand','sleeve'])for(const i of side[s][kind]){
    mesh.getVertexPosition(i,q).applyMatrix4(mesh.matrixWorld);
    const depth=-Math.min(signed(q,boxRange),signed(q,lidRange));
    const key=kind==='hand'?'insideHandMm':'insideSleeveMm';
    if(mm(depth)>summary[key][s]){summary[key][s]=mm(depth);if(kind==='hand')summary.handWorstAt[s]=t;}
    if(kind==='hand'){
     near[s]=Math.min(near[s],-depth);
     if(probe){
      screenPoint.copy(q).project(camera);
      if(Math.abs(screenPoint.x)<=1&&Math.abs(screenPoint.y)<=1&&Math.abs(screenPoint.z)<=1){
       ray.origin.copy(camera.position);ray.direction.copy(q).sub(ray.origin).normalize();
       const distance=q.distanceTo(ray.origin);
       // Conservative: the sealed box and lid are opaque, including their near surfaces.
       if(![boxRange,lidRange].some(ext=>ray.intersectBox(ext,hit)&&hit.distanceTo(ray.origin)<distance-.0015))exposed[s]++;
      }
     }
     const tableDepth=mm(-Math.max(tableRange.min.x-q.x,q.x-tableRange.max.x,tableRange.min.z-q.z,q.z-tableRange.max.z,(tableRange.max.y-.066)-q.y,q.y-tableRange.max.y));
     if(tableDepth>summary.deskIntersectionMm){summary.deskIntersectionMm=tableDepth;summary.deskWorstAt=t;}
    }
   }
  }
  for(const s of ['l','r']){
   if(probe)summary.minVisibleHandPct[s]=Math.min(summary.minVisibleHandPct[s],Math.round(1000*exposed[s]/eligible(s))/10);
   if(t===0)summary.closestStartMm[s]=mm(near[s]);
   if(t<=1.42)summary.heldGapMm[s]=Math.max(summary.heldGapMm[s],mm(near[s]));
   if(t===2.60)summary.releaseGapMm[s]=mm(near[s]);
  }
  summary.samples++;
 }
 report.views[sid]=summary;
}
console.log(JSON.stringify(report,null,2));
for(const [id,q] of Object.entries(report.views)){
 assert.ok(Object.values(q.insideHandMm).every(x=>x<=2),id+' rendered hands enter the shell');
 assert.ok(Object.values(q.insideSleeveMm).every(x=>x<=2),id+' rendered sleeves enter the shell');
 assert.ok(Object.values(q.heldGapMm).every(x=>x<=11),id+' a hand floats away while carrying');
 assert.ok(Object.values(q.releaseGapMm).every(x=>x>=25),id+' hands do not let go');
 assert.ok(Math.abs(q.startLiftMm)<=1&&q.peakLiftMm>=75&&q.peakLiftMm<=100&&Math.abs(q.landingLiftMm)<=1,id+' pickup/land misses the desk');
 assert.ok(q.deskIntersectionMm<=2,id+' hand enters desktop');
 assert.ok(q.carryFootErrorMm<=10,id+' feet leave planted targets during the pickup');
 if(id.endsWith('P01')){
  assert.ok(q.carryLimits.lowestCarton>-.95 && q.carryLimits.widestCarton<.95 && q.carryLimits.highestCrownProxy<.95,id+' crop clips the landing or the crown proxy');
  assert.ok(q.gripSightSamples>=165 && Object.values(q.minVisibleHandPct).every(x=>x>=23),id+' carton hides a whole hand during the pickup');
 }
 if(id.endsWith('P01'))assert.ok(q.boxFramedSamples>.9*q.samples,id+' move leaves the opening lens');
}


// Both role-local cameras must measure the same physical carry and release;
// the second role legitimately frames another action, not a second carton.
const [first,second]=Object.values(report.views);
for(const key of ['samples','insideHandMm','insideSleeveMm','heldGapMm',
 'releaseGapMm','peakLiftMm','startLiftMm','landingLiftMm']){
 assert.deepEqual(first[key],second[key],'role-local physical box state differs: '+key);
}
