import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';import path from 'node:path';import {fileURLToPath,pathToFileURL} from 'node:url';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../..');
const {sample,readClip,block,trackTime}=await import(pathToFileURL(process.env.PATROL_MOTION_SOURCE||path.join(root,'assets/visual/motion.mjs')));
const CR=process.env.PATROL_CLIP_DIR||path.join(root,'assets/visual/clips');const fixture=n=>JSON.parse(fs.readFileSync(path.join(CR,'a'+String(n).padStart(3,'0')+'.json')));
const curve=points=>({points}),footing=(p,f)=>({p:p.points,f}),still=(x,y,yaw)=>({x,y,yaw});
test('both authorised lenses use identical actor/prop transforms at all branch beats; camera is genuinely different',()=>{
 for(const a of [1,3,5,7,9,11]){const A=fixture(a),B=fixture(a+1);assert.deepEqual(A.actors,B.actors);assert.deepEqual(A.props,B.props);assert.notDeepEqual(A.camera,B.camera);
  const c=readClip(A,curve);for(let t=0;t<=34;t+=.25){for(const id of ['worker','anton','denis','vera']){const m=block(c,id,t,footing,still);assert(Number.isFinite(m.yaw));}assert.equal(sample(c.camera,t).length,7);}}});
test('the two outcomes are geometrically distinct and retain consequences until their final edit',()=>{
 const A=readClip(fixture(1),curve),B=readClip(fixture(3),curve);let a=sample(A.props.get('brace').transform,20),b=sample(B.props.get('brace').transform,20);assert(Math.abs(a[0]-b[0])>.9);
 assert(B.props.has('wedge'));assert(sample(A.props.get('coupler').transform,20)[2]<-1);assert(sample(B.props.get('coupler').transform,20)[2]>-.3);
 for(const [first,last] of [[1,9],[3,11]]){let a=fixture(first),b=fixture(last);assert.deepEqual(a.props,b.props);assert.deepEqual(a.actors,b.actors);}});
test('scene and continuous-take clocks never follow the number of submitted frames',()=>{
 assert.equal(trackTime({clock:'scene',duration:34},1050,{sceneTimeMs:23050}),23.05);assert.equal(trackTime({clock:'take',duration:135},7000,{takeTimeMs:97000}),97);assert.equal(trackTime({clock:'shot',duration:9},15000,{}),9);});

test('physical held device, two distinct repair pieces, and a wheeled exit stay in the exposed performance',()=>{for(const n of [1,3,7,9,12]){const c=readClip(fixture(n),curve);assert.equal(c.props.get('phone').held.actor,'vera');assert.equal(sample(c.props.get('phone').held.weight,26)[0],1);assert.equal(sample(c.actors.get('vera').hands.r.grip,26)[0],1);assert(sample(c.props.get('cart').transform,34)[0]-sample(c.props.get('cart').transform,30)[0]>2.0);assert.equal(sample(c.props.get('replacement').visible,32)[0],[1,9].includes(n)?1:0);for(let i=0;i<4;i++)assert(c.props.has('cartwheel_'+i));}});
