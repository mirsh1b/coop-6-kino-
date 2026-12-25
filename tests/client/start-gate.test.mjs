import {test} from 'node:test';import assert from 'node:assert/strict';import {StartGate} from '../../client/core/start-gate.mjs';
const event=(stage,id='x',at=11500,extra={})=>({sceneRev:8,phase:'loading',paused:false,serverTimeMs:10000,self:{needsLoad:false},startPlan:stage?{stage,id,rev:8,fromMs:0,atServerMs:at}:null,...extra});
test('GO computes a stable advisory deadline; elapsed wall time alone cannot release either output',()=>{const c=new StartGate();assert.equal(c.inspect(event('offer'),100,10),'offer-new');assert.equal(c.inspect(event('go'),130,30),'go');assert.equal(c.due,1600);assert.equal(c.release(event('go')),false);assert.equal(c.queued,false);assert.equal(c.inspect(event('go'),2200,500),'go');assert.equal(c.due,1600);assert.equal(c.inspect(event(null,'',0,{phase:'playing'}),2201),'none');});
test('a late first GO must play the missing beginning at real time, never from a positive offset',()=>{const c=new StartGate();assert.equal(c.inspect(event('go','late',10000),2300,80),'late');assert.equal(c.release(event('go','late',10000,{phase:'playing',elapsedMs:80})),false);assert.equal(c.inspect(event('go','late',10000),2600,10),'late');});
test('a revoked deadline or a replacement offer invalidates queued sound, and only this revision is accepted',()=>{const c=new StartGate();c.inspect(event('go'),200,0);assert.equal(c.inspect(event(null),300),'cancel');assert.equal(c.due,null);c.inspect(event('go','a'),300,0);assert.equal(c.inspect(event('offer','b'),400),'offer-new');assert.equal(c.due,null);assert.equal(c.inspect(event('go','b',12000,{sceneRev:9}),1000),'cancel');});
test('a host wall clock correction cannot shift the negotiated monotonic deadline',()=>{
 const c=new StartGate(),s=event('go','x',11500);
 s.serverTimeMs+=3600000;s.startPlan.untilGoMs=400;
 assert.equal(c.inspect(s,100,20),'go');assert.equal(c.due,480);
 assert.equal(c.release(s),false); // still only a proposal
});
