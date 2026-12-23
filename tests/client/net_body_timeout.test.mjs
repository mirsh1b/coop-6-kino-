import test from 'node:test';
import assert from 'node:assert/strict';
import {request} from '../../client/core/net.mjs';

// The response headers may arrive before the watchdog fires. JSON reading is
// still part of the same request; a truncated transport isn't malformed JSON.
test('deadline during response body is a transport timeout, not an invalid host',async t=>{
  let attempts=0;t.mock.method(globalThis,'fetch',async (_url,{signal})=>{
    attempts++;
    return {ok:true,status:200,json:()=>new Promise((_,reject)=>{
      const interrupted=()=>reject(new DOMException('Aborted','AbortError'));
      if(signal.aborted) interrupted(); else signal.addEventListener('abort',interrupted,{once:true});
    })};
  });
  await assert.rejects(request('state',undefined,20),e=>e.code==='connection'&&e.transport==='timeout');
  assert.equal(attempts,1);
});
test('a stream lost after headers is a network interruption, no automatic POST retry',async t=>{
  let attempts=0;t.mock.method(globalThis,'fetch',async ()=>{attempts++;return {ok:true,status:200,json:async()=>{throw new TypeError('network read interrupted')}}});
  await assert.rejects(request('action',{test:1}),e=>e.code==='connection'&&e.transport==='network');
  assert.equal(attempts,1);
});
test('a completed but malformed JSON body remains an invalid host response',async t=>{
  t.mock.method(globalThis,'fetch',async()=>new Response('not json',{status:200}));
  await assert.rejects(request('state'),e=>e.code==='invalid'&&e.status===200);
});
