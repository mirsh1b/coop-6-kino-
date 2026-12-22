// Real shipped skeletons and leaf, sampled in both real lenses. No playback/AV sign-off.
// node tools/art_units/test_e01_exit_a_latch.mjs .
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
const root=path.resolve(process.argv[2]||'.');
const src=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8')
 .replace('perform,dressVisible,B};','perform,dressVisible,B,motion,cameraFor,paperAndProps};')
 .replace('dressVisible,B,attachDressing}','dressVisible,B,motion,cameraFor,paperAndProps,attachDressing}')+'\nexport {model};';
const h=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'));
const {T,B,model,actorFrom,perform,motion,cameraFor,attachDressing,paperAndProps}=h,vec=()=>new T.Vector3();
const sc=(await model('assets/visual/set01.glb')).clone(true),actors={},scene=new T.Scene();scene.add(sc);
attachDressing(sc,await model('assets/visual/p52_station_room_shell.glb'));
for(const [r,f] of [['denis','actor01'],['vera','actor02']]){const a=actorFrom(await model(`assets/visual/${f}.glb`),r,new T.Texture());h.dressVisible(a,'trainee');scene.add(a.group);actors[r]=a;}
const o=sc.getObjectByName('door'),n={door:{o,p:o.position.clone(),q:o.quaternion.clone()}},paper=new T.Group();scene.add(paper);
const d={set:'office',setup:'exit',shotId:'E01.S01.P05',shotDurationMs:10600,variant:'A'};
const w={actors,scenery:sc,n,paper},cam=new T.PerspectiveCamera(42,16/9,.045,110),ray=new T.Raycaster();
const roles=['denis','vera'],summary={timeSamples:0,bodyVertices:0,lockedSamples:0,maxGripGapM:0,minCentreGapM:Infinity,clearViews:0,separate:{denis:0,vera:0}};
function pose(t,which='A'){
 for(const [role,a] of Object.entries(actors))perform(a,motion(role,'office','exit',t,t,which),{},t,t,'exit',which);
 paperAndProps(w,{...d,variant:which},t,t);scene.updateMatrixWorld(true);
}
function visible(p){const v=p.clone().project(cam);
 if(v.z<=0||v.z>=1||Math.abs(v.x)>.95||Math.abs(v.y)>.92)return false;
 const to=p.clone().sub(cam.position);ray.set(cam.position,to.clone().normalize());ray.near=cam.near;ray.far=to.length()-.05;
 return !ray.intersectObject(sc,true).some(a=>{let m=a.object.material;if(Array.isArray(m))m=m[a.face.materialIndex];
  for(let o=a.object;o;o=o.parent)if(!o.visible)return false;return !(m?.transparent&&m.opacity<.65);});
}
for(let f=0;f<=212;f++){
 const t=f/20;pose(t);summary.timeSamples++;
 summary.minCentreGapM=Math.min(summary.minCentreGapM,actors.denis.group.position.distanceTo(actors.vera.group.position));
 const inv=o.matrixWorld.clone().invert();
 for(const [r,a] of Object.entries(actors))a.mesh.traverseVisible(m=>{
  if(!m.isSkinnedMesh)return;const q=vec(),xf=inv.clone().multiply(m.matrixWorld),stride=t>=1.5&&t<=2.85?3:23;
  for(let i=0;i<m.geometry.attributes.position.count;i+=stride){m.getVertexPosition(i,q).applyMatrix4(xf);summary.bodyVertices++;
   // Interior of the real 1.22 × .068 × 2.15 m panel, not its edge bevel or lever.
   assert(!(q.x> -1.209&&q.x<-.012&&q.y>.03&&q.y<2.135&&Math.abs(q.z)<.033),`${t}s ${r} ${m.name}: skin inside leaf`);
   q.applyMatrix4(o.matrixWorld);assert(!(Math.abs(q.z+3.68)<.075&&q.y<2.20&&(q.x<1.793||q.x>3.027)),`${t}s ${r}: inside jamb`);
  }
 });
 if(t>=1.55&&t<=2.0){const palm=h.palm(actors.vera,'l').applyMatrix4(inv);
  // Surface of the existing authored metal lever, not a moving hand proxy.
  const gap=Math.hypot(Math.max(0,Math.abs(palm.x+1.07)-.075),Math.max(0,Math.abs(palm.y-.96)-.010),Math.max(0,Math.abs(palm.z-.078)-.030));
  summary.maxGripGapM=Math.max(summary.maxGripGapM,gap);summary.lockedSamples++;assert(gap<.006,`${t}s arm does not reach actual lever`);
 }
 for(const [part,length] of [['e01_a_closer_arm',.255],['e01_a_closer_return',.300]]){
  const m=sc.getObjectByName(part);assert(m&&m.parent.visible);assert(Math.abs(m.scale.y-length)<1e-8,`${t}s rigid ${part} stretched`);
  // Even the lowest side of either linkage has room above/beside the moving panel.
  for(const endpoint of [-.5,0,.5]){const p=m.localToWorld(new T.Vector3(0,endpoint,0)).applyMatrix4(inv);
   assert(!(p.x>=-1.22&&p.x<=0&&p.y<2.15&&Math.abs(p.z)<.040),`${t}s ${part} inside moving leaf`);}
 }
 if(t<=9.30)for(const r of roles){cameraFor(cam,w,{...d,role:r},t,t);cam.updateMatrixWorld();
  const heads=roles.map(n=>h.world(actors[n].bones.head));assert(heads.every(visible),`${t}s ${r}: head clipped/obstructed`);summary.clearViews++;
  const separation=Math.abs(heads[0].project(cam).x-heads[1].project(cam).x)*384;
  if(separation>=40)summary.separate[r]++;
  if(t===5.90||t===6.60)assert(separation>=75,`recorded problem at ${t}s ${r}: combined silhouettes`);
 }
}
assert(summary.minCentreGapM>.76);assert(summary.separate.denis>=165&&summary.separate.vera>=150);
// Cache reuse, reverse seek and repeated stopped frame must not leak the small fixture or accumulate swivel motion.
const transforms=()=>['e01_a_closer_arm','e01_a_closer_joint','e01_a_closer_return'].map(k=>sc.getObjectByName(k).matrixWorld.toArray());
pose(2);const first=transforms();pose(10.3);pose(1,'B');assert.equal(sc.getObjectByName('e01_a_closer_links').visible,false);pose(2);assert.deepEqual(transforms(),first);pose(2);assert.deepEqual(transforms(),first);
console.log(JSON.stringify(summary));
