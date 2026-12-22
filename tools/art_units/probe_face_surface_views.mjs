// Shows where the three authored real faces appear in early, ordinary released camera clips.
// No rendered-pixel, consent-to-publish, audio, Windows or full-scene acceptance is implied.
import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path'; import {pathToFileURL} from 'node:url';
import {T,B,read,readClip,block,footing,still,curve,actorFrom,perform,frameCamera,decode,json,applyProps} from '../../tests/client/authoring/posed_court.mjs';
import {finishMaterial} from '../../assets/visual/look.mjs';import {attachDressing} from '../../assets/visual/stage.mjs';
const [baseIn,afterIn]=process.argv.slice(2).map(p=>path.resolve(p));
const cases=[['actor03','anton','E01.S06.'],['actor04','worker','E01.S06.'],['actor05','major','E03.S01.']];
const catalog=JSON.parse(read('art/catalog.json')).shots;
const units=new URL('../../art/units/',import.meta.url);
for(const f of fs.readdirSync(units).filter(n=>n.endsWith('.json')))Object.assign(catalog,JSON.parse(fs.readFileSync(new URL(f,units))).shots);
const uv=()=>new T.Vector3(),cam=new T.PerspectiveCamera(42,16/9,.06,110),r=new T.Raycaster();
const world=(m,i)=>m.getVertexPosition(i,uv()).applyMatrix4(m.matrixWorld);
const inframe=u=>Math.abs(u.x)<.96&&Math.abs(u.y)<.96&&u.z>-.999&&u.z<1;
const mm=(a,b)=>Math.hypot((a.x-b.x)*480,(a.y-b.y)*270);
function present(o,clip,role,t,row){
 const val=block(clip,role,t,footing,still); if(!val)return false;
 perform(o,val,{},t,t,row.setup,'');o.group.updateMatrixWorld(true);
 const sk=new Set();o.mesh.traverseVisible(q=>{if(q.isSkinnedMesh)sk.add(q.skeleton);});for(const s of sk)s.update();return o.group.visible;
}
const shotInfo=new Map();
for(const f of fs.readdirSync(new URL('../../story/production/',import.meta.url)).filter(s=>s.startsWith('staging-')&&s.endsWith('.tsv'))){
 for(const line of read('story/production/'+f).toString().trim().split('\n').slice(1)){
  const [id,scene,from,to,seat]=line.split('\t');if(!shotInfo.has(id))shotInfo.set(id,{scene,from:+from,to:+to,seat});
 }
}
const results=[];
for(const [key,role,filter] of cases){
 const p=key+'.glb',x=fs.readFileSync(path.join(baseIn,p)),y=fs.readFileSync(path.join(afterIn,p));
 const old=json(x),cur=json(y),mats=[old,cur].map(d=>d.materials.find(m=>m.name===key+'_skin'));
 const stageM=mats.map(m=>{
  const q=m.pbrMetallicRoughness,mat=new T.MeshStandardMaterial({name:m.name,roughness:q.roughnessFactor,metalness:q.metallicFactor});
  if(m.normalTexture)mat.normalMap=new T.Texture();
  if(q.metallicRoughnessTexture)mat.roughnessMap=new T.Texture();
  return finishMaterial(mat,true);
 });
 assert.equal(stageM[0].roughness,.64);assert.ok(stageM[1].normalMap&&stageM[1].roughnessMap);assert.equal(stageM[1].roughness,1);
 const src=await decode(pathToFileURL(path.join(afterIn,p)).href),o=actorFrom(src,role,new T.Texture());
 const skin=o.mesh.getObjectByName(key+'_face'),eye=o.mesh.getObjectByName(key+'_eyes');
 const pos=skin.geometry.attributes.position,nrm=skin.geometry.attributes.normal,eyes=eye.geometry.attributes.position;
 const ep=uv();for(let i=0;i<eyes.count;i++)ep.add(uv().fromBufferAttribute(eyes,i));ep.multiplyScalar(1/eyes.count);
 const desire=[[-.05,-.035,.010],[.05,-.035,.010],[0,-.038,.030],[0,.055,.010]];
 const probes=desire.map(([x,y,z])=>{let best=Infinity,index=-1;
  for(let i=0;i<pos.count;i++){
   const p=uv().fromBufferAttribute(pos,i),d=p.clone().sub(ep);if(nrm.getZ(i)<.6||d.z<-.024)continue;
   const q=(d.x-x)**2+(d.y-y)**2+.35*(d.z-z)**2;if(q<best){best=q;index=i;}
  }assert.ok(index>=0);return index;
 });
 let candidates=[];
 for(const [id,row] of Object.entries(catalog)){
  if(!id.startsWith(filter)||!row.clip||!row.cast?.some(q=>q.role===role&&q.model.endsWith('/'+p)))continue;
  const raw=JSON.parse(read(row.clip)),clip=readClip(raw,curve);if(!clip.actors.has(role))continue;
  const cut=shotInfo.get(id);if(!cut||!['scene','shot'].includes(raw.clock))continue;
  const lo=Math.max(raw.camera[0][0],raw.clock==='scene'?cut.from/1000:0);
  const hi=Math.min(raw.camera.at(-1)[0],raw.clock==='scene'?(cut.to-.25)/1000:(cut.to-cut.from-.25)/1000);
  if(hi<lo)continue;
  for(const t of Array.from({length:Math.floor(hi-lo)+1},(_,i)=>lo+i)){
   if(!present(o,clip,role,t,row))continue;
   frameCamera(cam,clip,t,T,B);cam.updateMatrixWorld(true);
   const points=probes.map(i=>world(skin,i)),pr=points.map(v=>v.clone().project(cam));if(pr.some(u=>!inframe(u)))continue;
   const apparent=mm(pr[0],pr[1]),area=Math.abs((pr[1].x-pr[0].x)*(pr[3].y-pr[2].y))*480*270;
   // Extremely grazing and rear views are poor material test sites.
   const cross=points[1].clone().sub(points[0]).cross(points[3].clone().sub(points[2])).normalize();
   if(cross.dot(cam.position.clone().sub(points[2]).normalize())<.18||apparent<7||area<30)continue;
   candidates.push({id,row,raw,clip,t,points,pr,rank:apparent,area});
  }
 }
 candidates.sort((a,b)=>b.rank-a.rank);assert.ok(candidates.length>0,key);
 let chosen;
 // Exact ray confirmation against all granted actors and the set is expensive.
 // Test the strongest distinct candidate first; no ray is counted as a pixel render.
 for(const c of candidates.slice(0,12)){
  const {id,row,clip,t}=c;frameCamera(cam,clip,t,T,B);cam.updateMatrixWorld(true);present(o,clip,role,t,row);
  const scene=await decode(row.model);if(row.dressing?.model)attachDressing(scene,await decode(row.dressing.model));
  applyProps({scenery:scene,actors:{},n:{}},clip,t,T,B);scene.updateMatrixWorld(true);
  const points=c.points,blocked=new Set();let other=0;
  function collect(root,own=false){
   const solids=[];root.traverseVisible(q=>{if(q.isMesh&&!(q.material?.transparent&&q.material.opacity<.65)){
    if(q.isSkinnedMesh)q.computeBoundingSphere();solids.push(q);
   }});
   for(const [i,p]of points.entries()){if(blocked.has(i))continue;
    const d=p.clone().sub(cam.position);r.set(cam.position,d.clone().normalize());r.near=cam.near;r.far=d.length()-(own?.0018:.0002);
    if(r.intersectObjects(solids,false).length)blocked.add(i);
   }
  }
  collect(scene);collect(o.mesh,true);
  for(const member of row.cast){
   if(member.role===role||!clip.actors.has(member.role)||blocked.size>1)continue;
   const a=actorFrom(await decode(member.model),member.role,new T.Texture());
   if(present(a,clip,member.role,t,row))collect(a.mesh);other++;
  }
  if(blocked.size>1)continue;
  const extra=shotInfo.get(id)||{},box=[Math.min(...c.pr.map(u=>u.x)),Math.max(...c.pr.map(u=>u.y)),Math.max(...c.pr.map(u=>u.x)),Math.min(...c.pr.map(u=>u.y))];
  chosen={actor:key,role,id,clipSeconds:t,scene:extra.scene,sceneMs:c.raw.clock==='scene'?1000*t:extra.from+1000*t,seat:extra.seat,otherCastChecked:other,
   actualZonesVisible:4-blocked.size,zoneMidfaceWidthAt960:+c.rank.toFixed(2),projectionPixels:[(1+box[0])*480,(1-box[1])*270,(1+box[2])*480,(1-box[3])*270].map(Math.round),
   oldHighRoughness:stageM[0].roughness,realHighUsesRoughnessMap:!!stageM[1].roughnessMap,realHighUsesNormalMap:!!stageM[1].normalMap};
  break;
 }
 assert.ok(chosen,key+' no unobstructed native pose in early legal camera');results.push(chosen);
}
console.log(JSON.stringify(results,null,2));
