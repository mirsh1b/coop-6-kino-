import {test} from 'node:test';
import assert from 'node:assert/strict';
import {pollDelay} from '../../client/core/projection.mjs';
import {Picture} from '../../client/core/picture.mjs';

test('poll quickly for release and the last displayed frames but back off on disconnect',()=>{
 const s={phase:'playing',elapsedMs:1000,scene:{durationMs:4000}};
 assert.equal(pollDelay(s),160);
 assert.equal(pollDelay({...s,elapsedMs:3700}),40);
 assert.equal(pollDelay({...s,phase:'loading'}),55);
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
