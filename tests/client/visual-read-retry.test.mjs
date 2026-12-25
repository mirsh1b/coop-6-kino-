import test from 'node:test';
import assert from 'node:assert/strict';
import {stageTransfers} from '../../assets/visual/stage_retirement.mjs';

test('a transient visual media GET retries its exact URL once, and only while its scope is live',async t=>{
 const oldFetch=globalThis.fetch;t.after(()=>globalThis.fetch=oldFetch);
 const retry=stageTransfers(2000,1);t.after(()=>retry.close());retry.setScope(new AbortController().signal);
 for(const initial of [new TypeError('network reset'),new Response('',{status:503})]){
  const calls=[];globalThis.fetch=async (url,options)=>{calls.push([url,options.credentials]);if(calls.length===1){if(initial instanceof Error)throw initial;return initial;}return new Response('{"ok":1}');};
  assert.deepEqual(await retry.read('/media/this-opaque-grant','json','траектория'),{ok:1});
  assert.deepEqual(calls,[['/media/this-opaque-grant','same-origin'],['/media/this-opaque-grant','same-origin']]);
 }
 let calls=0;globalThis.fetch=async()=>{calls++;throw new TypeError('still down');};
 await assert.rejects(retry.read('/media/first','blob','изображение'),/still down/);assert.equal(calls,2);
});
test('revoked/missing grants, explicit HTTP backoff and malformed track do not retry',async t=>{
 const oldFetch=globalThis.fetch;t.after(()=>globalThis.fetch=oldFetch);
 const retry=stageTransfers(2000,1);t.after(()=>retry.close());
 for(const make of [()=>new Response('',{status:403}),()=>new Response('',{status:404}),()=>new Response('',{status:429}),
                    ()=>new Response('',{status:503,headers:{'retry-after':'90'}}),()=>new Response('not a track')]){
  let calls=0;globalThis.fetch=async()=>{calls++;return make();};await assert.rejects(retry.read('/media/grant','json','траектория'));assert.equal(calls,1);
 }
});
test('changing scope, aborting projection or closing stage cancels pending retry promptly, without another request',async t=>{
 const oldFetch=globalThis.fetch;t.after(()=>globalThis.fetch=oldFetch);
 for(const why of ['scope','abort','close']){
  const retry=stageTransfers(2000,1500),client=new AbortController();retry.setScope(client.signal);
  let calls=0;globalThis.fetch=async()=>{calls++;throw TypeError('dropped transfer');};
  const before=Date.now(),job=retry.read('/media/old','blob','изображение');
  await new Promise(r=>setTimeout(r,10));if(why==='scope')retry.setScope(new AbortController().signal);else if(why==='abort')client.abort();else retry.close();
  await assert.rejects(job);assert.equal(calls,1);assert.ok(Date.now()-before<1000);retry.close();
 }
});
