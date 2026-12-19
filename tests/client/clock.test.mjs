import { test } from 'node:test';
import assert from 'node:assert/strict';
import { SceneClock, cuesAt, currentShot } from '../../client/core/clock.mjs';
const state = (elapsedMs, override={})=>({sceneRev:1,phase:'playing',paused:false,scene:{durationMs:135000},elapsedMs,...override});
test('motion interpolates between network snapshots, independent of frame rate',()=>{
 let t=1000; const c=new SceneClock(()=>t);
 assert.equal(c.sample(state(0),1000),'scene');
 t+=1100; assert.equal(c.position(),1100);
 assert.equal(c.sample(state(1090),t-20),'track');
 t+=300; assert.equal(c.position(),1400);
});
test('jitter cannot rewind the camera; long take clamps at 135 s',()=>{
 const c=new SceneClock(()=>0); c.sample(state(132000),0,0);
 assert.equal(c.sample(state(132240),320,320),'track');
 assert.ok(c.position(400)>c.position(320)); assert.equal(c.position(10000),135000);
});
test('large drift requests a common hold, never jumps on a running shot',()=>{
 const c=new SceneClock(()=>0); c.sample(state(0),0,0);
 assert.equal(c.sample(state(2100),1250,1250),'resync');
 assert.equal(c.position(1300),1250); assert.equal(c.sample(state(2200),1350,1350),'hold');
 c.sample(state(2300,{paused:true}),1400,1400); assert.equal(c.position(2000),2300);
 c.sample(state(2300),2100,2100); assert.equal(c.position(2200),2400);
});
test('choice, reload on paused scene, stale packet and next edit have exact positions',()=>{
 const c=new SceneClock(()=>0); c.sample(state(67000,{phase:'choice',serverTimeMs:1000}),0,0);
 assert.equal(c.position(1e6),67000); assert.equal(c.sample(state(100,{serverTimeMs:800}),100,100),'stale');
 assert.equal(c.sample(state(0,{sceneRev:2,phase:'loading'}),110,110),'scene'); assert.equal(c.position(1000),0);
 assert.equal(c.sample(state(1,{sceneRev:1}),120,120),'stale');
});
test('subtitle and camera selection use time, with half-open caption boundaries',()=>{
 const a={id:'a',atMs:10,durationMs:20}; const b={id:'b',atMs:30,durationMs:10};
 assert.deepEqual(cuesAt([a,b],30),[b]);
 const x={...b,cameraId:'b'}; assert.equal(currentShot([b,x],30,'b'),x); assert.equal(currentShot([b,x],32,'a'),b);
});
test('measured callback age prevents a false hold when a 900ms delayed frame alone distorts a poll',()=>{
 const c=new SceneClock(()=>0),world=1700000000000;c.sample(state(0,{serverTimeMs:world+5}),0,10);
 // Sent at 500, sampled by LAN host at 505, consumed in JS only at 1400.
 assert.equal(c.sample(state(500,{serverTimeMs:world+505}),500,1400),'track');assert.ok(Math.abs(c.position(1500)-1495)<5);
 const second=new SceneClock(()=>0);second.sample(state(0,{serverTimeMs:world+5}),0,10);assert.equal(second.sample(state(125,{serverTimeMs:world+1100}),1090,1110),'resync');
});
