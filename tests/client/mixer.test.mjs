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
 m.update(980,true);m.update(1050,true);m.update(1200,true);assert.equal(context.starts.length,1);assert.equal(context.starts[0][0],3.02);context.currentTime=3.27;assert.ok(m.expression(1250).mouth>.2);
 m.update(1450,false);m.update(1450,false);m.update(1450,true);assert.equal(context.starts.length,2);assert.equal(context.starts.at(-1)[1],.45);assert.equal(count,1);
 m.update(1900,true);context.currentTime+=.65;m.update(2100,true);assert.deepEqual(m.expression(2100),{speaker:null,mouth:0});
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

test('audio-thread progress survives a visual rewind: the suffix is neither repeated nor played early',async()=>{
 const ctx=fake(),m=new SceneMixer({context:ctx,base:root,fetcher:async()=>({ok:true,arrayBuffer:async()=>new ArrayBuffer(4)})});await m.unlock();
 const c={id:'a',atMs:1000,durationMs:1000,bus:'radio',url:'/m/abc'};await m.prepare(1,[c]);
 m.update(0,true);assert.equal(ctx.starts[0][0],4); // 1s ahead even when no frames can dispatch in between
 ctx.currentTime=4.75;m.stop();assert.equal(m.heard.get('a@1000'),.75);
 ctx.currentTime=6;m.update(1400,true);assert.ok(Math.abs(ctx.starts[1][0]-6.35)<.00001);assert.equal(ctx.starts[1][1],.75);assert.equal(ctx.starts[1][2],.25);
 ctx.currentTime=6.7;m.nodes.get('a@1000').source.onended();m.stop();m.update(1500,true);assert.equal(ctx.starts.length,2);
 await m.prepare(2,[c]);m.update(1370,true);assert.equal(ctx.starts.length,3);assert.ok(Math.abs(ctx.starts[2][1]-.37)<.00001);
});
test('cancelling an upcoming cue does not pretend the user heard it; all buses share -2dB headroom',async()=>{
 const ctx=fake(),links=[];ctx.createGain=()=>{const n={gain:{value:0,setTargetAtTime(){}},connect(dst){links.push([this,dst]);}};return n;};
 const m=new SceneMixer({context:ctx,base:root,fetcher:async()=>({ok:true,arrayBuffer:async()=>new ArrayBuffer(4)})});await m.unlock();
 assert.ok(Math.abs(m.master.gain.value-.794328)<.00001);assert.equal(links.filter(pair=>pair[1]===ctx.destination).length,1);assert.equal(links.filter(pair=>pair[1]===m.master).length,3);
 await m.prepare(2,[{id:'p',atMs:1000,durationMs:1000,bus:'speech',url:'/m/a'}]);m.update(0,true);ctx.currentTime=3.2;m.stop();m.update(0,true);assert.equal(ctx.starts[1][1],0);assert.equal(m.heard.size,0);
});
test('changing signed URLs in contiguous take projections retains the exact allowed bed, never speech',async()=>{
 const ctx=fake();ctx.decodeAudioData=async()=>({...buf,duration:135});const downloaded=[];const m=new SceneMixer({context:ctx,base:root,fetcher:async url=>{downloaded.push(url);return {ok:true,arrayBuffer:async()=>new ArrayBuffer(4)};}});await m.unlock();
 const take={id:'Q.T01',offsetMs:0,totalMs:135000};const fx={id:'ambient',fxId:'FX.11',atMs:0,durationMs:45000,bus:'ambience',holdBed:true,loop:true,url:'/media/allowed-a'};const voice={id:'s',lineId:'Q.L',atMs:40000,durationMs:1000,bus:'speech',url:'/media/voice'};
 await m.prepare(3,[fx,voice],null,{take,owner:'seat-A'});m.update(0,true);ctx.currentTime+=45;m.update(45000,false,1,{waiting:true});const active=m.longBed.source;
 const take2={...take,offsetMs:45000},fx2={...fx,url:'/media/renewed-for-same-seat'};m.transition({take:take2,cues:[fx2]},'seat-A');await m.prepare(4,[fx2],null,{take:take2,owner:'seat-A'});m.update(0,true);assert.equal(m.longBed.source,active);assert.equal(downloaded.length,2);assert.equal(m.cache.size,0);
 const other={...fx,fxId:'FX.10',url:'/media/common'};m.transition({take:take2,cues:[other]},'seat-A');assert.equal(m.longBed.source,null);assert.equal(m.longBed.buffer,null);await m.prepare(5,[other],null,{take:take2,owner:'seat-A'});m.alignTake({id:take.id,activeMs:57250});m.update(6000,true);assert.equal(ctx.starts.at(-1)[1],57.25);
 m.transition({cues:[]},'seat-A');assert.equal(m.longBed.id,null);assert.equal(m.longBed.buffer,null);
});

test('arming schedules from sample zero before a cold opening; withdrawing the offer cannot mark future samples as heard',async()=>{const ctx=fake(),m=new SceneMixer({context:ctx,base:root,fetcher:async()=>({ok:true,arrayBuffer:async()=>new ArrayBuffer(4)})});await m.unlock();await m.prepare(12,[{id:'early',atMs:350,durationMs:1000,bus:'radio',url:'/m/abc'}]);m.update(0,true,1,{leadMs:1500});assert.deepEqual(ctx.starts.at(-1),[4.85,0,1]);ctx.currentTime=4.2;m.stop();assert.equal(m.heard.size,0);m.update(0,true,1,{leadMs:1300});assert.ok(Math.abs(ctx.starts.at(-1)[0]-5.85)<1e-8);m.update(180,true);assert.equal(ctx.starts.length,2);});

test('opening speech drives the jaw from the actual source: a silent rewound prefix never mouths twice',async()=>{
 const {readFileSync}=await import('node:fs');
 const json=p=>JSON.parse(readFileSync(new URL('../../'+p,import.meta.url),'utf8'));
 const scene=json('story/episodes/E01.json').scenes['E01.S01'];
 const row=scene.cues.find(c=>c.lineId==='E01.L004');assert.equal(row.visibility,'both');
 const asset=json('audio/catalog.json')[row.lineId],cue={...row,...asset,url:'/media/allowed'};
 const ctx=fake();ctx.decodeAudioData=async()=>({...buf,duration:asset.durationMs/1000});
 const m=new SceneMixer({context:ctx,base:root,fetcher:async()=>({ok:true,arrayBuffer:async()=>new ArrayBuffer(8)})});
 await m.unlock();await m.prepare(1,[cue]);const zero=cue.atMs,quiet={speaker:null,mouth:0};
 m.update(zero,true);ctx.currentTime+=1.36;assert.ok(m.expression(zero+1360).mouth>.99);
 m.stop();m.update(zero+240,true,1,{untilMs:zero+1600});
 const node=m.nodes.get(`${cue.id}@${zero}`);assert.ok(Math.abs(node.when-ctx.currentTime-1.12)<1e-8);
 assert.deepEqual(m.expression(zero+240),quiet,'real audio source has not restarted; lips stay quiet');
 ctx.currentTime=node.when;const on=m.expression(zero+240);assert.equal(on.speaker,asset.speaker);
 assert.ok(on.mouth>.99,'sample the audible 1360ms vowel, not the rewound film clock');
 ctx.currentTime=node.when+.245;assert.deepEqual(m.expression(zero+400),quiet,'bounded recovery ended even if the compositor has not seen onended');
});
