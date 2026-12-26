// R1 near-shoulder clearance: exact native posed skins + authored camera.
// This is not a cinematic acceptance/render test. The route d seat grant
// chooses patrol for the two players; the others retain authored costumes.
import assert from 'node:assert/strict';
import {T,read,readClip,frameCamera,sample,block,applyProps,curve,footing,still,actorFrom,perform,B,decode} from '../../tests/client/authoring/posed_court.mjs';
import {attachDressing} from '../../assets/visual/stage.mjs';
const row=JSON.parse(read('art/units/E06.json')).shots['E06.S04.P01'];
const raw=JSON.parse(read(row.clip)),c=readClip(raw,curve),scene=new T.Scene(),camera=new T.PerspectiveCamera(32,16/9,.045,110),scenery=await decode(row.model);
scene.add(scenery,camera);attachDressing(scenery,await decode(row.dressing.model));
const actors={};for(const e of row.cast){
 const a=actors[e.role]=actorFrom(await decode(e.model),e.role,new T.Texture());
 let wanted=raw.actors[e.role]?.costume==='everyday'?'everyday':['denis','vera'].includes(e.role)?'patrol':'trainee';
 if(!Object.hasOwn(a.uniforms,wanted))wanted='trainee';
 for(const [tier,ms] of Object.entries(a.uniforms))for(const m of ms)m.visible=tier===wanted;
 for(const m of a.carrier)m.visible=wanted==='patrol';scene.add(a.group);
}
const world={scenery,actors,n:{}},ray=new T.Raycaster();let actorHits=0,setHits=0,count=0,maxMove=0,minHead=Infinity,previous=null;
// The two portrait/role cameras must retain their original edit boundaries.
assert.deepEqual(raw.camera[0],[0,-.54,4.73,1.66,-1.73,4.66,.25,41]);
assert.deepEqual(raw.camera.find(k=>k[0]===9.1),[9.1,-2.76,4.26,1.34,-1.992366,3.789746,.791451,38.0]);
for(let i=0;i<=31;i++){
 const t=6+i*.1;
 for(const [r,a] of Object.entries(actors)){
  perform(a,block(c,r,t,footing,still),{speaker:null,mouth:0},t,t,'measured','R1');a.group.updateMatrixWorld(true);
  a.mesh.traverse(o=>{if(o.isSkinnedMesh){o.skeleton.update();o.computeBoundingSphere();if(o.boundingBox)o.computeBoundingBox();}});
 }
 applyProps(world,c,t,T,B);scene.updateMatrixWorld(true);frameCamera(camera,c,t,T,B);camera.updateMatrixWorld(true);
 if(previous)maxMove=Math.max(maxMove,previous.distanceTo(camera.position));previous=camera.position.clone();
 const bodies=[],walls=[];for(const a of Object.values(actors)){
  a.mesh.traverseVisible(o=>{if(o.isMesh)bodies.push(o)});minHead=Math.min(minHead,a.bones.head.getWorldPosition(new T.Vector3()).distanceTo(camera.position));
 }
 scenery.traverseVisible(o=>{if(o.isMesh&&o.userData?.stageGrantOnly!==true)walls.push(o)});
 for(const x of [-.7,-.35,0,.35,.7])for(const y of [-.48,0,.48]){
  ray.setFromCamera(new T.Vector2(x,y),camera);ray.near=camera.near;ray.far=.55;
  if(ray.intersectObjects(bodies,false)[0])actorHits++;
  if(ray.intersectObjects(walls,false)[0])setHits++;count++;
 }
}
console.log(JSON.stringify({count,actorHits,setHits,minHead,maxMove}));
assert.equal(actorHits,0,'body enters the central near-field at the repaired passage');
assert.equal(setHits,0,'camera crosses scenery at the repaired passage');
assert(minHead>.42,'head swept into near lens');assert(maxMove<.22,'camera discontinuity');
