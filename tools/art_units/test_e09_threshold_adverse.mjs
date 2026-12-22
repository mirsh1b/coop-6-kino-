// Actual High rigs, props and perspective frusta; not a Chromium or listening test.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const root=path.resolve(process.argv[2]||'.'), kind=process.argv[3]||'loss';
const prefix=pathToFileURL(path.join(root,'assets/visual')+'/').href;
const T=await import(prefix+'vendor/three.mjs');
const {GLTFLoader}=await import(prefix+'vendor/gltf.mjs');
const {readClip,block,applyProps,frameCamera}=await import(prefix+'motion.mjs');
const stage=fs.readFileSync(path.join(root,'assets/visual/stage.mjs'),'utf8').replace(/(['"])\.\//g,'$1'+prefix)+'\nexport {curve,footing,still,actorFrom,perform,dressVisible};';
const {curve,footing,still,actorFrom,perform,dressVisible,attachDressing}=await import('data:text/javascript;base64,'+Buffer.from(stage).toString('base64'));
const J=s=>JSON.parse(fs.readFileSync(path.join(root,s)));
const unit=J('art/units/E09.json').shots;
const modelCache=new Map();
async function clean(file){
 if(!modelCache.has(file)){
  const raw=fs.readFileSync(path.join(root,file)), old=raw.readUInt32LE(12);
  const doc=JSON.parse(raw.subarray(20,20+old));delete doc.images;delete doc.textures;delete doc.samplers;
  for(const m of doc.materials||[])for(const v of [m,m.pbrMetallicRoughness||{}])for(const k of Object.keys(v))if(k.toLowerCase().includes('texture'))delete v[k];
  const s=Buffer.from(JSON.stringify(doc)),n=(s.length+3)&~3,h=Buffer.alloc(20+n,32);raw.copy(h,0,0,20);h.writeUInt32LE(n,12);s.copy(h,20);
  const full=Buffer.concat([h,raw.subarray(20+old)]);full.writeUInt32LE(full.length,8);
  modelCache.set(file,full.buffer.slice(full.byteOffset,full.byteOffset+full.byteLength));
 }
 return (await new GLTFLoader().parseAsync(modelCache.get(file),'')).scene;
}
const B=(x,y,z)=>new T.Vector3(x,z,-y), world=o=>o.getWorldPosition(new T.Vector3());
const side=['denis','vera'], result=kind==='loss'?['05','06']:['07','08'];
function select(n,inside){
 const g=unit['E09.S05.P'+n]; if(!g)throw Error('missing grant '+n);
 const chosen=inside==='vera'&&g.insideVeraCut?{...g,...g.insideVeraCut}:g;
 return [chosen,J(chosen.clip||chosen.performances.IV.clip)];
}
const gone=(node)=>{for(let obj=node;obj;obj=obj.parent)if(!obj.visible)return true;return false;};
const maxDelta=(a,b)=>Math.max(...a.map((v,i)=>Math.abs(v-b[i])));
for(const inside of side){
 const look=inside==='denis'?['01','02']:['03','04'];
 const roles=[];
 for(let i=0;i<2;i++){
  const [g,raw]=select(result[i],inside),[opening,before]=select(look[i],inside);
  assert.equal(g.dressing.model,opening.dressing.model);assert.equal(raw.duration,10);
  assert.equal(raw.camera[0][0],0); // a separate lens on the authored 8 s edit
  assert.deepEqual(Object.keys(raw.actors),Object.keys(before.actors));
  for(const [role,a] of Object.entries(raw.actors)){
   const old=before.actors[role];
   for(const k of ['root','neck','spine','drop'])if(old[k])assert(maxDelta(a[k][0].slice(1),old[k].at(-1).slice(1))<.00001);
   for(const side of ['l','r'])if(old.feet)assert(maxDelta(a.feet[side][0].slice(1),old.feet[side].at(-1).slice(1))<.00001);
  }
  for(const [name,v] of Object.entries(raw.props))if(v.transform)assert(maxDelta(v.transform[0].slice(1),before.props[name].transform.at(-1).slice(1))<.00001);
  const c=readClip(raw,curve),scene=new T.Scene(),scenery=await clean(g.model),actors={};
  attachDressing(scenery,await clean(g.dressing.model));
  scene.add(scenery);
  for(const role of ['denis','vera','older']){
   actors[role]=actorFrom(await clean(g.cast.find(a=>a.role===role).model),role,new T.Texture());scene.add(actors[role].group);
   if(role!=='older')dressVisible(actors[role],'elite');
  }
  const cranium=[];
  for(const a of Object.values(actors)){
   a.mesh.traverse(m=>{
    if(!m.isSkinnedMesh||gone(m))return;
    const i=m.geometry.getAttribute('skinIndex'),v=m.geometry.getAttribute('skinWeight');
    if(!i||!v)return;
    const b=new Set(m.skeleton.bones.flatMap((bone,k)=>/^(head|neck_01)$/.test(bone.name)?[k]:[])), rows=[];
    for(let n=0;n<v.count;n++){
     let w=0;
     for(let k=0;k<4;k++)if(b.has(i.getComponent(n,k)))w+=v.getComponent(n,k);
     if(w>.5)rows.push(n);
    }
    if(rows.length)cranium.push([m,rows]);
   });
  }
  const point=new T.Vector3(),near=new T.Vector3();
  const camera=new T.PerspectiveCamera(54,16/9,.05,110),ww={scenery,actors,n:{}}, ray=new T.Raycaster();
  const holder=side[1-side.indexOf(inside)],light=scenery.getObjectByName('p09_exit_lamp');
  const stats={frames:0,propertyChecks:0,cameraGapMin:Infinity,minDistance:Infinity,focusClear:[0,0],focusTried:[0,0],handContactMax:0,skinPoints:0,nearSkinMin:Infinity,maxAssistGap:0,assistVisible:0,blocked:{}};
  const visible=(p,to)=>{
   const ndc=p.clone().project(camera),eye=world(camera),direction=p.clone().sub(eye);
   if(ndc.z>1||ndc.z< -1||Math.abs(ndc.x)>.92||Math.abs(ndc.y)>.9||direction.length()<=camera.near)return ['frame',false];
   ray.set(eye,direction.clone().normalize());ray.near=camera.near;ray.far=direction.length()-.05;
   const hit=ray.intersectObjects(scenery.children,true)
    .find(h=>!gone(h.object)&&h.object!==to&&!h.object.material.transparent);
   return [hit?.object?.name||'clear',!hit];
  };
  for(let n=0;n<=80;n++){
   const t=n/8;stats.frames++;
   for(const [k,a] of Object.entries(actors))perform(a,block(c,k,t,footing,still),{speaker:null,mouth:0},t,t,'measured','base');
   for(const id of c.props.keys()){
    const item=scenery.getObjectByName(id);assert(item,'missing physical node '+id);item.visible=true;stats.propertyChecks++;
   }
   applyProps(ww,c,t,T,B);frameCamera(camera,c,t,T,B);scene.updateMatrixWorld(true); camera.updateMatrixWorld(true);
   const p=world(actors[holder].bones.hand_l).lerp(world(actors[holder].bones.middle_01_l),.68);
   if(t>=1.55)stats.handContactMax=Math.max(stats.handContactMax,p.distanceTo(light.localToWorld(B(0,.002,.105))));
   if(kind==='wound'&&t>=6){
    const a=world(actors[inside].bones.hand_r).lerp(world(actors[inside].bones.middle_01_r),.68);
    const b=world(actors.older.bones.hand_l).lerp(world(actors.older.bones.middle_01_l),.68);
    stats.maxAssistGap=Math.max(stats.maxAssistGap,a.distanceTo(b));
    stats.assistVisible+=Number(visible(a.clone().lerp(b,.5))[1]);
   }
   for(const [a,b] of [['denis','vera'],['denis','older'],['vera','older']]){
    const p0=world(actors[a].group),p1=world(actors[b].group);p0.y=p1.y=0;stats.minDistance=Math.min(stats.minDistance,p0.distanceTo(p1));
   }
   near.set(0,0,-1).unproject(camera);
   for(const [mesh,idx] of cranium)for(const index of idx) {
    mesh.getVertexPosition(index,point);mesh.localToWorld(point);stats.skinPoints++;
    stats.nearSkinMin=Math.min(stats.nearSkinMin,point.distanceTo(near),point.distanceTo(camera.position));
   }
   {
    const target=kind==='loss'&&t>=6.75?'older':inside;
    const person=actors[target], h=world(person.bones.head), rib=world(person.bones.spine_03||person.bones.spine_02||person.bones.head);
    const eye=world(camera);
    for(const a of Object.values(actors)){
     const head=world(a.bones.head);stats.cameraGapMin=Math.min(stats.cameraGapMin,eye.distanceTo(head));
    }
    const phase=t>=6.75?1:0;stats.focusTried[phase]++;
    const points=[h,rib,h.clone().lerp(rib,.5)], visibility=points.map(pt=>visible(pt));
    if(visibility.some(k=>k[1]))stats.focusClear[phase]++;
    else{const name=visibility[0][0];stats.blocked[name]=(stats.blocked[name]||0)+1;}
   }
  }
  console.log(inside,result[i],JSON.stringify(stats));
  if(!process.env.P52_DIAGNOSTIC_ONLY){
   assert(stats.handContactMax<.035,'lantern follows palm, never a floating light');
   assert(stats.cameraGapMin>.40&&stats.skinPoints>10000&&stats.nearSkinMin>.27,'lens must stay away from actual head skin');
   assert(stats.minDistance>.36,'actor roots do not overlap');
   if(kind==='wound')assert(stats.maxAssistGap<.09&&stats.assistVisible>=21,'both views show the assistance contact');
   assert(stats.focusClear.every((n,i)=>n>=Math.ceil(stats.focusTried[i]*.66)),'inspect optical focus failure '+JSON.stringify(stats));
  }
  roles.push(raw);
 }
 assert.deepEqual(roles[0].actors,roles[1].actors);
 for(const key of ['p09_exit_frame','p09_exit_lamp','p09_exit_leaf'])assert.deepEqual(roles[0].props[key],roles[1].props[key]);
 assert.notDeepEqual(roles[0].camera,roles[1].camera);
 assert(roles[0].camera.slice(1).every((k,i)=>Math.hypot(...k.slice(1,4).map((v,j)=>v-roles[1].camera[i+1][j+1]))>.65));
}
