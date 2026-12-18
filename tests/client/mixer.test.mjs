import {test} from 'node:test';import assert from 'node:assert/strict';
import {SceneMixer,localMedia,envelope} from '../../client/core/mixer.mjs';
const root='http://127.0.0.1:5200/';
const pcm=Float32Array.from({length:1000},(_,i)=>i<500?Math.sin(i)*.15:0);
const buf={duration:1,sampleRate:1000,getChannelData:()=>pcm};
const fake=()=>{let starts=[];const param=()=>({value:0,setTargetAtTime(){}});return {starts,state:'running',currentTime:3,destination:{},decodeAudioData:async()=>buf,createGain:()=>({gain:param(),connect(){},disconnect(){}}),createBufferSource:()=>({playbackRate:param(),connect(){},disconnect(){},stop(){},start(...args){starts.push(args);}})};};
test('local authenticated sources only; amplitude follows silence',()=>{assert.equal(localMedia('/m/123',root),root+'m/123');for(const url of ['https://elsewhere.test/voice','data:audio/x,00','http://name:pass@127.0.0.1:5200/r']) assert.throws(()=>localMedia(url,root));const {bins}=envelope(buf);assert.ok(bins[3]>.3);assert.equal(bins.at(-1),0);});
test('camera cuts and polls do not restart an utterance, pause resumes at correct in-clip offset',async()=>{
 let count=0;const context=fake();const m=new SceneMixer({context,base:root,fetcher:async()=>{count++;return {ok:true,arrayBuffer:async()=>new ArrayBuffer(4)}}});
 await m.unlock();const cues=[{id:'a',atMs:1000,url:'/m/abc',bus:'radio',durationMs:1000,speaker:'r'}];await m.prepare(1,cues);
 m.update(980,true);m.update(1050,true);m.update(1200,true);assert.equal(context.starts.length,1);assert.equal(context.starts[0][0],3.02);assert.ok(m.expression(1250).mouth>.2);
 m.update(1450,false);m.update(1450,false);m.update(1450,true);assert.equal(context.starts.length,2);assert.equal(context.starts.at(-1)[1],.45);assert.equal(count,1);
 m.update(1900,true);m.update(2100,true);assert.deepEqual(m.expression(2100),{speaker:null,mouth:0});
});
test('a missing cue prevents loaded acknowledgement instead of substituting silence',async()=>{
 const m=new SceneMixer({context:fake(),base:root,fetcher:async()=>({ok:false})});await m.unlock();await assert.rejects(m.prepare(2,[{url:'/absent.ogg'}]),/звуковую/);
});

test('only an explicitly permitted ambient bed loops during a long choice; speech retains natural rate',async()=>{
 const context=fake();const m=new SceneMixer({context,base:root,fetcher:async()=>({ok:true,arrayBuffer:async()=>new ArrayBuffer(4)})});await m.unlock();
 const c={id:'fx',fxId:'FX.02',atMs:0,durationMs:8000,bus:'ambience',loop:true,holdBed:true,url:'/m/room'};
 const voice={id:'line',atMs:0,durationMs:1000,bus:'speech',url:'/m/voice',speaker:'r',envelope:[0,255,0,0],envelopeHz:4};await m.prepare(3,[c,voice]);m.update(250,true,1.065);assert.equal(m.nodes.get('line@0').speed,1);assert.equal(m.expression(250).mouth,1);
 m.update(8000,false,1,{waiting:true,idleMs:250});assert.ok(m.bed);const count=context.starts.length;m.update(8000,false,1,{waiting:true,idleMs:12000});assert.equal(context.starts.length,count);m.update(8000,false);assert.equal(m.bed,null);
 await m.prepare(4,[{...voice,holdBed:true,loop:true}]);m.update(1000,false,1,{waiting:true,idleMs:1000});assert.equal(m.bed,null);
});
