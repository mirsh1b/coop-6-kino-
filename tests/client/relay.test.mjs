import {test} from 'node:test';import assert from 'node:assert/strict';import {PrivateRelay} from '../../client/core/relay.mjs';
function kit(){let map={};const storage={getItem:k=>map[k],setItem:(k,v)=>map[k]=v,removeItem:k=>delete map[k]};const starts=[];const context={state:'running',currentTime:3,decodeAudioData:async()=>({duration:2}),createBufferSource:()=>({connect(){},disconnect(){},stop(){},start(t,off){starts.push(off);}})};const mx={context,ready:true,sends:{speech:{},radio:{}}};const opts={base:'http://localhost:5199',fetcher:async()=>({ok:true,arrayBuffer:async()=>new ArrayBuffer(8)}),storage};return {map,context,mx,opts,starts};}
const d={scope:'stable-projection',key:'K1',relay:{id:'r9',url:'/media/a',durationMs:2000,bus:'radio',text:'Приватная тестовая строка'}};
test('ordered private relay plays once per authorized seat and resumes after manual pause',async()=>{const {context,mx,opts,starts,map}=kit(),r=new PrivateRelay(mx,opts);await r.prepare(4,'vera',d);r.update(true);r.update(true);assert.deepEqual(starts,[0]);context.currentTime+=.55;r.update(false);assert.ok(Math.abs(r.elapsed-550)<.001);r.update(true);assert.ok(Math.abs(starts[1]-.55)<.001);assert.doesNotMatch(JSON.stringify(map),/Приватная|media|r9/);r.source.onended();r.update(true);assert.equal(starts.length,2);assert.ok(r.done);});
test('refresh never stores raw private text or token and does not inherit from the other seat',async()=>{const {context,mx,opts,starts}=kit();const r=new PrivateRelay(mx,opts);await r.prepare(7,'denis',d);r.update(true);context.currentTime+=.7;r.hold();const reload=new PrivateRelay(mx,opts);await reload.prepare(7,'denis',d);reload.update(true);assert.equal(starts.at(-1),.7);const other=new PrivateRelay(mx,opts);await other.prepare(7,'vera',d);other.update(true);assert.equal(starts.at(-1),0);});
test('missing confirmed sound cannot be declared heard',async()=>{const {mx,opts}=kit(),r=new PrivateRelay(mx,opts);await assert.rejects(r.prepare(2,'vera',{key:'x',relay:{id:'x',durationMs:1000}}));assert.ok(r.error);assert.equal(r.done,false);});
test('only delivered first-person or directed relay is selected, using its decision key, never ticket identity',async()=>{
 const {authorizedRelay}=await import('../../client/core/relay.mjs');const relay={id:'Q.01.relay',url:'/media/a',speaker:'vera',envelope:[0,255,0,0],envelopeHz:4,durationMs:2000};
 assert.equal(authorizedRelay({phase:'playing',self:{submitted:true,relay}}),null);assert.equal(authorizedRelay({phase:'choice',self:{submitted:false,relay},decision:{key:'Q.01',options:[]}}),null);
 const self=authorizedRelay({phase:'choice',self:{submitted:true,relay}});assert.equal(self.key,'Q.01');assert.ok(self.own);assert.equal(authorizedRelay({phase:'choice',self:{},decision:{key:'Q.01',relay}}).own,false);
 const {context,mx,opts}=kit(),r=new PrivateRelay(mx,opts);await r.prepare(3,'vera',self);r.update(true);context.currentTime+=.25;assert.deepEqual(r.expression(),{speaker:'vera',mouth:1});r.hold();assert.deepEqual(r.expression(),{speaker:null,mouth:0});
});

test('fresh page on a restarted host does not skip a newly issued relay with the old scene number',async()=>{
 const {authorizedRelay}=await import('../../client/core/relay.mjs');
 const {mx,opts,starts,map}=kit();
 const state=sceneTag=>({sceneRev:4,sceneTag,phase:'choice',self:{role:'vera'},decision:d});
 async function open(state){const r=new PrivateRelay(mx,opts);await r.prepare(state.sceneRev,state.self.role,authorizedRelay(state));return r;}
 const first=await open(state('scope-old'));first.update(true);first.source.onended();
 const reload=await open(state('scope-old'));assert.ok(reload.done,'same hosted scene keeps the completed mark');
 const next=await open(state('scope-new'));assert.equal(next.done,false,'new hosted scene must not inherit completion');
 next.update(true);assert.equal(starts.at(-1),0);
 assert.doesNotMatch(JSON.stringify(map),/Приватная|media|r9/);
});
test('unscoped legacy resume mark does not skip newly issued radio',async()=>{
 const {authorizedRelay}=await import('../../client/core/relay.mjs');const {mx,opts,starts}=kit();
 opts.storage.setItem('p52.relay.offset',JSON.stringify({rev:4,role:'vera',ms:2000}));
 const r=new PrivateRelay(mx,opts);
 await r.prepare(4,'vera',authorizedRelay({sceneTag:'now',phase:'choice',self:{role:'vera'},decision:d}));
 r.update(true);assert.deepEqual(starts,[0]);
});

test('a hanging authorized relay cannot keep both ballots waiting forever or mark it heard',async()=>{
 const {context,mx,opts,starts}=kit();mx.trackTimeoutMs=25;
 let complete;context.decodeAudioData=()=>new Promise(resolve=>{complete=resolve;});
 const r=new PrivateRelay(mx,opts);
 await assert.rejects(r.prepare(4,'vera',d), /время/);
 assert.equal(r.loading,false);assert.equal(r.done,false);assert.ok(r.error);
 complete({duration:2});await Promise.resolve();r.update(true);
 assert.equal(r.buffer,null);assert.deepEqual(starts,[]);
 // The ordinary user Retry can reopen the same grant successfully.
 r.reset(false);context.decodeAudioData=async()=>({duration:2});
 await r.prepare(4,'vera',d);r.update(true);assert.deepEqual(starts,[0]);
});
test('switching scenes aborts a hung relay immediately without a false new-scene error',async()=>{
 const {context,mx,opts,starts}=kit();let began;
 const entered=new Promise(resolve=>{began=resolve;});
 context.decodeAudioData=()=>{began();return new Promise(()=>{});};
 const r=new PrivateRelay(mx,opts),job=r.prepare(4,'vera',d);
 await entered;r.reset(true);await job;r.update(true);
 assert.equal(r.error,null);assert.equal(r.loading,false);assert.equal(r.buffer,null);assert.deepEqual(starts,[]);
});
