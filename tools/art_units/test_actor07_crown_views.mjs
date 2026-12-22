// Asset-only check through the real animated stage skeleton and authored lens.
// No screenshot, audio, artistic, full-run or Windows acceptance is implied.
// node test_actor07_crown_views.mjs <approved visual dir> <new visual dir>
import fs from 'node:fs'; import path from 'node:path'; import {pathToFileURL} from 'node:url'; import assert from 'node:assert/strict';
import {T,B,read,readClip,block,footing,still,curve,actorFrom,perform,frameCamera,decode} from '../../tests/client/authoring/posed_court.mjs';
const [before,after]=process.argv.slice(2).map(s=>path.resolve(s));
const catalog=JSON.parse(read('art/catalog.json')).shots;
const units=new URL('../../art/units/',import.meta.url);
for(const f of fs.readdirSync(units).filter(n=>n.endsWith('.json')))Object.assign(catalog, JSON.parse(fs.readFileSync(new URL(f,units))).shots);
const cam=new T.PerspectiveCamera(42,16/9,.06,110), vec=()=>new T.Vector3(),v0=vec(),v1=vec(),v2=vec();
const arrive=(actor,clip,t,setup,tag)=>{
 const m=block(clip,'timur',t,footing,still); assert.ok(m,'no authored performer');
 perform(actor,m,{},t,t,setup,tag);
 actor.group.updateMatrixWorld(true);
 const sk=new Set(); actor.mesh.traverse(o=>{if(o.isSkinnedMesh)sk.add(o.skeleton);});for(const s of sk)s.update();
};
const mesh=(a,n)=>a.mesh.getObjectByName('actor07_'+n);
const point=(m,i,p)=>m.getVertexPosition(i,p).applyMatrix4(m.matrixWorld);
const projection=(p)=>p.clone().project(cam);
const inside=u=>Math.abs(u.x)<.995&&Math.abs(u.y)<.995&&u.z>-.999&&u.z<1;
const scr=(a,b)=>Math.hypot((a.x-b.x)*480,(a.y-b.y)*270);
const ray=new T.Raycaster();
function blocked(p,objs,slack=.00012){
 const v=p.clone().sub(cam.position);ray.set(cam.position,v.clone().normalize());ray.near=cam.near;ray.far=v.length()-slack;
 return ray.intersectObjects(objs,false)[0]?.object;
}
const load=(root,name)=>decode(pathToFileURL(path.resolve(root,name+'.glb')).href).then(v=>actorFrom(v,'timur',new T.Texture()));
const findKeys=a=>{const hair=mesh(a,'hair'),tip=mesh(a,'hair_tips'),h=hair.geometry.attributes.position,f=tip.geometry.attributes.position,pairs=[];
 for(let i=0;i<f.count;i+=10){
  const pt=vec().fromBufferAttribute(f,i).add(vec().fromBufferAttribute(f,i+1)).multiplyScalar(.5);
  let nearest=Infinity,j=-1;
  for(let k=0;k<h.count;k++){const d=v0.fromBufferAttribute(h,k).distanceToSquared(pt);if(d<nearest){nearest=d;j=k;}}
  assert.ok(Math.sqrt(nearest)<.000001,'every new hair root really lies on the original hair surface');
  pairs.push([i,j]);
 }
 return pairs;
};
function camera(row,t){frameCamera(cam,row,t,T,B);cam.updateMatrixWorld(true);}
let cases=[];
for(const [id,row] of Object.entries(catalog)){
 const ordinary=row.cast?.some(x=>x.role==='timur'&&x.model.endsWith('/actor07.glb'));
 if(ordinary&&row.clip)cases.push({id,row,raw:JSON.parse(read(row.clip)),key:'actor07',tag:'native'});
}
const standard=await load(before,'actor07'),eye=mesh(standard,'eyes');
const eyeP=eye.geometry.attributes.position;const eyePairs=[[],[]];for(let i=0;i<eyeP.count;i++)if(eyeP.getZ(i)>.128)eyePairs[+(eyeP.getX(i)>0)].push(i);
assert.deepEqual(eyePairs.map(x=>x.length),[24,24]);
const mid=(m,ids)=>ids.reduce((p,i)=>p.add(point(m,i,vec())),vec()).multiplyScalar(1/ids.length);
// Find a genuine ordinary camera whose moving pose shows both eyes from the front. Sampling here only selects the test shots; do not score hidden faces.
const ordinary=[];
for(const c of cases){const clip=readClip(c.raw,curve);if(!clip.actors.has('timur'))continue;
 let best=0;
 for(const t of [0,.25,.5,.75,1].map(x=>clip.duration*x)){
  arrive(standard,clip,t,c.row.setup,c.tag);camera(clip,t);if(!standard.group.visible)continue;
  const p=mid(eye,eyePairs[0]),q=mid(eye,eyePairs[1]),a=projection(p),b=projection(q);
  if(!inside(a)||!inside(b))continue;
  const width=scr(a,b);
  const nose=point(eye,eyePairs[0][0],vec()),root=standard.bones.head.getWorldPosition(vec());
  if(nose.clone().sub(root).dot(cam.position.clone().sub(nose))<=0)continue;
  best=Math.max(best,width);
 }
 if(best>5)ordinary.push({...c,best});
}
ordinary.sort((a,b)=>b.best-a.best||a.id.localeCompare(b.id));
assert.ok(ordinary.length>=2);
const take=catalog['E08.T01.K'];const pick=take.performances.Nsafe_Tpre;
cases=[...ordinary.slice(0,2),{id:'E08.T01.K',row:take,raw:JSON.parse(read(pick.clip)),key:'actor07_e08_take',tag:'Nsafe_Tpre'}];
const models={},results=[];
for(const c of cases){
 const {key}=c;
 if(!models[key]){
  const a=await load(before,key),b=await load(after,key);assert.ok(!mesh(a,'hair_tips')&&mesh(b,'hair_tips'));
  models[key]={a,b,roots:findKeys(b)};
 }
 const {a,b,roots}=models[key],opts=[a,b].map(o=>({face:mesh(o,'face'),hair:mesh(o,'hair'),eyes:mesh(o,'eyes'),tips:mesh(o,'hair_tips')}));
 const clip=readClip(c.raw,curve),start=c.raw.camera[0][0],finish=c.raw.camera.at(-1)[0];
 const times=new Set([start,finish,...Array.from({length:Math.floor(finish-start)+1},(_,i)=>start+i)]);
 if(key.endsWith('_take'))for(const t of [45.5,48.896,57.87,66.4,63.9])times.add(t);
 let eyeRays=0,oldHairEyes=0,newHairEyes=0,regressed=0,anchors=0,gap=0,vis=0,onePX=0,peak=0;const detailed=[];
 for(const t of [...times].sort((a,b)=>a-b)){
  for(const person of [a,b])arrive(person,clip,t,c.row.setup,c.tag);
  camera(clip,t);if(!b.group.visible)continue;
  for(const o of opts)for(const m of [o.face,o.hair,o.tips].filter(Boolean)){m.computeBoundingSphere();m.computeBoundingBox();}
  const old=opts[0],now=opts[1],all=[now.hair,now.face,now.tips],orig=[old.hair,old.face];
  for(const ids of eyePairs)for(const i of ids){
   const p=point(now.eyes,i,vec());if(!inside(projection(p)))continue;
   const o=blocked(p,orig),n=blocked(p,all);
   const hairBefore=o===old.hair,hairAfter=n===now.hair||n===now.tips;
   eyeRays++;oldHairEyes+=hairBefore;newHairEyes+=hairAfter;
   if(!o&&hairAfter)regressed++;
  }
  let under=0,pp=0;
  for(const [i,j] of roots){
   const r=point(now.tips,i,v0).add(point(now.tips,i+1,v1)).multiplyScalar(.5);
   const f=point(now.tips,i+8,vec()).add(point(now.tips,i+9,v1)).multiplyScalar(.5);
   const d=point(now.hair,j,v2).distanceTo(r);gap=Math.max(gap,d);anchors++;
   const p=projection(r),q=projection(f);if(!inside(q)||!inside(p)||blocked(f,[now.hair,now.face]))continue;
   const len=scr(p,q);vis++;under++;if(len>=1){onePX++;pp++;}peak=Math.max(peak,len);
  }
  if(under&&detailed.length<6)detailed.push({t,visibleHairTips:under,atLeastPixel:pp});
 }
 assert.ok(gap<.000015,'bound roots do not float');assert.equal(regressed,0,'new clumps do not cover a previously exposed eye');
 assert.ok(vis>0&&onePX>0,'shape must measurably contribute at a real camera');
 results.push({id:c.id,selector:c.tag,model:key,poses:times.size,anchorTests:anchors,maxAnchorGapMm:+(gap*1000).toFixed(5),eyeRays,oldHairEyes,newHairEyes,newlyBlockedPupils:regressed,
  visibleFiberTipSamples:vis,atLeastOnePixel:onePX,maxFiberPx:+peak.toFixed(2),firstVisible:detailed});
}
console.log(JSON.stringify(results,null,2));
