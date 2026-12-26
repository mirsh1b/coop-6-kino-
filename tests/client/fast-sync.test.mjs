import {test} from 'node:test';
import assert from 'node:assert/strict';
import {pollDelay} from '../../client/core/net.mjs';
import {Screen} from '../../client/core/screen.mjs';
import {ModelBytes,Picture} from '../../client/core/picture.mjs';
import {StartGate} from '../../client/core/start-gate.mjs';

test('poll faster around a cut, loading, drift or GO, back off when offline',()=>{
 const play={phase:'playing',self:{},scene:{durationMs:5000},elapsedMs:300};
 for(const change of [{elapsedMs:4900},{phase:'loading'},{pauseReasons:['drift']},{startPlan:{}}]){
  assert.ok(pollDelay({...play,...change})<=60);
 }
 assert.ok(pollDelay(play)>100);
 assert.ok(pollDelay(play,true)>100);
});

test('an armed seat can start at zero on a slightly late first GO, never beyond the drift budget',()=>{
 for(const elapsedMs of [95,410]){
  const gate=new StartGate(),plan={rev:4,id:'p',fromMs:0};
  const s={sceneRev:4,serverTimeMs:1000,phase:'loading',self:{},startPlan:{...plan,stage:'offer'}};
  gate.inspect(s,0);gate.armed=true;
  const go={...s,phase:'playing',elapsedMs,serverTimeMs:1160+elapsedMs,startPlan:{...plan,stage:'go',atServerMs:1160}};
  gate.inspect(go,160+elapsedMs);assert.equal(gate.release(go),elapsedMs<=400);
 }
});

test('superseded loaded response cannot block a fresh presentation forever',async t=>{
 const descriptor=Object.getOwnPropertyDescriptor(globalThis,'document');
 globalThis.document={hidden:false};t.after(()=>{if(descriptor)Object.defineProperty(globalThis,'document',descriptor);else delete globalThis.document;});
 const sc=Object.assign(Object.create(Screen.prototype),{rev:2,prepared:true,firstPresented:{rev:2,ms:0},
  mixer:{context:{state:'running'}},s:{self:{needsLoad:true}},action:async()=>{}});
 await sc.signalLoaded();assert.equal(sc.acked,false);assert.equal(sc.firstPresented,null);
 sc.firstPresented={rev:2,ms:0};sc.action=async()=>{sc.s.self.needsLoad=false;};
 await sc.signalLoaded();assert.equal(sc.acked,true);
});

test('model reuse is bounded, refreshes recent entries and ends on reset',()=>{
 const cache=new ModelBytes(8),data=new ArrayBuffer(4);
 cache.put('a',data);cache.put('b',data);cache.get('a');cache.put('c',data);
 assert.equal(cache.get('b'),undefined);assert.equal(cache.get('a'),data);
 cache.put('big',new ArrayBuffer(9));assert.equal(cache.bytes,8);
 const p=new Picture({canvas:{},still:{},film:{}});p.modelBytes=cache;
 p.reset();assert.equal(p.modelBytes,null);
});
