/** Numeric proof on the real High scene skeleton and camera. No renderer. */
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {pathToFileURL} from 'node:url';
import {createHash} from 'node:crypto';
import {T,B,read,readClip,block,footing,still,curve,actorFrom,perform,frameCamera,applyProps,decode,json} from '../../tests/client/authoring/posed_court.mjs';
import {attachDressing} from '../../assets/visual/stage.mjs';

const [stockPath,candidatePath,supportPath]=process.argv.slice(2);
assert.ok(stockPath&&candidatePath&&supportPath,'source, proposed model and offline support proof required');
const original=fs.readFileSync(stockPath),candidate=fs.readFileSync(candidatePath),proof=JSON.parse(fs.readFileSync(supportPath));
assert.equal(createHash('sha256').update(original).digest('hex'),
 '44b4d8080a96c6cc2291f8f6e483fa233824174670c4f43705fa70cc57937fb2');
const NODE='Kit_patrol_Sewn_storm_facing';
const before=json(original),after=json(candidate);
const bin=b=>b.subarray(28+b.readUInt32LE(12));
// Repacking only the four original embedded label payloads changes offsets. Check each view and all raw bytes instead.
const named=new Set(['Woven service back tab | trainee','Woven service back tab | patrol','Woven service back tab | elite','Woven service chest tab | patrol']);
const labels=before.images.filter(x=>named.has(x.name)).map(x=>x.bufferView);
assert.equal(labels.length,4);assert.deepEqual(new Set(Object.keys(proof.labels)),named);
const contents=(d,raw,i)=>{const v=d.bufferViews[i],o=v.byteOffset??0; return bin(raw).subarray(o,o+v.byteLength);};
const apart=(a,...ks)=>Object.fromEntries(Object.entries(a).filter(([k])=>!ks.includes(k)));
for(const [i,v] of before.bufferViews.entries()){
 const newer=after.bufferViews[i],changed=labels.includes(i);
 assert.deepEqual(apart(newer,'byteOffset',...(changed?['byteLength']:[])),apart(v,'byteOffset',...(changed?['byteLength']:[])));
 assert.equal(contents(before,original,i).equals(contents(after,candidate,i)),!changed,'view '+i);
}
assert.equal(after.images.length,before.images.length+1); // only the small shared serge trim map
assert.equal(after.textures.length,before.textures.length+1);
for(const k of ['accessors','materials','meshes','textures','images','samplers']){
 if(before[k])assert.deepEqual(after[k].slice(0,before[k].length),before[k],k);
}
assert.deepEqual(after.skins,before.skins);
assert.deepEqual(after.animations,before.animations);
assert.equal(after.nodes.length,before.nodes.length+1);
const newNode=after.nodes.at(-1),copy=structuredClone(after.nodes.slice(0,-1));
assert.equal(newNode.name,NODE);
assert.equal(newNode.skin,proof.skin);
const parents=copy.filter(n=>n.children?.includes(copy.length));
assert.equal(parents.length,1);
parents[0].children=parents[0].children.filter(i=>i!==copy.length);
assert.deepEqual(copy,before.nodes);
assert.deepEqual(after.scenes,before.scenes);
const added=after.meshes[newNode.mesh].primitives[0];
assert.ok(after.materials[added.material].pbrMetallicRoughness.baseColorTexture);
assert.equal(after.materials[added.material].alphaMode,'OPAQUE');
assert.equal(after.accessors[added.attributes.POSITION].count,proof.vertexCount);
assert.ok(proof.vertexCount<650&&candidate.length-original.length<95000);
assert.ok(proof.vertexSupport.every(q=>q.ratio.every(v=>v>=-1e-10)&&Math.abs(q.ratio.reduce((n,x)=>n+x,0)-1)<1e-8));

const ID='E06.S03.P02',row=JSON.parse(read('art/units/E06.json')).shots[ID];
assert.equal(row.clip,'assets/visual/clips/ce06s03p02.json');
assert.equal(row.cast.find(x=>x.role==='denis').model,'assets/visual/actor01.glb');
const raw=JSON.parse(read(row.clip)),clip=readClip(raw,curve),ctx={};
const sources=await Promise.all([stockPath,candidatePath].map(p=>decode(pathToFileURL(p).href)));
const [a,b]=sources.map(model=>actorFrom(model,'denis',new T.Texture()));
const visual=new URL('../../assets/visual/',import.meta.url);
const stageSource=read('assets/visual/stage.mjs').toString().replace(/(['"])\.\//g,'$1'+visual.href)
 + '\nexport {dressVisible};';
const {dressVisible:kit}=await import('data:text/javascript;base64,'+Buffer.from(stageSource).toString('base64'));
const addedMesh=b.mesh.getObjectByName(NODE);
assert.ok(addedMesh?.isSkinnedMesh);
for(const n of ['trainee','elite','everyday','patrol']){kit(b,n);assert.equal(addedMesh.visible,n==='patrol');}
kit(a,'patrol');
const oldCloth=Object.fromEntries([...new Set(proof.vertexSupport.map(q=>q.carrier))].map(x=>[x,a.mesh.getObjectByName(x)]));
assert.ok(Object.values(oldCloth).every(m=>m.isSkinnedMesh));
const skinCache=a=>{const s=new Set();a.mesh.traverseVisible(o=>{if(o.isSkinnedMesh)s.add(o.skeleton);});for(const t of s)t.update();};
const V=()=>new T.Vector3(),p0=V(),p1=V(),p2=V(),p3=V(),normal=V(),anchor=V(),diff=V();
const readVertex=(m,i,p)=>m.getVertexPosition(i,p).applyMatrix4(m.matrixWorld);
const mm=x=>Math.round(x*100000)/100;
const nPose=Math.round(clip.duration*15)+1;
let low=1,high=-1,gap=0,worst=null,under=0;
const perPart={};
const probeTimes=new Set(Array.from({length:Math.floor(clip.duration)+1},(_,i)=>Math.min(nPose-1,i*15)));
const visible={},rays=[];
const cam=new T.PerspectiveCamera(42,16/9,.06,110);
const scenery=await decode(row.model);
if(row.dressing)attachDressing(scenery,await decode(row.dressing.model));
const env={scenery,actors:{},n:{}};
for(let i=0;i<nPose;i++){
 const t=i/15;
 for(const o of [a,b]){
  perform(o,block(clip,'denis',t,footing,still),ctx,t,t,'measured','');
  o.group.updateMatrixWorld(true);skinCache(o);
 }
 assert.deepEqual(Object.values(b.bones).flatMap(k=>k.matrixWorld.elements),
                  Object.values(a.bones).flatMap(k=>k.matrixWorld.elements),'original shoulder/wrist motion changed');
 assert.deepEqual(b.shape.map(o=>o.morphTargetInfluences),a.shape.map(o=>o.morphTargetInfluences));
 for(const [j,z]of proof.vertexSupport.entries()){
  const m=oldCloth[z.carrier];
  readVertex(m,z.of[0],p0);readVertex(m,z.of[1],p1);readVertex(m,z.of[2],p2);
  T.Triangle.getNormal(p0,p1,p2,normal);
  anchor.set(0,0,0).addScaledVector(p0,z.ratio[0]).addScaledVector(p1,z.ratio[1]).addScaledVector(p2,z.ratio[2]);
  readVertex(addedMesh,j,p3);diff.copy(p3).sub(anchor);
  const v=diff.dot(normal),d=diff.length();
  const part=perPart[z.part]??={lo:1,hi:-1,offset:0};
  part.lo=Math.min(part.lo,v);part.hi=Math.max(part.hi,v);part.offset=Math.max(part.offset,d);
  if(v<low){low=v;worst={t,j,part:z.part,mm:mm(v)};}
  if(v<-.0002)under++;
  high=Math.max(high,v);gap=Math.max(gap,d);
 }
 if(probeTimes.has(i)){
  applyProps(env,clip,t,T,B);scenery.updateMatrixWorld(true);
  frameCamera(cam,clip,t,T,B);cam.updateMatrixWorld(true);
  const solids=[];
  const solid=o=>{if(o.isMesh&&o!==addedMesh&&!(o.material?.transparent&&o.material.opacity<.65)){
   if(o.isSkinnedMesh)o.computeBoundingSphere();solids.push(o);
  }};
  scenery.traverseVisible(solid);b.mesh.traverseVisible(solid);
  const trace=(kind,mesh,j)=>{
   const p=readVertex(mesh,j,V()),uv=p.clone().project(cam);
   const v=p.clone().sub(cam.position);const d=v.length();
   if(Math.abs(uv.x)>.95||Math.abs(uv.y)>.95||uv.z<0||uv.z>1)return;
   if(new T.Raycaster(cam.position.clone(),v.normalize(),.06,d-.002).intersectObjects(solids.filter(o=>o!==mesh),false).length)return;
   rays.push({kind,i,origin:cam.position.clone(),point:p,uv,blocked:false});
  };
  for(let j=0;j<proof.vertexSupport.length;j+=5)trace(proof.vertexSupport[j].part,addedMesh,j);
  for(const [kind,node] of [['letteredChest','Kit_patrol_Pass_window'],['letteredBack','Kit_patrol_Sewn_back_panel']]){
   const cloth=b.mesh.getObjectByName(node),n=cloth.geometry.attributes.position.count;
   assert.ok(cloth.visible&&n>0);
   for(let j=0;j<n;j+=Math.max(1,Math.floor(n/28)))trace(kind,cloth,j);
  }
 }
}
// The stage normally contains other people too. Check them one at a time, only
// at every whole second of the original camera; no all-cast video renderer or synthetic actor placement.
let castExamined=0;
for(const {role,model} of row.cast){
 if(role==='denis'||!clip.actors.has(role))continue;
 const o=actorFrom(await decode(model),role,new T.Texture());
 const tier=clip.actors.get(role).costume==='everyday'?'everyday':(role==='vera'?'patrol':'trainee');
 kit(o,tier);castExamined++;
 for(const i of probeTimes){const t=i/15,solids=[];
  perform(o,block(clip,role,t,footing,still),ctx,t,t,'measured','');
  o.group.updateMatrixWorld(true);skinCache(o);
  o.mesh.traverseVisible(m=>{if(m.isMesh&&!(m.material?.transparent&&m.material.opacity<.65)){
   if(m.isSkinnedMesh)m.computeBoundingSphere();solids.push(m);
  }});
  for(const r of rays){if(r.i!==i||r.blocked)continue;
   const d=r.point.clone().sub(r.origin),distance=d.length();
   if(new T.Raycaster(r.origin,d.normalize(),.06,distance-.002).intersectObjects(solids,false).length)r.blocked=true;
  }
 }
}
const perFrame={};
for(const {kind,i,uv,blocked} of rays){
 if(blocked)continue;
 const q=visible[kind]??={count:0,frames:new Set(),lo:[1,1],hi:[-1,-1]};
 q.count++;q.frames.add(i);q.lo[0]=Math.min(q.lo[0],uv.x);q.lo[1]=Math.min(q.lo[1],uv.y);
 q.hi[0]=Math.max(q.hi[0],uv.x);q.hi[1]=Math.max(q.hi[1],uv.y);
 if(kind.startsWith('lettered')){
  const h=(perFrame[kind]??={})[i]??=[1,1,-1,-1,0];
  h[0]=Math.min(h[0],uv.x);h[1]=Math.min(h[1],uv.y);h[2]=Math.max(h[2],uv.x);h[3]=Math.max(h[3],uv.y);h[4]++;
 }
}
const panels=Object.fromEntries(Object.entries(perFrame).map(([k,frames])=>[k,Object.entries(frames).map(([i,q])=>(
 {sec:+(i/15).toFixed(2),sampleVertices:q[4],wPx:+((q[2]-q[0])*480).toFixed(1),hPx:+((q[3]-q[1])*270).toFixed(1)}
))]));
const view=Object.fromEntries(Object.entries(visible).map(([k,v])=>[k,{
 sampleVertices:v.count,visibleMotionSamples:v.frames.size,ndcRoom:v.hi.map((q,i)=>+(q-v.lo[i]).toFixed(3))}]));
const parts=Object.fromEntries(Object.entries(perPart).map(([k,q])=>[k,{signedMm:[mm(q.lo),mm(q.hi)],maxAnchoredMm:mm(q.offset)}]));
console.log(JSON.stringify({id:ID,seat:'vera',motions:nPose,probes:nPose*proof.vertexCount,
 sourceSha:createHash('sha256').update(original).digest('hex'),candidateSha:createHash('sha256').update(candidate).digest('hex'),
 probeSeconds:Array.from(probeTimes,i=>i/15),preservedBodyViews:before.bufferViews.length-labels.length,reletteredExistingViews:labels.length,otherGrantedCastExamined:castExamined,openLabelVerticesAt960x540:panels,unitPoseRigExact:true,extraBytes:candidate.length-original.length,tris:proof.triangles,
 under,lowMm:mm(low),highMm:mm(high),maxAnchorMm:mm(gap),worst,parts,view}));
assert.ok(castExamined>=3,'other active projected people have to be considered');
assert.ok((view.letteredBack?.sampleVertices||0)+(view.letteredChest?.sampleVertices||0)>10,'original camera must actually see a relettered panel');
assert.equal(under,0,'cloth crosses original surface under real motion');
assert.ok(gap<.009,'cloth drifts away from the jacket');
assert.ok(view.front?.visibleMotionSamples>=3,'pilot must be visible in the selected original camera');
