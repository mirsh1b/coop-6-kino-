// Numerical readback from the two actual shipped rigs and their glTF morphs. No browser/GPU or artistic pass implied.
import {test} from 'node:test';import assert from 'node:assert/strict';
import {T,read,readClip,sample,frameCamera,applyProps,block,curve,footing,still,actorFrom,perform,B,decode} from './authoring/posed_court.mjs';
import {attachDressing} from '../../assets/visual/stage.mjs';
const table=JSON.parse(read('art/units/E02.json')).shots;
const q=p=>JSON.parse(read(p)),world=n=>n.getWorldPosition(new T.Vector3()),visibles=(o,needle)=>{for(let p=o;p;p=p.parent)if(p===needle)return true;return false};
const cached=new Map(),assets=p=>{if(!cached.has(p))cached.set(p,decode(p));return cached.get(p)};
for(const [id,marks] of [
 [5,[[.42,'s05_carbon',0,-.006,.003,true],[2.65,'s05_sleeve',.09,.071,.008],[3.4,'s05_folder',-.11,.07,.012],[4.25,'s05_carbon',.044,-.004,.003],[5.5,'s05_carbon',0,.022,.004],[7.6,'s05_carbon',.044,-.004,.003]]],
 [6,[[.42,'s05_carbon',0,-.006,.003,true],[3.7,'s05_carbon',0,-.006,.003],[4.75,'s05_carbon',-.043,-.032,.003],[6.25,'s05_carbon',0,.022,.004],[7.6,'s05_carbon',0,-.006,.003]]]]){
test('E02 common insert actual role '+id+': four planted contacts and optically private relief',async()=>{
 const v=table['E02.S05.P0'+id],c=readClip(q(v.clip),curve),scene=new T.Scene(),scenery=(await assets(v.model)).clone(true),camera=new T.PerspectiveCamera(42,16/9,.025,100);scene.add(scenery);attachDressing(scenery,await assets(v.dressing.model));
 const w={scenery,actors:{},n:{}};for(const e of v.cast){const a=actorFrom(await assets(e.model),e.role,new T.Texture());w.actors[e.role]=a;scene.add(a.group);}
 let n=0,visible=0,covered=0,peak=0;const gt=new Set([...Array(81)].map((_,i)=>i/10));for(const m of marks)gt.add(m[0]);
 for(const t of [...gt].sort((a,b)=>a-b)){
  const here=marks.filter(q=>q[0]===t);for(const [who,a] of Object.entries(w.actors)){
   const m=block(c,who,t,footing,still);perform(a,m,{},t,t,'measured',null);a.group.updateMatrixWorld(true);
   for(const [side,h] of Object.entries(m.hands)){if(h.values[3]>.989){const p=world(a.bones['hand_'+side]).lerp(world(a.bones['middle_01_'+side]),.68);peak=Math.max(peak,p.distanceTo(B(...h.values)));n++;}}
   if(here.length)a.mesh.traverse(o=>{if(o.isSkinnedMesh){o.skeleton.update();o.computeBoundingSphere();}});
  }
  applyProps(w,c,t,T,B);frameCamera(camera,c,t,T,B);scene.updateMatrixWorld(true);camera.updateMatrixWorld();
  for(const [,name,x,y,z,hide] of here){const item=scenery.getObjectByName(name),target=item.localToWorld(B(x,y,z)),dir=target.clone().sub(camera.position);
   const screen=target.clone().project(camera);assert.ok(Math.abs(screen.x)<.90&&Math.abs(screen.y)<.90&&screen.z>0&&screen.z<1);
   const ray=new T.Raycaster(camera.position.clone(),dir.clone().normalize(),0,dir.length()-(name==='s05_carbon'?.0014:.034));
   const objects=[];scene.traverseVisible(o=>{if(o.isMesh&&!visibles(o,item))objects.push(o)});
   const hit=ray.intersectObjects(objects,false).find(q=>!(q.object.material?.transparent&&q.object.material.opacity<.65));
   if(hide){assert.ok(hit&&visibles(hit.object,scenery.getObjectByName('s05_sleeve')));covered++;}
   else{assert.equal(hit?.object.name,undefined,t+' '+name+' not visible');visible++;if(name==='s05_carbon'){
    const camDir=camera.position.clone().sub(target).normalize(),face=B(0,0,1).applyQuaternion(item.getWorldQuaternion(new T.Quaternion()));assert.ok(face.dot(camDir)>.34);
    const left=item.localToWorld(B(-.081,0,.003)).project(camera),right=item.localToWorld(B(.081,0,.003)).project(camera);
    assert.ok(Math.hypot((left.x-right.x)*960,(left.y-right.y)*540)>130,'not enough image area to compare physical marks');
   }}
  }
 }
 assert.ok(n>110,'four sustained grips not exercised');assert.ok(peak<.010,'anatomical palm/socket error '+peak+' m');assert.equal(covered,1);assert.equal(visible,marks.length-1);
});}
