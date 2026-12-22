import {test} from 'node:test';
import assert from 'node:assert/strict';
import {T,read,readClip,frameCamera,applyProps,block,sample,curve,footing,still,actorFrom,perform,B,decode} from './authoring/posed_court.mjs';
import {attachDressing} from '../../assets/visual/stage.mjs';

const data=JSON.parse(read('art/units/E09.json')).shots['E09.S04.P01'];
const old=JSON.parse(read('assets/visual/clips/e09_glass_p01.json'));
const mounts=[[1.75,'adultb'],[2.082,'adultb'],[2.45,'adultb'],[3.949,'older'],[4.2,'older'],[5.03,'older']];
const isChildOf=(a,b)=>{for(;a;a=a.parent)if(a===b)return true;return false;};
function probe(clip,host,scene,camera,at,name){
 for(const [role,a] of Object.entries(host.actors)){
  const b=block(clip,role,at,footing,still);perform(a,b,{},at,at,'measured',null);a.group.updateMatrixWorld(true);
  a.mesh.traverse(o=>{if(o.isSkinnedMesh){o.skeleton.update();o.computeBoundingSphere();}});
 }
 applyProps(host,clip,at,T,B);frameCamera(camera,clip,at,T,B);scene.updateMatrixWorld();camera.updateMatrixWorld();
 const subject=host.actors[name],bone=subject.bones.head;
 const target=bone.getWorldPosition(new T.Vector3()).add(B(0,0,-.045));
 const direction=target.clone().sub(camera.position);
 const ray=new T.Raycaster(camera.position.clone(),direction.clone().normalize(),0,direction.length()-.010),obs=[];
 scene.traverseVisible(o=>{if(o.isMesh&&!isChildOf(o,subject.group))obs.push(o)});
 const hit=ray.intersectObjects(obs,false).find(h=>!(h.object.material?.transparent&&h.object.material.opacity<.65));
 const pt=target.clone().project(camera),blocked=Math.abs(pt.x)>.88||Math.abs(pt.y)>.88||pt.z<0||pt.z>1||!!hit;
 const foreign=Object.entries(host.actors).filter(([r])=>r!==name).map(([,v])=>v.group);
 const front=obs.filter(o=>foreign.some(group=>isChildOf(o,group)));
 let nearForeign=0;
 for(const x of [-.50,-.25,0,.25,.5])for(const y of [-.24,0,.24]){
  const probe=new T.Raycaster();probe.setFromCamera(new T.Vector2(x,y),camera);probe.far=.48;
  if(probe.intersectObjects(front,false).length)nearForeign++;
 }
 const [cx,cy,cz,ax,ay,az]=sample(clip.camera,at),
  pitch=180/Math.PI*Math.atan2(Math.abs(cz-az),Math.hypot(ax-cx,ay-cy));
 return {at,name,blocked,wp:target.toArray().map(x=>x.toFixed(3)),xy:[pt.x,pt.y].map(x=>x.toFixed(3)),hit:hit?.object?.name||null,pitch,nearForeign};
}

test('P01 real eye line remains readable at both captured failure times',async()=>{
 const raw=JSON.parse(read(data.performances.ID.clip));
 const a=readClip(old,curve),b=readClip(raw,curve);
 assert.equal(raw.duration,old.duration);assert.deepEqual(raw.props,old.props);assert.deepEqual(raw.actors,old.actors);
 assert.deepEqual(raw.camera[0],old.camera[0]);assert.deepEqual(raw.camera.at(-1),old.camera.at(-1));
 const scene=new T.Scene(),scenery=await decode(data.model),camera=new T.PerspectiveCamera(42,16/9,.025,100);
 scene.add(scenery);attachDressing(scenery,await decode(data.dressing.model));
 scenery.traverse(o=>{if(o.userData?.stageGrantOnly===true)o.visible=false});
 const host={scenery,actors:{},n:{}};
 for(const e of data.cast){
  const actor=actorFrom(await decode(e.model),e.role,new T.Texture());host.actors[e.role]=actor;
  for(const [k,meshes]of Object.entries(actor.uniforms))for(const o of meshes)o.visible=k===(raw.actors[e.role].costume||'trainee');
  for(const o of actor.carrier)o.visible=false;scene.add(actor.group);
 }
 const before=mounts.map(([t,r])=>probe(a,host,scene,camera,t,r));
 const after=mounts.map(([t,r])=>probe(b,host,scene,camera,t,r));
 if(process.env.M1_E09_DUMP==='1')console.log(JSON.stringify({before,after},null,2));
 assert.ok(before[1].pitch-after[1].pitch>12);
 assert.ok(before[3].nearForeign>after[3].nearForeign);
 assert.ok(after.slice(0,3).every(x=>Math.abs(Number(x.xy[1]))<.48));
 assert.deepEqual(after.filter(x=>x.blocked),[]);
});
