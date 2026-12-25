import {test} from 'node:test';
import assert from 'node:assert/strict';
import {stateRetryBudget,fastStateDeadline,restoredSeatView} from '../../client/core/net.mjs';

const live={phase:'playing',self:{role:'vera'},scene:{id:'s'},sceneTag:'original',sceneRev:4,rev:20};
const view={prepared:true,clock:{lastSample:500}};
const env={now:750,windowMs:1100,visible:true,online:true};
test('one read retry fits strictly within already-granted playback, never renews it',()=>{
 assert.equal(stateRetryBudget(live,view,env),850);
 assert.equal(stateRetryBudget(live,view,{...env,now:1500}),100);
 for(const now of [490,1521,3000,NaN])assert.equal(stateRetryBudget(live,view,{...env,now}),0);
 for(const state of [{phase:'choice'},{paused:true},{startPlan:{}},{self:{needsLoad:true}},{self:{recovery:{}}}])assert.equal(stateRetryBudget({...live,...state},view,env),0);
 for(const patch of [{prepared:false},{offline:true},{localError:'media'},{clock:{lastSample:500,stalled:true}}])assert.equal(stateRetryBudget(live,{...view,...patch},env),0);
 assert.equal(stateRetryBudget(live,view,{...env,online:false}),0);
 assert.equal(stateRetryBudget(live,view,{...env,visible:false}),0);
});
test('restored authority needs a full re-issued projection of the same seat, not just a lower revision',()=>{
 const restarted={...live,rev:18,sceneTag:'restored'};
 assert.equal(restoredSeatView(live,restarted),true);
 assert.equal(restoredSeatView(live,{...live,phase:'lobby',scene:null,rev:3}),true);
 for(const patch of [{sceneUnchanged:true},{scene:null},{sceneTag:'original'},{self:{role:'denis'}},{sceneTag:null},{sceneRev:5}])assert.equal(restoredSeatView(live,{...restarted,...patch}),false);
});

test('only an established fast link shortens the *first* read; a changed/slow link backs off',()=>{
 const good=[4,8,7].map(ms=>({ms,outcome:'ok'}));
 assert.equal(fastStateDeadline(450,good),240);
 assert.equal(fastStateDeadline(450,[...good,{ms:115,outcome:'ok'}]),350);
 for(const row of [{ms:150,outcome:'ok'},{ms:10,outcome:'network'},{ms:NaN,outcome:'ok'}])assert.equal(fastStateDeadline(450,[...good,row]),undefined);
 assert.equal(fastStateDeadline(NaN,good),undefined);assert.equal(fastStateDeadline(100,good),undefined);assert.equal(fastStateDeadline(450,good.slice(-2)),undefined);
});
