import {test} from 'node:test';
import assert from 'node:assert/strict';
import * as T from '../../assets/visual/vendor/three.mjs';
import {createCamera,updateCamera} from '../../client/bonus/camera.mjs';
const centre=[-2.3,2.3],key=(cam)=>[...cam.position,...cam.quaternion,cam.fov];
test('both external views retain the two fictional actors throughout the timed scene',()=>{
 for(const aspect of [16/9,4/3,9/16]){
  const camera=createCamera(T,aspect);
  for(const view of ['a','b'])for(let i=0;i<=120;i++){
   const t=i/10;updateCamera(camera,t,view);
   assert(camera.position.z>=6);assert(camera.position.y>1.5);
   for(const cx of centre)for(const x of [cx-.55,cx+.55])for(const y of [.04,1.93])for(const z of [-.45,.45]){
    const p=new T.Vector3(x,y,z).project(camera);
    assert(p.z>0&&p.z<1&&Math.abs(p.x)<.94&&Math.abs(p.y)<.94,`${view}/${aspect}/${t}: performer cropped ${p.toArray()}`);
   }
  }
 }
});
test('absolute time is deterministic after seeking and the views have distinct external positions',()=>{
 const a=createCamera(T),b=createCamera(T);
 for(const t of [0,2.1,4.649,4.65,5.5,8.549,8.55,12]){
  updateCamera(a,t,'a');updateCamera(b,t,'b');
  assert(a.position.distanceTo(b.position)>1.5);
  const state=key(a);
  updateCamera(a,10,'b');updateCamera(a,t,'a');assert.deepEqual(key(a),state);
 }
 updateCamera(a,-5,'a');const start=key(a);updateCamera(a,0,'a');assert.deepEqual(key(a),start);
 updateCamera(a,50,'b');const end=key(a);updateCamera(a,12,'b');assert.deepEqual(key(a),end);
});
test('motion between the two deliberate editorial cuts stays slow and does not jerk on an accent',()=>{
 const cam=createCamera(T),degrees=r=>r*180/Math.PI;
 for(const view of ['a','b']){
  let prev=null;
  for(let i=0;i<=480;i++){
   const t=i/40;updateCamera(cam,t,view);const segment=t<4.65?0:t<8.55?1:2;
   if(prev&&prev.segment===segment){
    assert(cam.position.distanceTo(prev.p)*40<1.6);
    assert(degrees(cam.quaternion.angleTo(prev.q))*40<23);
   }
   prev={p:cam.position.clone(),q:cam.quaternion.clone(),segment};
  }
 }
});
