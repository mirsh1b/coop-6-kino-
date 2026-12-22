// CPU geometry only. Uses the real authorized Vera E08.S03/ownkv 45–90s take,
// actual 16:9 production lens, scenery/dressing, and all nine per-actor pose
// tracks. No GPU/A/V, story or complete scene acceptance implied.
import assert from 'node:assert/strict';import fs from 'node:fs';import path from 'node:path';import {pathToFileURL,fileURLToPath} from 'node:url';
const root=process.env.P52_GATE_QA_PROJECT||fileURLToPath(new URL('../../',import.meta.url));
const mod=p=>pathToFileURL(path.resolve(root,p)).href;
const {T,B,read,readClip,block,footing,still,curve,actorFrom,perform,frameCamera,decode,applyProps}=await import(mod('tests/client/authoring/posed_court.mjs'));
const {attachDressing}=await import(mod('assets/visual/stage.mjs'));
const src=JSON.parse(read('art/catalog.json')).shots['E08.T01.V'];
const raw=JSON.parse(read(src.performances.Nsafe_Tpre.clip)),clip=readClip(raw,curve);
const model=process.argv[2]||path.resolve(root,src.model);
const scene=await decode(pathToFileURL(model).href);attachDressing(scene,await decode(src.dressing.model));
const hw=scene.getObjectByName('p52_e08_gate_mount'),gate=scene.getObjectByName('night_gate');assert(hw&&gate);
const c=new T.PerspectiveCamera(42,16/9,.06,110),r=new T.Raycaster(),V=()=>new T.Vector3(),result=[];
const label=(o,name)=>{for(let p=o;p;p=p.parent)if(p.name===name)return true;return false;};
const times=[...new Set([...Array.from({length:45},(_,i)=>45+i),45.452,48.910,51.529,54.767,57.467,60.100,63.634,66.817,69.698,73.199,86.549,89.132])].sort((a,b)=>a-b);
for(const t of times){frameCamera(c,clip,t,T,B);c.updateMatrixWorld(true);applyProps({scenery:scene,actors:{},n:{}},clip,t,T,B);scene.updateMatrixWorld(true);
 const meshes=[];scene.traverseVisible(q=>{if(q.isMesh&&!(q.material?.transparent&&q.material.opacity<.65))meshes.push(q);});
 const pts=[],lookup=[];
 for(const [x,z] of [[4.41,1.47],[4.07,1.452]]){
  const front=c.position.z > -2.523,y=front?2.5098:2.5362;
  for(const a of [-.114,0,.114])for(const b of [-.056,0,.056]){
   const p=B(x+a,y,z+b),v=p.clone().project(c);if(v.z< -1||v.z>=1||Math.abs(v.x)>.995||Math.abs(v.y)>.995)continue;
   const d=p.clone().sub(c.position);r.set(c.position,d.clone().normalize());r.near=c.near;r.far=d.length()+.002;
   const hits=r.intersectObjects(meshes,false);if(!hits.length||!label(hits[0].object,hw.name))continue;
   if(Math.abs(hits[0].distance-d.length())>.002)continue;
   pts.push(p);lookup.push({x,y,z,screen:[(v.x+1)*384,(1-v.y)*216]});
  }
 }
 result.push({sceneMs:Math.round((t-45)*1000),t,cam:c.position.clone(),pts,lookup,blocked:new Set()});
}
let actors=0;
for(const member of src.cast){if(!clip.actors.has(member.role))continue;actors++;
 const a=actorFrom(await decode(member.model),member.role,new T.Texture());
 for(const e of result){if(!e.pts.length)continue;
  const val=block(clip,member.role,e.t,footing,still);if(!val)continue;
  perform(a,val,{},e.t,e.t,src.setup,'');a.group.updateMatrixWorld(true);if(!a.group.visible)continue;
  const skeletons=new Set();a.mesh.traverseVisible(q=>{if(q.isSkinnedMesh)skeletons.add(q.skeleton)});for(const sk of skeletons)sk.update();
  const solids=[];a.mesh.traverseVisible(q=>{if(q.isMesh&&!(q.material?.transparent&&q.material.opacity<.65)){if(q.isSkinnedMesh)q.computeBoundingSphere();solids.push(q);}});
  for(let i=0;i<e.pts.length;i++){if(e.blocked.has(i))continue;
   const d=e.pts[i].clone().sub(e.cam);r.set(e.cam,d.clone().normalize());r.near=c.near;r.far=d.length()-.001;
   if(r.intersectObjects(solids,false).length)e.blocked.add(i);
  }
 }
 a.mesh.traverse(q=>{q.geometry?.dispose();});
}
const out=result.map(e=>{
 const open=e.lookup.filter((_,i)=>!e.blocked.has(i));
 const extent=which=>{const a=open.filter(p=>p.x===which).map(p=>p.screen);return !a.length?null:[0,1].map(j=>+(Math.max(...a.map(v=>v[j]))-Math.min(...a.map(v=>v[j]))).toFixed(2));};
 return {sceneMs:e.sceneMs,open:open.length,plaqueSampleSpansAt768:[extent(4.41),extent(4.07)]};});
const used=out.filter(o=>o.open);assert(actors===9&&used.length>=4&&out.find(o=>o.sceneMs===15100)?.open>0);
console.log(JSON.stringify({kind:'geometry of the native posed camera; not pixels',scene:'E08.S03',seat:'vera',recipe:'ownkv',take:'E08.T01.V/Nsafe_Tpre',actors,poses:result.length,visibleAt:used.map(x=>x.sceneMs),points:used.reduce((n,r)=>n+r.open,0),rows:out},null,2));
