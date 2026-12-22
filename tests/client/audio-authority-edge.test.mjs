import {test} from 'node:test';
import assert from 'node:assert/strict';
import {Screen} from '../../client/core/screen.mjs';
import {SceneMixer} from '../../client/core/mixer.mjs';
import {SceneClock} from '../../client/core/clock.mjs';
import {CatchUp} from '../../client/core/recovery.mjs';
import {StartGate} from '../../client/core/start-gate.mjs';
// Exercise the real network-state listener without allowing a compositor beat.
// A delayed rAF must not leave the previous voice grant active after a host hold.
function bench(){
 const prevDoc=globalThis.document;globalThis.document={hidden:false};
 const drops=[],starts=[],sources=[];const ctx={state:'running',currentTime:3,createBufferSource(){const src={connect(){},disconnect(){},playbackRate:{value:1,setTargetAtTime(){}},start(...a){starts.push(a);},stop(){drops.push(src);}};sources.push(src);return src;}};
 const mixer=new SceneMixer({context:ctx,base:'http://127.0.0.1/'});Object.assign(mixer,{key:'19:own',ready:true,initialized:true,sends:Object.fromEntries(['radio','speech','ambience'].map(bus=>[bus,{gain:{setTargetAtTime(){}}}]))});
 const cue={id:'own',atMs:1000,durationMs:9100,bus:'radio',url:'/own-ticket'};mixer.cues=[cue];mixer.cache.set(cue.url,{buffer:{duration:9.1}});
 const t=performance.now(),role={role:'denis',character:'denis',holds:[],needsLoad:false},state={sceneRev:19,rev:350,phase:'playing',scene:{id:'E04.S01',durationMs:46000},sceneTag:'same-seat',self:role,paused:false,pauseReasons:[],elapsedMs:1900};
 const sc=Object.assign(Object.create(Screen.prototype),{s:state,rev:19,raf:1,renderAck:{rev:19,scope:'same-seat',ms:1900},clock:new SceneClock(),catchUp:new CatchUp(),gate:new StartGate(),relay:{cue:null},mixer,prepared:true,firstPresented:{rev:19,ms:0},updateUI(){},autoHold(){},preflightMetrics:{reset(){}},acked:true,localError:'',showing:true});sc.clock.sample(state,t,t);
 function accept(ready,lo=1900,hi=3000,reason=ready?'recovery':'manual'){
  const s={...state,rev:sc.s.rev+1,paused:true,pauseReasons:ready?['recovery']:['recovery',reason],elapsedMs:hi,self:{...role,recovery:{sceneRev:19,fromMs:lo,toMs:hi,ready}}};sc.accept(s,performance.now());
 }
 return {sc,ctx,mixer,starts,drops,sources,accept,done(){if(prevDoc===undefined)delete globalThis.document;else globalThis.document=prevDoc;}};
}
test('new unavailable recovery cancels the preceding unrestricted voice at the incoming state, not the next picture frame',()=>{const h=bench();try{
 h.mixer.update(1900,true);h.ctx.currentTime=3.225;h.accept(false);assert.equal(h.drops.length,1);assert.equal(h.mixer.nodes.size,0);
 h.ctx.currentTime=8.75;h.mixer.stop();assert.ok(Math.abs(h.mixer.heard.get('own@1000')-1.125)<1e-8);
}finally{h.done();}});
test('a ready replacement range never carries forward ordinary pre-scheduled audio; quiet until real recovery tick',()=>{const h=bench();try{
 h.mixer.update(1900,true);h.ctx.currentTime=3.125;h.accept(true);assert.equal(h.drops.length,1);assert.equal(h.starts.length,1);assert.equal(h.sc.catchUp.moving,false);
}finally{h.done();}});
test('unchanged genuinely moving grant survives all polls, explicit revocation freezes voice immediately',()=>{const h=bench();try{
 h.accept(true);const t=performance.now();h.sc.catchUp.play(true,t);h.mixer.update(1900,true,1,{untilMs:3000});h.ctx.currentTime=3.1;h.accept(true);assert.equal(h.drops.length,0);assert.equal(h.mixer.nodes.size,1);
 h.ctx.currentTime=3.25;h.accept(false);assert.equal(h.drops.length,1);assert.equal(h.starts.length,1);
}finally{h.done();}});

test('private choice radio freezes at the host pause update even without another animation frame',async()=>{
 const {PrivateRelay,authorizedRelay}=await import('../../client/core/relay.mjs');
 for(const own of [true,false]){
  const h=bench();try{
   const r=h.sc.relay=new PrivateRelay(h.mixer,{base:'http://127.0.0.1/',storage:{},fetcher:async()=>({ok:true,arrayBuffer:async()=>new ArrayBuffer(8)})});
   h.ctx.decodeAudioData=async()=>({duration:3});
   const line={id:'Q.C01.relay',key:'Q.C01',durationMs:3000,url:'/media/seat-local',bus:'radio'};
   const state={...h.sc.s,phase:'choice',decision:own?null:{key:'Q.C01',relay:line},self:{...h.sc.s.self,submitted:own,...(own?{relay:line}: {})}};
   const info=authorizedRelay(state);await r.prepare(state.sceneRev,state.self.role,info);r.update(true);
   h.ctx.currentTime+=.25;h.sc.accept(state,performance.now());
   assert.equal(h.drops.length,0,'ordinary poll does not split radio');
   h.sc.accept({...state,paused:true,pauseReasons:['manual']},performance.now());
   assert.equal(h.drops.length,1,'hold acts immediately');assert.equal(r.done,false);
   h.ctx.currentTime+=5;assert.equal(r.position(),250,'no inaudible progress while held');
   h.sc.accept(state,performance.now());r.update(true);assert.equal(h.starts.at(-1)[1],.25,'resume at the actual audible offset');
  }finally{h.done();}
 }
});
