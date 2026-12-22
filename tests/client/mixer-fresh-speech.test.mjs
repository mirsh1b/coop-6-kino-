import {test} from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';import {createHash} from 'node:crypto';
import {SceneMixer} from '../../client/core/mixer.mjs';
// Metadata from the real ordinary two-seat cue. No output device or scene rendering in this test.
const raw=JSON.parse(fs.readFileSync(new URL('../../story/episodes/E01.json',import.meta.url)));const original=raw.scenes['E01.S02A'].cues.find(q=>q.id==='E01.S02A.Q004');assert.deepEqual([original.atMs,original.lineId,original.visibility,original.bus],[13800,'E01.L010','both','speech']);
const row=JSON.parse(fs.readFileSync(new URL('../../audio/catalog.json',import.meta.url)))['E01.L010'];assert.equal(createHash('sha256').update(fs.readFileSync(new URL('../..'+row.url,import.meta.url))).digest('hex'),row.sha256);
const c={...original,durationMs:row.durationMs,url:row.url};const key=c.id+'@'+c.atMs;
const near=(x,y)=>assert(Math.abs(x-y)<1.e-7,`${x} != ${y}`);
function graph(cues=[c]){const src=[],ctx={state:'running',currentTime:10,createBufferSource(){let s={stops:[],starts:[],playbackRate:{value:1,setTargetAtTime(){}},connect(){},disconnect(){},stop(at){this.stops.push(at??ctx.currentTime);},start(...a){this.starts.push(a);}};src.push(s);return s;}};
 const m=new SceneMixer({context:ctx});m.ready=m.initialized=true;m.cues=cues;m.sends={speech:{},radio:{},ambience:{gain:{setTargetAtTime(){}}}};for(const q of cues)m.cache.set(q.url,{buffer:{duration:q.durationMs/1000}});return {src,ctx,m};}
test('stalled ordinary callback cannot play an entire shared word past the 1100ms fresh clock; exact suffix preserved',()=>{
 const {m,ctx,src}=graph();m.syncSpeechClock?.(true);m.update(13120,true);assert.equal(src.length,1);near(src[0].starts[0][0],10.68);
 const start=src[0].starts[0],natural=start[0]+start[2],stop=Math.min(natural,src[0].stops.at(-1)??Infinity);near(stop-start[0],.420);
 ctx.currentTime=20;src[0].onended();near(m.heard.get(key),.420);m.syncSpeechClock(false);m.update(14220,false);m.update(13800,true,1,{untilMs:14220});assert.equal(src.length,1);
 m.syncSpeechClock(true);m.update(14220,true);assert.equal(src.length,2);near(src[1].starts[0][1],.420);near(src[1].starts[0][2],4.776);
});
test('a stopped spoken source cannot drive lips while its onended callback is queued',()=>{
 const cue={...c,speaker:'anton',envelopeHz:2,envelope:Array(30).fill(255)};
 const {m,ctx,src}=graph([cue]);m.syncSpeechClock(true);m.update(cue.atMs,true);
 const node=m.nodes.get(key),stop=node.speechStop;
 assert.equal(src.length,1);ctx.currentTime=stop-.001;
 assert.deepEqual(m.expression(),{speaker:'anton',mouth:1});
 for(const t of [stop,stop+.01]){ctx.currentTime=t;assert.ok(node.source);assert.deepEqual(m.expression(),{speaker:null,mouth:0});}
});
test('regular polls extend the SAME Web Audio source to natural end; no repeated starts, no dropout at 270 ms cadence',()=>{
 const {m,ctx,src}=graph();m.syncSpeechClock(true);m.update(13120,true);let ends=[];
 for(let t=.27;t<6;t+=.27){ctx.currentTime=10+t;assert.equal(m.syncSpeechClock(true),false);m.update(13120+t*1000,true);assert.equal(src.length,1);ends.push(src[0].stops.at(-1));}
 assert(ends.every((e,i)=>!i||e>=ends[i-1]));near(ends.at(-1),10.68+5.196);ctx.currentTime=17;src[0].onended();near(m.heard.get(key),5.196);
});
test('late accepted update cannot overwrite pending ended receipt or call stop twice on a dead source',()=>{
 const {m,ctx,src}=graph();m.syncSpeechClock(true);m.update(13120,true);const callback=src[0].onended;ctx.currentTime=18;assert.equal(m.syncSpeechClock(true),true);near(m.heard.get(key),.42);callback();near(m.heard.get(key),.42);assert.equal(m.speechMiss,false);
});
test('no future cue scheduled past a stale clock; authorized recovery retains its full finite end, not the ordinary budget',()=>{
 const {m,ctx,src}=graph();m.syncSpeechClock(true);m.update(12500,true);assert.equal(src.length,0);ctx.currentTime=19;m.syncSpeechClock(false);m.update(12500,true,1,{untilMs:15500});assert.equal(src.length,1);near(src[0].starts[0][2],1.7);assert.equal(src[0].stops.length,0);
});
test('an already scheduled original private contact/ambience is not mistaken for expired speech',()=>{
 const one={...c,id:'effect',lineId:undefined,fxId:'FX.55',durationMs:52,bus:'ambience'};const {m,src}=graph([one]);m.syncSpeechClock(true);m.update(13120,true);assert.equal(src.length,1);assert.equal(src[0].stops.length,0);near(src[0].starts[0][2],.052);
});

import {Screen} from '../../client/core/screen.mjs';import {SceneClock} from '../../client/core/clock.mjs';import {CatchUp} from '../../client/core/recovery.mjs';import {StartGate} from '../../client/core/start-gate.mjs';
test('real Screen.accept after the missed deadline asks the host for existing drift recovery; never invents an ACK, never bypasses the held grant',t=>{
 const {m,ctx,src}=graph(),orig={};for(const k of ['document','performance'])orig[k]=Object.getOwnPropertyDescriptor(globalThis,k);
 Object.defineProperty(globalThis,'document',{value:{hidden:false},configurable:true});Object.defineProperty(globalThis,'performance',{value:{now:()=>ctx.currentTime*1000},configurable:true});
 t.after(()=>{for(const [k,d]of Object.entries(orig)){if(d)Object.defineProperty(globalThis,k,d);else delete globalThis[k];}});
 const self={role:'vera',character:'vera',holds:[],needsLoad:false},state={sceneRev:19,rev:1,phase:'playing',scene:{id:'E01.S02A',durationMs:22000,cues:[c]},sceneTag:'own',self,paused:false,pauseReasons:[],elapsedMs:13120};
 const actions=[],screen=Object.assign(Object.create(Screen.prototype),{s:state,rev:19,raf:1,renderAck:{rev:19,scope:'own',ms:13120},clock:new SceneClock(),catchUp:new CatchUp(),gate:new StartGate(),relay:{cue:null},mixer:m,prepared:true,firstPresented:{rev:19,ms:0},picture:{},updateUI(){},autoHold(...a){actions.push(a);},preflightMetrics:{reset(){}},acked:true,localError:'',showing:true});
 let rev=1;const snap=(elapsedMs,opts={})=>screen.accept({...state,elapsedMs,rev:rev++,serverTimeMs:100000+ctx.currentTime*1000,...opts},ctx.currentTime*1000);
 snap(13120);assert.equal(src.length,1);ctx.currentTime=16;snap(19120);assert.deepEqual(actions,[['drift',true]]);assert.equal(screen.clock.stalled,true);assert.equal(screen.renderAck.ms,13120);near(m.heard.get(key),.42);assert.equal(src.length,1);
 ctx.currentTime=17;const rc={sceneRev:19,fromMs:13120,toMs:14220,ready:true};snap(14220,{paused:true,pauseReasons:['recovery'],self:{...self,recovery:rc}});assert.equal(screen.catchUp.active,true);m.update(13120,true,1,{untilMs:14220});assert.equal(src.length,1);
 ctx.currentTime=18;snap(14220);assert.equal(screen.catchUp.active,false);assert.equal(src.length,2);near(src[1].starts[0][1],.42);assert.equal(screen.renderAck.ms,13120);
});

test('a word deferred beyond the old live deadline is not silently discarded by a late ordinary poll; quiet intervals do not hold',()=>{
 const {m,ctx,src}=graph();m.syncSpeechClock(true,12500);m.update(12500,true);assert.equal(src.length,0);ctx.currentTime=16;assert.equal(m.syncSpeechClock(true,17000),true);assert.equal(m.heard.size,0);
 const q=graph();q.m.syncSpeechClock(true,10000);q.m.update(10000,true);q.ctx.currentTime=12;assert.equal(q.m.syncSpeechClock(true,12000),false);
});
