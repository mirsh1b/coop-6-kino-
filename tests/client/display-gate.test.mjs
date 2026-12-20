import {test} from 'node:test';import assert from 'node:assert/strict';import {demandDrift,promotePresentation,mayRetainPose} from '../../client/core/display-gate.mjs';import {SceneClock} from '../../client/core/clock.mjs';
const base={sceneRev:1,phase:'playing',self:{role:'vera'},paused:false,scene:{durationMs:24000}};
test('lost hold during a previous release is requested again instead of hanging at the penultimate frame',()=>{
 let t=0;const c=new SceneClock(()=>t),s={...base,elapsedMs:23500};c.sample(s,0,0);c.holdAt(23833,20);let inFlight=true,requests=0;
 function reconcile(snapshot){c.sample(snapshot,t,t);if(demandDrift(c,snapshot)&&!inFlight)requests++;}
 t=300;reconcile({...s,elapsedMs:24000,endBarrier:true});assert.equal(requests,0);assert.equal(c.position(t),23833);
 inFlight=false;t=590;reconcile({...s,elapsedMs:24000,endBarrier:true});assert.equal(requests,1);assert.equal(c.position(t),23833);
 t=600;reconcile({...s,elapsedMs:24000,paused:true,self:{role:'vera',recovery:{fromMs:23833,toMs:24000}}});assert.equal(demandDrift(c,{...s,paused:true}),false);
 assert.equal(promotePresentation(null,1),null);assert.equal(promotePresentation({rev:1,ms:23833},1).ms,23833); // no guessed 24000
});
test('a temporary unobstructed badge can confirm an earlier real draw; a covered, offline, unloaded, stale or absent draw cannot',()=>{const p={rev:4,ms:23966};assert.equal(promotePresentation(p,4),p);for(const opts of [{hidden:true},{covered:true},{needsLoad:true},{offline:true}])assert.equal(promotePresentation(p,4,opts),null);assert.equal(promotePresentation(null,4),null);assert.equal(promotePresentation(p,5),null);});

test('retention requires a genuine same-revision role-scoped displayed cursor',()=>{
 const first={rev:4,scope:'denis',ms:0},end={rev:4,scope:'denis',ms:24000};
 assert.equal(mayRetainPose(null,first,4,'denis',0),true);assert.equal(mayRetainPose(end,null,4,'denis',24000),true);
 for(const args of [[null,null,4,'denis',24000],[end,first,3,'denis',0],[end,first,4,'vera',0],[end,null,4,'denis',23500],[end,null,4,'denis',NaN]])assert.equal(mayRetainPose(...args),false);
});
