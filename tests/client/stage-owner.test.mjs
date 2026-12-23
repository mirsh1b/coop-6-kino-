import {test} from 'node:test';
import assert from 'node:assert/strict';
import {Picture} from '../../client/core/picture.mjs';
const wait=()=>new Promise(r=>setImmediate(r));
function deferred(){let resolve,reject;const promise=new Promise((yes,no)=>{resolve=yes;reject=no;});return {promise,resolve,reject};}
const el=()=>({hidden:false,width:32,height:18,dataset:{}});
const role={role:'vera'},cut=(name,...others)=>({id:name,durationMs:1000,shots:[name,...others].map((id,i)=>({id,atMs:0,durationMs:1000,cameraId:i?'denis':'vera',kind:'stage'}))});
function harness(){const openings=[],loads=[],events=[];
 const loader=()=>{const q=deferred();loads.push(q);return q.promise;};
 const api={createStage:()=>{const q=deferred(),id=openings.length;openings.push(q);events.push('create:'+id);return q.promise;}};
 const stages=new Map();const makeStage=id=>{const s={preload:async d=>events.push('load:'+id+':'+d.shotId),prepare:async d=>events.push('select:'+id+':'+d.shotId),draw:()=>true,dispose:()=>events.push('dispose:'+id)};stages.set(id,s);return s;};
 const p=new Picture({canvas:el(),film:el(),still:el(),loader});return {p,loads,api,openings,makeStage,stages,events};}
const settled=p=>p.then(()=>null,e=>e);
test('overlapping authorized prepares share one renderer, and a reset during import cannot create an obsolete renderer',async()=>{
 const h=harness();const stale=settled(h.p.prepare(cut('old'),role));h.p.reset();
 const newer=settled(h.p.prepare(cut('first'),role)),latest=settled(h.p.prepare(cut('last'),role));
 await wait();assert.equal(h.loads.length,2,'stale import is detached; new opens single-flight');
 h.loads[0].resolve(h.api);await wait();assert.equal(h.openings.length,0,'closed import cannot allocate on the canvas');
 h.loads[1].resolve(h.api);await wait();assert.equal(h.openings.length,1);
 h.openings[0].resolve(h.makeStage(0));assert.equal((await stale)?.name,'AbortError');assert.equal((await newer)?.name,'AbortError');assert.equal(await latest,null);
 assert.equal(h.p.stage,h.stages.get(0));assert.deepEqual(h.events,['create:0','load:0:last','select:0:last']);h.p.reset();assert.equal(h.events.at(-1),'dispose:0');
});
test('old async factory is disposed before another renderer may construct on the same canvas, even across a second reset',async()=>{
 const h=harness();const old=settled(h.p.prepare(cut('old'),role));await wait();h.loads[0].resolve(h.api);await wait();assert.equal(h.openings.length,1);
 h.p.reset();const middle=settled(h.p.prepare(cut('middle'),role));h.p.reset();const fresh=settled(h.p.prepare(cut('new'),role));await wait();
 // The fresh import may start early, but no second constructor may run until the old factory has resolved and disposed its renderer.
 for(const q of h.loads)q.resolve(h.api);await wait();assert.deepEqual(h.events,['create:0']);
 h.openings[0].resolve(h.makeStage(0));await wait();for(const q of h.loads)q.resolve(h.api);await wait();assert.deepEqual(h.events,['create:0','dispose:0','create:1']);
 h.openings[1].resolve(h.makeStage(1));assert.equal((await old)?.name,'AbortError');assert.equal((await middle)?.name,'AbortError');assert.equal(await fresh,null);
 assert.deepEqual(h.events,['create:0','dispose:0','create:1','load:1:new','select:1:new']);assert.equal(h.p.stage,h.stages.get(1));
});
test('rejected open can retry, and a delayed camera failure does not poison a newer completed picture',async()=>{
 const changes=deferred();const p=new Picture({canvas:el(),film:el(),still:el(),loader:(()=>{let attempt=0;return async()=>({createStage:async()=>{
   if(!attempt++)throw Error('real renderer creation failed');return {preload:async()=>{},prepare:async d=>{if(d.shotId==='delayed')await changes.promise;},draw:()=>true,dispose(){}};}});})()});
 await assert.rejects(p.prepare(cut('failed'),role),/creation failed/);await p.prepare(cut('old','delayed'),role);
 p.nextCamera(100);p.draw(100,{playing:true});await wait();await p.prepare(cut('fresh'),role);
 changes.reject(Error('old deferred model failed'));await wait();assert.equal(p.problem,null);assert.equal(p.current.id,'fresh');
 p.draw(200,{playing:true});assert.equal(p.presentation.ms,200);
});
test('a late chapter retires the previous High world before allocating, not on ordinary adjacent shots or a continuous take',async()=>{
 const events=[],release=deferred();let count=0;
 const p=new Picture({canvas:el(),film:el(),still:el(),loader:async()=>({createStage:async()=>{const id=++count;events.push('create:'+id);return {preload:async()=>{},prepare:async()=>{},draw:()=>true,dispose(){events.push('dispose:'+id);return id===1?release.promise:Promise.resolve();}}}})});
 await p.prepare({...cut('A'),chapter:'E01'},role);
 await p.prepare({...cut('B'),chapter:'E01',take:{id:'shared'}},role);
 await p.prepare({...cut('C'),chapter:'E02',take:{id:'shared'}},role);
 assert.deepEqual(events,['create:1']);
 const next=p.prepare({...cut('D'),chapter:'E03'},role);await wait();
 assert.deepEqual(events,['create:1','dispose:1']);release.resolve();await next;
 assert.deepEqual(events,['create:1','dispose:1','create:2']);assert.equal(p.current.id,'D');
 p.reset();
});
