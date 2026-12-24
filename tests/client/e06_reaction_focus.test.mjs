import {test} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as T from '../../assets/visual/vendor/three.mjs';
import {readClip,frameCamera} from '../../assets/visual/motion.mjs';
const read=n=>JSON.parse(fs.readFileSync(new URL('../../assets/visual/clips/e06_s03_p0'+n+'_company.json',import.meta.url)));
const B=(x,y,z)=>new T.Vector3(x,z,-y),deg=r=>r*180/Math.PI;
test('the fictional consequence cut has separate readable lenses and no abrupt azimuth flip at the return',()=>{
 for(const [id,maxAngle] of [[3,35],[4,98],[5,35],[6,60]]){
  const raw=read(id),clip=readClip(raw,()=>({})),cam=new T.PerspectiveCamera(42,16/9,.06,110);
  assert.deepEqual(raw.cameraRoll[0],[0,0]);assert.deepEqual(raw.cameraRoll.at(-1),[27,0]);
  assert(raw.cameraRoll.every(r=>Math.abs(r[1])<=1.35));let prev=null,maxV=0,maxA=0;
  for(let n=0;n<=270;n++){
   frameCamera(cam,clip,n/10,T,B);cam.updateMatrixWorld(true);
   if(prev){maxV=Math.max(maxV,cam.position.distanceTo(prev.pos)*10);maxA=Math.max(maxA,deg(cam.quaternion.angleTo(prev.q))*10);}
   prev={pos:cam.position.clone(),q:cam.quaternion.clone()};
  }
  assert(maxV<1.65,`shot ${id}: ${maxV}m/s`);
  assert(maxA<=maxAngle,`shot ${id}: ${maxA}deg/s`);
 }
});
