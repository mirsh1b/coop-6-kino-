// Authoring audit only: every eligible stage camera sampled against physical
// static backdrop triangles. No render, timing judgment or cryptographic data.
// A positive-elevation open-air sample is distinct from a missing skybox edge.
import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import {pathToFileURL} from 'node:url';
const root=path.resolve(process.argv[2]||'.'),args=process.argv.slice(3);
const val=k=>{const i=args.indexOf(k);return i<0?undefined:args[i+1];};
const opt={set:val('--set'),model:val('--model'),id:val('--id'),lightGuard:val('--light-guard'),lightSet:val('--light-set')||'office',step:+(val('--step')||.5),aspect:+(val('--aspect')||16/9),dense:args.includes('--dense'),
 marks:(val('--marks')||'').split(',').filter(Boolean).map(Number),baseline:val('--baseline-dir'),baselineCatalog:val('--baseline-catalog'),sampleMax:+(val('--samples')||12)};
assert(opt.step>0&&opt.step<=2&&Number.isFinite(opt.aspect)&&opt.aspect>=1);
const base=path.join(root,'assets/visual'),prefix=pathToFileURL(base+'/').href;
const T=await import(prefix+'vendor/three.mjs'),{GLTFLoader}=await import(prefix+'vendor/gltf.mjs');
const {readClip,frameCamera}=await import(prefix+'motion.mjs');
const loadedStage=fs.readFileSync(path.join(base,'stage.mjs'),'utf8').replace(/(['"])\.\//g,'$1'+prefix)+'\nexport {B,curve,footing,still,actorFrom,perform,motion,cameraFor,sceneLights};';
const stage=await import('data:text/javascript;base64,'+Buffer.from(loadedStage).toString('base64'));
const read=p=>fs.readFileSync(path.join(root,p));const load=p=>JSON.parse(read(p));
const rows={...load('art/catalog.json').shots};
for(const f of fs.readdirSync(path.join(root,'art/units')).filter(s=>s.endsWith('.json')))Object.assign(rows,load('art/units/'+f).shots);
const originalCatalogue=opt.baselineCatalog?JSON.parse(fs.readFileSync(opt.baselineCatalog,'utf8')).shots:null;
const timeline=new Map();
for(const file of fs.readdirSync(path.join(root,'story/production')).filter(f=>/^staging-.+\.tsv$/.test(f))){
 for(const row of read('story/production/'+file).toString().trim().split('\n').slice(1)){
  const [id,scene,from,to,seat,,,,,,variant]=row.split('\t');
  if(!id||!scene||!(+to>+from))continue;
  const a=timeline.get(id)||[];a.push({scene,from:+from,to:+to,seat,variant:variant||''});timeline.set(id,a);
 }
}
function rgbaNeutral(raw){
 const n=raw.readUInt32LE(12),doc=JSON.parse(raw.subarray(20,n+20));
 delete doc.images;delete doc.textures;delete doc.samplers;
 for(const m of doc.materials||[])for(const v of [m,m.pbrMetallicRoughness||{}])for(const k of Object.keys(v))if(/texture/i.test(k))delete v[k];
 const timeline=Buffer.from(JSON.stringify(doc)),head=Buffer.alloc(20+((timeline.length+3)&~3),32);
 raw.copy(head,0,0,20);head.writeUInt32LE(head.length-20,12);timeline.copy(head,20);
 const buf=Buffer.concat([head,raw.subarray(20+n)]);buf.writeUInt32LE(buf.length,8);
 return new GLTFLoader().parseAsync(buf.buffer.slice(buf.byteOffset,buf.byteOffset+buf.byteLength),'').then(v=>v.scene);
}
const rigCache=new Map();
async function sourceActor(file){if(!rigCache.has(file))rigCache.set(file,await rgbaNeutral(read(file)));return rigCache.get(file);}
// M1's accelerated exact culling/triangle method, independent of WebGL.
// Filter only nonstructural scenery; optional dressing is a separate union.
const cam=new T.PerspectiveCamera(42,opt.aspect,.045,110),ray=new T.Raycaster(),uv=new T.Vector2(),tmp=new T.Vector3();
function meshTree(world){
 world.updateMatrixWorld(true);const faces=[];
 world.traverse(o=>{
  if(!o.isMesh)return;
  for(let p=o;p;p=p.parent)if(!p.visible||p.userData?.stageGrantOnly||/^(?:door|sheet|rail|pool_cover|bluecopy|reel|rain.*|.*puddle.*|.*ripple.*)$/i.test(p.name))return;
  const geo=o.geometry,pos=geo.attributes.position,idx=geo.index;
  const verts=Array.from({length:pos.count},(_,i)=>new T.Vector3().fromBufferAttribute(pos,i).applyMatrix4(o.matrixWorld));
  const length=idx?.count??pos.count,draw=geo.drawRange;
  const groups=Array.isArray(o.material)?geo.groups:[{start:0,count:length,materialIndex:0}];
  for(const g of groups){
   const m=[].concat(o.material)[g.materialIndex];
   if(!m||m.name==='clear_glass'||m.transparent&&m.opacity<.65)continue;
   const lo=Math.max(g.start,draw.start),end=Math.min(g.start+g.count,draw.start+draw.count,length);
   for(let i=lo;i+2<end;i+=3){
    const a=verts[idx?idx.getX(i):i],b=verts[idx?idx.getX(i+1):i+1],c=verts[idx?idx.getX(i+2):i+2];
    const bounds=new T.Box3().expandByPoint(a).expandByPoint(b).expandByPoint(c);
    faces.push({a,b,c,name:o.name,mid:bounds.getCenter(new T.Vector3()),bounds,side:m.side});
   }
  }
 });
 function build(list){
  const bounds=new T.Box3();for(const f of list)bounds.union(f.bounds);
  if(list.length<=12)return {bounds,list};
  const size=bounds.getSize(new T.Vector3()),axis=size.x>size.z?(size.x>size.y?'x':'y'):(size.z>size.y?'z':'y');
  list.sort((a,b)=>a.mid[axis]-b.mid[axis]);const half=list.length>>1;
  return {bounds,a:build(list.slice(0,half)),b:build(list.slice(half))};
 }
 return build(faces);
}
function nearest(tree,limit=cam.far,double=false){
 const line=ray.ray,origin=line.origin;let best;
 function traverse(node){
  if(!node||!line.intersectBox(node.bounds,tmp))return;
  if(!node.bounds.containsPoint(origin)&&tmp.distanceTo(origin)>limit)return;
  if(!node.list){traverse(node.a);traverse(node.b);return;}
  for(const {a,b,c,side,name} of node.list){
   const point=!double&&side===T.BackSide?line.intersectTriangle(c,b,a,true,tmp)
     :line.intersectTriangle(a,b,c,!double&&side===T.FrontSide,tmp);
   if(!point)continue;
   const distance=point.distanceTo(origin);
   if(distance>=cam.near&&distance<=limit){limit=distance;best={distance,name};}
  }
 }
 traverse(tree);return best;
}
const cache=new Map();async function tree(p,baseline=false){
 const f=baseline?path.join(opt.baseline,path.basename(p)):path.resolve(root,p);
 if(cache.has(f))return cache.get(f);
 const b=meshTree(await rgbaNeutral(fs.readFileSync(f)));cache.set(f,b);
 if(cache.size>7)cache.delete(cache.keys().next().value);
 return b;
}
function ticks(lo,hi){ const n=Math.max(Math.ceil((hi-lo)/opt.step),1);return [...new Set([...Array.from({length:n+1},(_,i)=>lo+(hi-lo)*i/n),...opt.marks.filter(t=>t>=lo&&t<=hi)])].sort((a,b)=>a-b);}
function members(r){
 const choices=[...(r.clip?[[r.clip,'native']]:[]),...Object.entries(r.performances||{}).filter(([,p])=>p.clip).map(([k,p])=>[p.clip,k])];
 return [...new Map(choices.map(i=>[i[0],i])).values()];
}
async function practicalLightGuard(p){
 // The actual office's key is directional; its shadow camera samples only
 // geometry in front of the light's near plane. The window uses a real
 // separate pinned source. Intersect double-sided for conservative safety.
 const scene=new T.Scene(),office=opt.lightSet==='office';assert(office||opt.lightSet==='blackout_court');
 stage.sceneLights(scene,!office,null,opt.lightSet);
 const key=scene.children.find(n=>n.isDirectionalLight&&n.castShadow),win=scene.getObjectByName('office-window-transmission');
 let localLights=[];
 if(office){assert(win);localLights=[win.position];}
 else{
  const sc=await rgbaNeutral(read('assets/visual/e08_night_court.glb'));sc.updateMatrixWorld(true);
  sc.traverse(o=>{if(o.isPointLight&&o.name.startsWith('night_'))localLights.push(o.getWorldPosition(new T.Vector3()));});
  assert.equal(localLights.length,2,'night courtyard must retain both physical fixed practicals');
 }
 assert(key);
 const toward=key.position.clone().sub(key.target.position).normalize();
 const f=await tree(p);const point=new T.Vector3(),vec=new T.Vector3(),checks={set:opt.lightSet,shadow:0,window:0,blockers:[]};
 const [x0,x1,y0,y1,xy]=office?[-2.6,3.01,-.85,3.41,.4]:[-5.20,6.20,-1.90,6.49,.47];
 for(let x=x0;x<=x1;x+=xy)for(let y=y0;y<=y1;y+=.35)for(const z of [.02,.81,1.31,1.69,1.95]){
  point.copy(stage.B(x,y,z));
  const limit=vec.subVectors(key.position,point).dot(toward)-key.shadow.camera.near;
  if(limit>cam.near){
   ray.ray.set(point,toward);checks.shadow++;
   const hit=nearest(f,limit,true);if(hit)checks.blockers.push({light:'key',x,y,z,hit});
  }
  for(const light of localLights){
   vec.subVectors(light,point);const dist=vec.length();ray.ray.set(point,vec.normalize());checks.window++;
   const hit=nearest(f,dist,true);if(hit)checks.blockers.push({light:'practical',x,y,z,hit});
  }
 }
 win?.map?.dispose();assert.equal(checks.blockers.length,0,JSON.stringify(checks.blockers.slice(0,8)));return checks;
}
const lighting=opt.lightGuard?await practicalLightGuard(opt.lightGuard):null;
const results=[];const grid=opt.dense?[11,7]:[7,5];
const picked=Object.entries(rows).filter(([id,r])=>r?.model&&(!opt.set||r.set===opt.set)&&(!opt.model||opt.model.split(',').includes(path.basename(r.model)))&&(!opt.id||id.startsWith(opt.id)))
 .sort((a,b)=>a[1].model.localeCompare(b[1].model)||a[0].localeCompare(b[0]));
for(const [id,r] of picked){
 const cases=[];
 for(const [clip,tag] of members(r)){
  const raw=load(clip),track=readClip(raw,stage.curve),l=raw.camera[0][0],h=raw.camera.at(-1)[0];
  cases.push({selector:tag,poses:ticks(l,h),lens:t=>frameCamera(cam,track,t,T,stage.B)});
 }
 if(!cases.length&&!r.clip&&r.setup&&timeline.has(id)){
  const actors={};for(const {role,model} of r.cast??[])actors[role]=stage.actorFrom(await sourceActor(model),role,new T.Texture());
  for(const tt of timeline.get(id))for(const role of tt.seat==='both'?['denis','vera']:[tt.seat]){
   if(!['denis','vera'].includes(role))continue;
   const d={set:r.set,setup:r.setup,shotId:id,variant:tt.variant,shotDurationMs:tt.to-tt.from,role};
   cases.push({selector:`${tt.scene}:${role}:${tt.from}`,poses:ticks(0,(tt.to-tt.from)/1000),lens:t=>{
    const st=tt.from/1000+t;
    for(const a of Object.values(actors))stage.perform(a,stage.motion(a.role,d.set,d.setup,t,st,d.variant),{},t,st,d.setup,d.variant);
    stage.cameraFor(cam,{actors},d,t,st);
   }});
  }
 }
 if(!cases.length)continue;
 const base=await tree(r.model),dressing=r.dressing?.model?await tree(r.dressing.model):null,
  compare=opt.baseline&&fs.existsSync(path.join(opt.baseline,path.basename(r.model)))?await tree(r.model,true):null;
 const bd=originalCatalogue?.[id]?.dressing?.model;
 const oriDressing=compare&&originalCatalogue?.[id]?(bd?await tree(bd):null):dressing;
 for(const {selector,poses,lens} of cases){
  const misses=[],blocked=[],stats={id,selector,set:r.set,model:path.basename(r.model),poses:poses.length,rays:0,
   missing:0,horizonDown:0,baselineMissing:compare?0:null,baselineHorizonDown:compare?0:null,newNear:0,oldNear:0,nearestNew:null,top:null,marked:[],missingExamples:misses,newNearExamples:blocked};
  for(const t of poses){
   lens(t);cam.updateMatrixWorld(true);
   const marked=opt.marks.includes(t)?{seconds:t,missing:0,oldMissing:0,horizon:0,oldHorizon:0}:null;
   for(let x=0;x<grid[0];x++)for(let y=0;y<grid[1];y++){
    ++stats.rays;ray.setFromCamera(uv.set(.985*(2*x/(grid[0]-1)-1),.985*(2*y/(grid[1]-1)-1)),cam);
    const a=nearest(base),b=compare?nearest(compare):a,
     ds=dressing?nearest(dressing,a?.distance||cam.far):null,
     od=oriDressing?nearest(oriDressing,b?.distance||cam.far):null;
    const current=ds||a,old=od||b;
    const direc=ray.ray.direction,elev=T.MathUtils.radToDeg(Math.asin(direc.y));
    const sample=()=>({t,x,y,elev:+elev.toFixed(2),origin:cam.position.toArray(),direction:direc.toArray()});
    if(marked){if(!current){marked.missing++;if(elev<=.86)marked.horizon++;}if(!old){marked.oldMissing++;if(elev<=.86)marked.oldHorizon++;}}
    if(!current){stats.missing++;if(elev<=.86)stats.horizonDown++;if(misses.length<opt.sampleMax)misses.push(sample());if(stats.top==null||elev>stats.top)stats.top=elev;}
    if(compare){
     if(!old){stats.baselineMissing++;if(elev<=.86)stats.baselineHorizonDown++;}
     if(current&&(!old||current.distance<old.distance-.016)){
      stats.nearestNew=Math.min(stats.nearestNew??Infinity,current.distance);
      if(current.distance<4.2&&(!old||old.distance<4.2)){
       ++stats.newNear;if(blocked.length<opt.sampleMax)blocked.push({...sample(),original:old?.name,distance:current.distance,node:current.name});}
     }
     if(old&&old.distance<4.2)stats.oldNear++;
    }
   }
   if(marked)stats.marked.push(marked);
  }
  results.push(stats);
 }
}
assert(results.length,'No scoped stage paths');
const overall=results.reduce((a,b)=>{for(const k of ['poses','rays','missing','horizonDown','baselineMissing','baselineHorizonDown','newNear'])a[k]+=(b[k]??0);return a;},
 {poses:0,rays:0,missing:0,horizonDown:0,baselineMissing:0,baselineHorizonDown:0,newNear:0});
console.log(JSON.stringify({kind:'static production-lens enclosure audit; no dynamic backing, GPU or A/V certification',grid,aspect:opt.aspect,lighting,overall,results}));
