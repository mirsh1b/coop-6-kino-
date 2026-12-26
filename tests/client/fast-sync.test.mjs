import {test} from 'node:test';
import assert from 'node:assert/strict';
import {pollDelay} from '../../client/core/projection.mjs';
import {Picture} from '../../client/core/picture.mjs';

test('poll quickly for release and the last displayed frames but back off on disconnect',()=>{
 const s={phase:'playing',elapsedMs:1000,scene:{durationMs:4000}};
 assert.equal(pollDelay(s),160);
 assert.equal(pollDelay({...s,elapsedMs:3700}),20);
 assert.equal(pollDelay({...s,phase:'loading'}),20);
 assert.equal(pollDelay({...s,paused:true,pauseReasons:['drift']}),55);
 assert.equal(pollDelay({...s,paused:true,pauseReasons:['manual']}),270);
 assert.equal(pollDelay({...s,phase:'loading'},true),270);
});

test('load up to three stage shots together and activate only after all are ready',async()=>{
 let active=0,peak=0,done=0;
 const stage={
  async preload(){peak=Math.max(peak,++active);await new Promise(resolve=>setImmediate(resolve));active--;done++;},
  async prepare(d){assert.equal(done,7);assert.equal(d.shotId,'0');}
 };
 const picture=new Picture({canvas:{},still:{},film:{},loader:async()=>({createStage:async()=>stage})});
 const shots=Array.from({length:7},(_,i)=>({id:String(i),kind:'stage',atMs:i*1000,durationMs:1000}));
 await picture.prepare({shots,durationMs:7000},{role:'vera'});
 assert.equal(peak,3);
 assert.equal(done,7);
});
import {SceneBuffer} from '../../client/core/projection.mjs';
import {readGeometry} from '../../assets/visual/stage.mjs';

test('late assets never delay first pose, nearest incomplete deadline controls hold',async()=>{
 const b=new SceneBuffer(new AbortController().signal),started=[];
 let release;
 const slow=new Promise(resolve=>{release=resolve;});
 await b.load([8000,20000,0,5000].map(at=>({at,value:at})),async at=>{
  started.push(at);if(at===8000)await slow;
 });
 assert.deepEqual(started,[0,5000]);
 const done=b.run();await Promise.resolve();
 assert.deepEqual(started,[0,5000,8000,20000]);
 assert.equal(b.low(5499),false);assert.equal(b.low(5500),true);
 release();await done;assert.equal(b.low(8000),false);
});
test('retiring a grant cancels queued reads',async()=>{
 const c=new AbortController(),b=new SceneBuffer(c.signal);
 await b.load([{at:7000,value:1}],()=>assert.fail('stale ticket'));
 c.abort();await b.run();
});
test('source geometry is reused across rotated URLs only with a matching key',async t=>{
 let requests=0;
 t.mock.method(globalThis,'fetch',async()=>({ok:true,arrayBuffer:async()=>new ArrayBuffer(++requests)}));
 const cache=new Map(),first=await readGeometry('/a','seat-a',cache);
 assert.equal(await readGeometry('/b','seat-a',cache),first);
 assert.notEqual(await readGeometry('/c','seat-b',cache),first);
 assert.equal(requests,2);
});
