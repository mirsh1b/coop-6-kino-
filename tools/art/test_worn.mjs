import test from 'node:test';
import assert from 'node:assert/strict';
import * as T from '../../assets/visual/vendor/three.mjs';
import {readClip,applyProps} from '../../assets/visual/motion.mjs';
const actor={root:[[0,0,0,0]]};const raw=(p,actors={denis:actor})=>({version:1,duration:2,clock:'shot',camera:[[0,0,0,1,1,0,1,40]],actors,props:{cuff:p}});
const xyz=(x,y,z)=>new T.Vector3(x,z,-y),eq=(a,b)=>assert(a.distanceTo(b)<1e-8,'world position difference '+a.distanceTo(b));
function rig(){const scene=new T.Scene(),scenery=new T.Group(),group=new T.Group(),sub=new T.Group(),upper=new T.Bone(),lower=new T.Bone(),node=new T.Group();
 scene.add(scenery,group);group.add(sub);sub.add(upper);upper.add(lower);scenery.add(node);scenery.scale.setScalar(.85);scenery.position.set(1,-.4,.28);scenery.rotation.set(.13,-.54,-.22);
 group.position.set(-.6,.9,-.15);group.rotation.set(.14,.29,.17);sub.scale.setScalar(1.71);upper.position.set(.13,.41,-.09);upper.rotation.set(.39,-.82,.31);lower.position.y=.24;lower.rotation.set(-.71,.19,-.55);
 node.name='cuff';node.position.set(11,10,9);node.rotation.set(-.35,.20,.09);node.userData.stageGrantOnly=true;const rest=node.quaternion.clone();scene.updateMatrixWorld(true);
 return {scene,scenery,node,group,upper,lower,rest,n:Object.create(null),actors:{denis:{group,bones:{lowerarm_r:lower,upperarm_l:upper}}}};}
const mount={actor:'denis',bone:'lowerarm_r',offset:[.03,.10,-.04],rotation:[-31,20,47]};
const clip=p=>readClip(raw(p),()=>null);
test('strict same-clip actor and two named joints; rejects transforms, arbitrary paths and values',()=>{
 for(const bad of [{actor:'vera'},{bone:'head'},{bone:'constructor'},{bone:'../../head'},{path:'actors.vera'},{offset:[0,0]},{offset:[0,0,.451]},{rotation:[0,Infinity,0]},{rotation:[0,181,0]}])assert.throws(()=>clip({worn:{...mount,...bad}}));
 for(const k of ['held','holdChain','transform'])assert.throws(()=>clip({worn:mount,[k]:k==='holdChain'?[]:null}));
 assert.throws(()=>clip({worn:null}));assert.throws(()=>readClip(raw({worn:{...mount,actor:'constructor'}},{constructor:actor}),()=>null));
 for(const b of ['lowerarm_r','upperarm_l'])assert.doesNotThrow(()=>clip({worn:{actor:'denis',bone:b}}));
});
test('centimetre offsets are invariant under performer scale and follow a rotated bent arm and scenery parent',()=>{
 const w=rig(),c=clip({worn:mount});for(const bend of [0,.5,-.87,.24]){w.upper.rotation.z=bend;w.lower.rotation.x=-.37+.1*bend;w.group.position.x+=.1;
 applyProps(w,c,1,T,xyz);const q=w.lower.getWorldQuaternion(new T.Quaternion()),pos=w.lower.getWorldPosition(new T.Vector3());const off=new T.Vector3(...mount.offset);
 eq(w.node.getWorldPosition(new T.Vector3()),pos.clone().add(off.applyQuaternion(q)));assert(Math.abs(pos.distanceTo(w.node.getWorldPosition(new T.Vector3()))-Math.hypot(...mount.offset))<1e-8);
 const correction=new T.Quaternion().setFromEuler(new T.Euler(...mount.rotation.map(T.MathUtils.degToRad),'XYZ'));const expected=q.multiply(correction).multiply(w.rest);assert(1-Math.abs(expected.dot(w.node.getWorldQuaternion(new T.Quaternion())))<1e-8);
 }});
test('hidden, missing or unauthorized wearer never materializes; returns exactly when both grants permit it',()=>{
 const w=rig(),c=clip({worn:{actor:'denis',bone:'upperarm_l'},visible:[[0,0],[1,1]]});w.group.visible=false;applyProps(w,c,1,T,xyz);assert(!w.node.visible);
 w.group.visible=true;applyProps(w,c,0,T,xyz);assert(!w.node.visible);applyProps(w,c,1,T,xyz);assert(w.node.visible);eq(w.node.getWorldPosition(new T.Vector3()),w.upper.getWorldPosition(new T.Vector3()));
 w.actors={};applyProps(w,c,1,T,xyz);assert(!w.node.visible);w.actors={denis:{group:w.group,bones:{}}};assert.throws(()=>applyProps(w,c,1,T,xyz));assert(!w.node.visible);
});
