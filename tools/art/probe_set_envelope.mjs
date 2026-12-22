// Authored High stage coverage with the production camera sampler, not a render.
// The static scenery is the backing behind performers. No assets, audio, or
// network state are created. A visible sky miss on an open set is a flag to
// review, not itself proof of a defect; closed sets can require zero misses.
import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';
import {pathToFileURL} from 'node:url';
const root=path.resolve(process.argv[2]||'.'),args=process.argv.slice(3);
const value=k=>{const i=args.indexOf(k);return i<0?undefined:args[i+1];};
const src=value('--scene'),baseline=value('--baseline'),hard=args.includes('--zero'),every=args.includes('--each-set');
const step=+(value('--step')||.50),aspect=+(value('--aspect')||16/9);
assert(step>0&&step<=2&&Number.isFinite(aspect)&&aspect>1);
const base=path.join(root,'assets/visual'),prefix=pathToFileURL(base+'/').href;
const T=await import(prefix+'vendor/three.mjs'),{GLTFLoader}=await import(prefix+'vendor/gltf.mjs');
const {readClip,frameCamera}=await import(prefix+'motion.mjs');
const stage=fs.readFileSync(path.join(base,'stage.mjs'),'utf8').replace(/(['"])\.\//g,'$1'+prefix)+'\nexport {curve};';
const {curve}=await import('data:text/javascript;base64,'+Buffer.from(stage).toString('base64'));
const loadJson=p=>JSON.parse(fs.readFileSync(path.join(root,p),'utf8'));
const all={...loadJson('art/catalog.json').shots};
for(const file of fs.readdirSync(path.join(root,'art/units')).filter(s=>s.endsWith('.json')))
 Object.assign(all,loadJson('art/units/'+file).shots);
const cache=new Map();
async function readStatic(p){
 if(cache.has(p))return cache.get(p);
 const raw=fs.readFileSync(path.join(root,p)),n=raw.readUInt32LE(12),doc=JSON.parse(raw.subarray(20,n+20));
 delete doc.images;delete doc.textures;delete doc.samplers;
 for(const m of doc.materials||[])for(const v of [m,m.pbrMetallicRoughness||{}])for(const k of Object.keys(v))if(/texture/i.test(k))delete v[k];
 const json=Buffer.from(JSON.stringify(doc)),head=Buffer.alloc(20+((json.length+3)&~3),32);
 raw.copy(head,0,0,20);head.writeUInt32LE(head.length-20,12);json.copy(head,20);
 const buf=Buffer.concat([head,raw.subarray(20+n)]);buf.writeUInt32LE(buf.length,8);
 const world=(await new GLTFLoader().parseAsync(buf.buffer.slice(buf.byteOffset,buf.byteOffset+buf.byteLength),'')).scene;
 world.updateMatrixWorld(true);
 const list=[];world.traverse(o=>{
  if(!o.isMesh)return;for(let q=o;q;q=q.parent)if(q.userData?.stageGrantOnly||!q.visible)return;
  // Mobile set items are not a permanent enclosure. Prefix exceptions are
  // physical structure elsewhere; actual motion comes from the shot only.
  if(/rain|ripple|puddle|p09_headset|p09_plan|floor_drop/i.test(o.name))return;
  const mats=Array.isArray(o.material)?o.material:[o.material];
  if(mats.every(m=>m.name==='clear_glass'||m.transparent&&m.opacity<.65))return;
  o.geometry.computeBoundingBox();const worldBox=o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld);
  list.push({o,worldBox});
 });
 const out={list,triangles:list.reduce((n,{o})=>n+(o.geometry.index?.count||o.geometry.attributes.position.count)/3,0)};
 cache.set(p,out);return out;
}
const entries=Object.entries(all).filter(([id,r])=>!src||id.startsWith(src+'.')||id===src)
 .filter(([,r])=>r.model&&(r.clip||Object.values(r.performances||{}).some(p=>p.clip)));
const clipPath=r=>r.clip||Object.values(r.performances).find(p=>p.clip).clip;
const longest=new Map();
if(every)for(const e of entries){
 const raw=loadJson(clipPath(e[1])),span=raw.camera.at(-1)[0]-raw.camera[0][0],tag=e[1].set;
 if(!longest.has(tag)||longest.get(tag)[1]<span)longest.set(tag,[e,span]);
}
const chosen=every?[...longest.values()].map(([e])=>e):entries;
const marks=(value('--mark')||'').split(',').filter(Boolean).map(Number);
const cam=new T.PerspectiveCamera(42,aspect,.045,110),ray=new T.Raycaster(),uv=new T.Vector2(),scratch=new T.Vector3();
const grid=args.includes('--dense')?[11,7]:[7,5];
const result=[],misses={};
function shoot(list,u,v){
 ray.setFromCamera(uv.set(u,v),cam);ray.near=cam.near;ray.far=cam.far;
 for(const cell of list){
  if(!ray.ray.intersectBox(cell.worldBox,scratch))continue;
  if(ray.intersectObject(cell.o,false).length)return true;
 }
 return false;
}
for(const [id,r] of chosen){
 const p=clipPath(r);
 const raw=loadJson(p),track=readClip(raw,curve);
 const lo=raw.camera[0][0],hi=raw.camera.at(-1)[0],n=Math.ceil((hi-lo)/step);
 let times=Array.from({length:n+1},(_,i)=>lo+(hi-lo)*i/Math.max(1,n));
 if(every)times=[lo,(lo+hi)/2,hi];
 times=[...new Set([...times,...marks.filter(t=>t>=lo&&t<=hi)])].sort((a,b)=>a-b);
 const old=baseline?await readStatic(baseline):null,now=await readStatic(r.model);
 let noHit=0,older=0,count=0,marked=[];
 for(const t of times){
  frameCamera(cam,track,t,T,(x,y,z)=>new T.Vector3(x,z,-y));cam.updateMatrixWorld(true);
  let miss=0,prev=0;
  for(let i=0;i<grid[0];i++)for(let j=0;j<grid[1];j++){
   const u=.985*(2*i/(grid[0]-1)-1),v=.985*(2*j/(grid[1]-1)-1);
   if(!shoot(now.list,u,v)){miss++;if(!(id in misses))misses[id]=[+t.toFixed(3),u,v];}
   if(old&&!shoot(old.list,u,v))prev++;
  }
  noHit+=miss;older+=prev;count+=grid[0]*grid[1];
  if(marks.includes(t))marked.push({seconds:t,rays:grid[0]*grid[1],before:old?prev:null,after:miss});
 }
 result.push({id,set:r.set,poses:times.length,rays:count,baselineMissing:old?older:null,missing:noHit,
  baseTriangles:old?.triangles??null,triangles:now.triangles,marked});
}
assert(result.length,'no measured clips found');
const totals=result.reduce((a,b)=>(a.poses+=b.poses,a.rays+=b.rays,a.baselineMissing+=b.baselineMissing||0,a.missing+=b.missing,a),
 {poses:0,rays:0,baselineMissing:0,missing:0});
console.log(JSON.stringify({staticCameraProbe:true,scope:src||'one measured plan per set',aspect,grid,totals,result,misses}));
if(hard)assert.equal(totals.missing,0,'uncovered backing in sampled physical view');
