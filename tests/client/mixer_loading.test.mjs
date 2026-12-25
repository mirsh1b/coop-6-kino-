import test from 'node:test';
import assert from 'node:assert/strict';
import {SceneMixer} from '../../client/core/mixer.mjs';

const base='http://127.0.0.1:3852/',url='/media/issued';
const voice={id:'voice',atMs:0,durationMs:600,bus:'speech',url,speaker:'r'};
const ok=()=>({ok:true,arrayBuffer:async()=>new ArrayBuffer(8)});
const decoded=()=>({duration:1,sampleRate:1000,getChannelData:()=>new Float32Array(1000)});
const setup=(fetcher,decode=async()=>decoded(),trackTimeoutMs=1000)=>{
  const m=new SceneMixer({base,context:{decodeAudioData:decode},fetcher,trackTimeoutMs});
  m.initialized=true;return m;
};

test('a stalled response body is cancelled, not acknowledged; a fresh attempt succeeds',async()=>{
  let stuck=true,io;
  const m=setup(async(_url,{signal})=>{io=signal;return stuck?{ok:true,arrayBuffer:()=>new Promise(()=>{})}:ok();},undefined,30);
  await assert.rejects(m.prepare('a',[voice]),/время загрузки/);
  assert.equal(io.aborted,true);assert.equal(m.cues.length,0);assert.equal(m.cache.size,0);
  stuck=false;await m.prepare('a',[voice]);assert.equal(m.cues.length,1);assert.equal(m.cache.size,1);
});

test('superseding a stuck decode in the same scene cannot poison the replacement cache',async()=>{
  let pending,decoding,first=true;const decodingStarted=new Promise(r=>decoding=r);
  const old=decoded(),replacement=decoded();
  const m=setup(async()=>ok(),()=>{if(!first)return Promise.resolve(replacement);first=false;decoding();return new Promise(r=>pending=r);});
  const firstPrepare=m.prepare('a',[voice]);await decodingStarted;
  const rejected=assert.rejects(firstPrepare,{name:'AbortError'});
  await m.prepare('a',[voice]);await rejected;pending(old);await Promise.resolve();
  assert.equal(m.cache.get(new URL(url,base).href).buffer,replacement);
});

test('a failed asset cancels a stalled sibling without presenting partial audio',async()=>{
  let siblingSignal,notify;const began=new Promise(r=>notify=r);
  const m=setup(async(u,{signal})=>{
    if(u.endsWith('/broken')){await began;return {ok:false};}
    siblingSignal=signal;notify();return new Promise(()=>{});
  });
  await assert.rejects(m.prepare('failed',[{...voice,url:'/media/broken'},{...voice,url:'/media/stalled'}]),/звуковую/);
  assert.equal(siblingSignal.aborted,true);assert.equal(m.cues.length,0);
});

test('skip PCM work for room tone and authored visemes; build fallback once even for a reused URL',async()=>{
  let scans=0,loads=0;
  const buffer={...decoded(),getChannelData(){scans++;return new Float32Array(1000);}};
  const m=setup(async()=>{loads++;return ok();},async()=>buffer);
  const authored={...voice,envelope:[0,80,0],envelopeHz:10};
  const room={...voice,id:'room',bus:'ambience',url:'/media/room'};
  await m.prepare('a',[authored,room]);
  assert.equal(scans,0);assert.equal(loads,2);
  await m.prepare('b',[room,authored,voice]);assert.equal(scans,1);assert.equal(loads,2);
  await m.prepare('c',[voice]);assert.equal(scans,1);assert.equal(loads,2);
});

test('only advancing audio bytes renew inactivity, regardless of total download time',async t=>{
  t.mock.timers.enable({apis:['setTimeout']});
  let stream;const m=setup(async()=>new Response(new ReadableStream({start(c){stream=c;}})),undefined,100);
  const loaded=m.prepare('slow',[voice]);
  for(let i=0;i<6;i++){await new Promise(r=>setImmediate(r));t.mock.timers.tick(80);stream.enqueue(new Uint8Array([0]));}
  stream.close();await loaded;assert.equal(m.cues.length,1);
  const another=m.prepare('stalled',[{...voice,url:'/media/other'}]);
  const rejected=assert.rejects(another,/время загрузки/);
  await new Promise(r=>setImmediate(r));t.mock.timers.tick(80);stream.enqueue(new Uint8Array(0));
  await new Promise(r=>setImmediate(r));t.mock.timers.tick(21);
  await rejected;stream.close();assert.equal(m.cues.length,0);
});

test('retry a dropped read once; do not retry an HTTP denial or bad decoded audio',async()=>{
  for(const failure of ['headers','body','http','decode','repeated']){
    let calls=0,decodes=0;
    const m=setup(async()=>{
      calls++;
      if(failure==='http')return {ok:false,status:403};
      if(failure==='repeated'||calls===1&&failure==='headers')throw new TypeError('network');
      if(calls===1&&failure==='body')return {ok:true,arrayBuffer:async()=>{throw new TypeError('truncated');}};
      return ok();
    },async()=>{decodes++;if(failure==='decode')throw new TypeError('bad source');return decoded();});
    if(['headers','body'].includes(failure)){
      await m.prepare(failure,[voice]);assert.equal(calls,2);assert.equal(decodes,1);assert.equal(m.cues.length,1);
    }else{
      await assert.rejects(m.prepare(failure,[voice]));assert.equal(calls,failure==='repeated'?2:1);assert.equal(m.cues.length,0);
    }
  }
});
