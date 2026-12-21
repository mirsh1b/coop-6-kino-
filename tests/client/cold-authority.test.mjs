import {test} from 'node:test';
import assert from 'node:assert/strict';
import {Screen} from '../../client/core/screen.mjs';
import {StartGate} from '../../client/core/start-gate.mjs';
import {SceneClock} from '../../client/core/clock.mjs';
import {SceneMixer} from '../../client/core/mixer.mjs';
import {CatchUp} from '../../client/core/recovery.mjs';
import {pollQuery} from '../../client/core/projection.mjs';

// The production accept + frame + mixer + outgoing cursor paths. No synthetic
// ACK, no dependency on an ever-running animation callback. An instrumented
// output records every actual AudioBufferSource.start argument.
function harness(){
 const originals=Object.fromEntries(['document','performance','requestAnimationFrame','innerWidth','innerHeight'].map(k=>[k,Object.getOwnPropertyDescriptor(globalThis,k)]));
 const nodes={},marks=[],sources=[],frames=[],holds=[];let now=1000;
 const set=(k,v)=>Object.defineProperty(globalThis,k,{value:v,configurable:true,writable:true});
 set('document',{hidden:false,getElementById(id){return nodes[id]??={hidden:true,open:false,dataset:{}};}});
 set('performance',{now:()=>now,mark(){},clearMarks(){},getEntriesByName:()=>[]});set('requestAnimationFrame',()=>1);set('innerWidth',640);set('innerHeight',360);
 const ctx={state:'running',get currentTime(){return now/1000;},createBufferSource(){let stopped=false;const node={playbackRate:{value:1,setTargetAtTime(){}},connect(){},disconnect(){},stop(){stopped=true;},start(when,offset,duration){sources.push({when,offset,duration,stopped:()=>stopped});}};return node;}};
 const mix=new SceneMixer({context:ctx,base:'http://127.0.0.1/'});Object.assign(mix,{key:'19:seated',ready:true,initialized:true,sends:Object.fromEntries(['speech','radio','ambience'].map(bus=>[bus,{gain:{setTargetAtTime(){}}}]))});
 const cue={id:'open',url:'http://127.0.0.1/own',atMs:0,durationMs:6000,bus:'radio'};mix.cues=[cue];mix.cache.set(cue.url,{buffer:{duration:6},stepMs:32,bins:new Float32Array(188)});
 const picture={draw(t,{playing}){frames.push([t,playing]);this.presentation={ms:t,kind:'still',width:640,height:360,seq:frames.length};return null;},cameras:()=>[]};
 const role={role:'denis',character:'denis',holds:[],needsLoad:false},state={sceneRev:19,rev:1,phase:'loading',scene:{id:'E04.S01',durationMs:46000,cues:[cue]},sceneTag:'seated',self:role,paused:true,pauseReasons:['loading'],elapsedMs:0};
 const sc=Object.assign(Object.create(Screen.prototype),{s:state,rev:19,raf:1,clock:new SceneClock(),catchUp:new CatchUp(),gate:new StartGate(),relay:{cue:null,update(){}},mixer:mix,prepared:true,firstPresented:{rev:19,ms:0},picture,renderAck:null,pendingPresent:null,updateUI(){},saveCursor(){},autoHold(reason,value,extra){holds.push([reason,value,extra]);},markedCursor(){return null;},meter:{close(){},frame(){}},captions:{show(){}},inserts:{draw(){}},preflightMetrics:{reset(){}},acked:true,localError:'',showing:true,frames:0,touched:now});sc.clock.sample(state,now,now);
 function snap(at,id,phase='loading',elapsedMs=0,mod={}){now=at;const p=id?{id,rev:19,fromMs:0,stage:'go',atServerMs:5000+(id==='revoked'?1350:at - Math.min(elapsedMs,50))}:null;const s={...state,rev:sc.s.rev+1,phase,elapsedMs,paused:phase==='loading',pauseReasons:phase==='loading'?['loading']:[],serverTimeMs:5000+at,startPlan:p,...mod};sc.accept(s,at);}
 function frame(at){now=at;sc.frame(at);const q=new URLSearchParams(pollQuery({previous:sc.s,displayed:sc.renderAck}));marks.push(Number(q.get('playedMs')||0));}
 return {sc,frames,holds,marks,mix,sources,snap,frame,finish(){for(const [k,v] of Object.entries(originals)){if(v)Object.defineProperty(globalThis,k,v);else delete globalThis[k];}}};
}
test('a revoked cold GO remains silent and still after its deadline; no earlier partial word is credited',()=>{const h=harness();try{
 h.snap(1100,'revoked');h.frame(1100);h.frame(1500);h.frame(1700);h.frame(3050);h.snap(3100,null);
 assert.equal(h.sources.length,0,'no AudioBufferSource is even armed for a revocable plan');
 assert.ok(h.frames.length>=3&&h.frames.every(([ms,moving])=>ms===0&&!moving),'a real rendered zero pose may remain; no speculative movement');
 assert.ok(h.marks.every(ms=>ms===0));assert.equal(h.mix.heard.size,0);
 h.snap(3200,'fresh');h.frame(3230);h.snap(3270,'fresh','playing',70);h.frame(3270);h.frame(3330);h.frame(3350);
 assert.equal(h.sources.length,1);assert.equal(h.sources[0].offset,0);assert.ok(h.sources[0].when>=3.270);assert.ok(h.frames.some(([ms,moving])=>ms>0&&moving));assert.ok(h.marks.at(-1)>0);
}finally{h.finish();}});
test('a clock deadline alone never gives the actor a moving pose or a positive outgoing playedMs',()=>{const h=harness();try{
 h.snap(1100,'revoked');for(const at of [1100,1400,1500,1710,2040])h.frame(at);
 assert.ok(h.frames.length>=4);assert.deepEqual(h.frames.map(([ms])=>ms),h.frames.map(()=>0));assert.ok(h.frames.every(([,moving])=>!moving));assert.ok(h.marks.every(ms=>ms===0));assert.equal(h.sc.renderAck,null);
}finally{h.finish();}});
test('late revocable GO never solicits a drift action during loading; confirmed late seat uses its own 1x recovery from zero',()=>{const h=harness();try{
 const p={stage:'go',rev:19,id:'revoked',fromMs:0,atServerMs:6350};h.snap(2100,'revoked','loading',0,{startPlan:p});h.frame(2200);h.frame(2750);
 assert.equal(h.holds.length,0);assert.equal(h.sources.length,0);assert.ok(h.marks.every(ms=>ms===0));
 h.snap(2800,'revoked','playing',700,{startPlan:p});assert.deepEqual(h.holds,[['drift',true,{startId:'revoked'}]]);h.frame(2810);assert.equal(h.sources.length,0);
 const self={...h.sc.s.self,recovery:{sceneRev:19,fromMs:0,toMs:700,ready:true}};h.snap(2900,null,'playing',700,{self,paused:true,pauseReasons:['recovery']});h.frame(2900);h.frame(2980);h.frame(2990);
 assert.equal(h.sources.length,1);assert.equal(h.sources[0].offset,0);assert.equal(h.sources[0].duration,.7);assert.ok(h.marks.at(-1)>0&&h.marks.at(-1)<=700);
}finally{h.finish();}});
test('an on-time proposal is not permission to skip a long delay before the first committed snapshot',()=>{const h=harness();try{
 h.snap(1100,'revoked');h.frame(1100);h.frame(2900);h.snap(3100,'revoked','playing',1750);h.frame(3120);
 assert.equal(h.sources.length,0);assert.ok(h.frames.every(([ms,moving])=>ms===0&&!moving));assert.ok(h.marks.every(ms=>ms===0));assert.deepEqual(h.holds,[['drift',true,{startId:'revoked'}]]);
}finally{h.finish();}});
