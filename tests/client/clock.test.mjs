import { test } from 'node:test';
import assert from 'node:assert/strict';
import { SceneClock, SnapshotAge, cuesAt, currentShot } from '../../client/core/clock.mjs';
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

test('a healthy high-RTT link is not arbitrarily capped at 200 ms',()=>{
 const a=new SnapshotAge(),e=1700000000000;
 assert.equal(a.estimate(e+450,0,900),450);
});
test('opposite one-way delays bracket an offset without assuming symmetric hops',()=>{
 const a=new SnapshotAge(),e=1700000000000;let age;
 for(let i=0;i<8;i++){const t=2000*i,up=i%2?40:650,down=i%2?650:40;
  age=a.estimate(e+t+up,t,t+up+down);}
 assert(Math.abs(age-650)<4);
});
test('a slow save is known elapsed time, not one half of network transit',()=>{
 const a=new SnapshotAge(),e=1700000000000;
 assert.equal(a.estimate(e+55,0,710,600),655);
 assert.equal(a.estimate(e+1000,1000,1000,600),0);
});
test('clock era changes cannot carry forward an old one-way estimate',()=>{
 const a=new SnapshotAge(),e=1700000000000;
 a.estimate(e+5,0,10); const age=a.estimate(e+4000+402,400,410);
 assert.equal(age,5);assert.equal(a.samples.length,1);
});
test('time spent waiting for committed GO is not modeled as wire latency',()=>{
 const a=new SnapshotAge(),e=1700000000000;
 assert.equal(a.estimate(e+455,0,510,0,400),55);
});

test('two local timer origins and oscillator drift stay aligned over two minutes',()=>{
 const epoch=1740000000000, offsets=[3000,78910], freq=[1.00012,.99988], clocks=[new SceneClock(),new SceneClock()];
 const local=(i,at)=>offsets[i]+freq[i]*at;
 let last=[0,0],maxAfterWarm=0,samples=0;
 for(let t=0;t<=120000;t+=500){
  for(let i=0;i<2;i++){
   const k=t/500,up=(i?[30,115,40,130]:[8,20,5,12])[k%4],down=(i?[125,37,110,30]:[10,7,17,5])[k%4];
   const recv=t+up+down,ret=clocks[i].sample(state(t+up,{rev:k,serverTimeMs:epoch+t+up}),local(i,t),local(i,recv));
   assert.notEqual(ret,'resync');assert(clocks[i].rate>=.93&&clocks[i].rate<=1.07);
  }
  const pos=clocks.map((c,i)=>c.position(local(i,t+300)));
  assert(pos.every((x,i)=>x>=last[i]));last=pos;
  if(t>6000){maxAfterWarm=Math.max(maxAfterWarm,Math.abs(pos[0]-pos[1]));samples++;}
 }
 assert(samples>210);assert(maxAfterWarm<8, String(maxAfterWarm));
});
