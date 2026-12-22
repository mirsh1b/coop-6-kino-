import {test} from 'node:test';
import assert from 'node:assert/strict';
import {Picture} from '../../client/core/picture.mjs';import {Screen} from '../../client/core/screen.mjs';import {pollQuery} from '../../client/core/projection.mjs';
const noop=()=>{};
async function setup(t,loading=false){
 const original=new Map();const put=(key,value)=>{original.set(key,Object.getOwnPropertyDescriptor(globalThis,key));Object.defineProperty(globalThis,key,{value,configurable:true,writable:true});};
 t.after(()=>{for(const [k,v] of original){if(v)Object.defineProperty(globalThis,k,v);else delete globalThis[k];}});
 const nodes=new Map();const get=id=>{if(!nodes.has(id))nodes.set(id,{hidden:true,open:false,dataset:{}});return nodes.get(id);};
 const callbacks=[],actions=[],log=[];let paused=false,reloads=0;
 put('document',{hidden:false,getElementById:get});put('location',{reload:()=>{reloads++;}});put('requestAnimationFrame',fn=>(callbacks.push(fn),callbacks.length));put('innerWidth',32);put('innerHeight',18);
 const c=Object.assign(new EventTarget(),{dataset:{},width:32,height:18,clientWidth:32,clientHeight:18,hidden:false}),node={hidden:true};
 const shot={id:'present',kind:'stage',atMs:0,durationMs:1000},scene={durationMs:1000,shots:[shot],cues:[]};
 const state={phase:loading?'loading':'playing',sceneRev:4,sceneTag:'own',scene,paused:loading,elapsedMs:loading?0:72,self:{role:'vera',holds:[],needsLoad:loading}};
 const sc=Object.assign(Object.create(Screen.prototype),{showing:true,prepared:true,rev:4,s:state,raf:1,hasPicture:true,frames:0,firstPresented:loading?null:{rev:4,scope:'own',ms:0},cancel:new AbortController(),
  catchUp:{active:false,witnessed:noop,play:(moving)=>{if(!moving)log.push('stop catchup');}},gate:{},clock:{position:()=>100,rate:1,lastSample:performance.now()},
  mixer:{context:{state:'running'},ready:true,update:noop,expression:()=>({speaker:null,mouth:0}),stop:()=>log.push('stop audio')},
  relay:{update:noop,hold:()=>log.push('hold relay')},meter:{close:noop,frame:noop},preflightMetrics:{draw:noop,considered:noop},captions:{show:noop},inserts:{draw:noop},
  holdsInFlight:new Set(),saveCursor:()=>log.push('save witnessed'),updateUI:()=>log.push('show'),action:async a=>actions.push(a),renderAck:{rev:4,scope:'own',ms:52},acked:false,localError:'',lastFrame:0});
 const p=new Picture({canvas:c,still:node,film:node,onStageInterrupted:e=>sc.interruptStage(e),loader:async()=>({createStage:async()=>({preload:async()=>{},prepare:async()=>{},draw:()=>{log.push('real draw');return true;},contextLost:()=>paused,canRetainFrame:()=>!paused})})});sc.picture=p;await p.prepare(scene,state.self);
 return {p,c,sc,state,callbacks,actions,log,get,paused:v=>{paused=v;},reloads:()=>reloads};
}
test('lost native context between submit and the following compositor beat cannot become a presentation; no automatic recovery on restoration',async t=>{
 const h=await setup(t);h.sc.frame(performance.now());assert.equal(h.sc.pendingPresent.ms,100);assert.equal(h.sc.renderAck.ms,52);
 // The native GL flag can precede DOM delivery. The actual Screen.frame entry must reject the pending stamp before promotion.
 h.paused(true);h.sc.frame(performance.now());assert.equal(h.sc.renderAck.ms,52);assert.equal(h.sc.pendingPresent,null);assert.equal(h.sc.prepared,false);assert.equal(h.sc.firstPresented,null);
 assert.equal(h.actions.filter(x=>x.type==='hold'&&x.reason==='media'&&x.value===true).length,1);assert.ok(h.log.includes('stop audio'));
 h.c.dispatchEvent(new Event('webglcontextlost'));h.paused(false);h.c.dispatchEvent(new Event('webglcontextrestored'));
 // Continue legitimate host polls; neither a restore event nor an active host phase restarts the broken screen.
 const held={...h.state,paused:true,pauseReasons:['media'],self:{...h.state.self,holds:['media']}};
 for(let i=0;i<3;i++){h.sc.accept(held,performance.now());h.sc.frame(performance.now());}
 assert.equal(h.sc.renderAck.ms,52);assert.equal(new URLSearchParams(pollQuery({displayed:h.sc.renderAck,previous:held})).get('playedMs'),'52');
 assert.equal(h.actions.some(x=>x.type==='loaded'||x.type==='arm'||x.type==='hold'&&x.value===false),false);assert.equal(h.reloads(),0);
 h.sc.overlayMode='stage-interrupted';await h.sc.onOverlay();assert.equal(h.reloads(),1,'only the explicit reopen button hands off to the ordinary fresh-document flow');
});
test('loss invalidates a queued opening at zero even if its scheduled compositor callback runs after restoration',async t=>{
 const h=await setup(t,true);h.sc.drawPreflight();assert.ok(h.sc.preflight);assert.equal(h.sc.preflight.afterBeat,false);
 h.c.dispatchEvent(new Event('webglcontextlost'));assert.equal(h.sc.preflight,null);for(const cb of h.callbacks.splice(0))cb(performance.now());
 h.c.dispatchEvent(new Event('webglcontextrestored'));await h.sc.signalLoaded();assert.equal(h.sc.heldZero,null);assert.equal(h.sc.firstPresented,null);assert.equal(h.sc.prepared,false);
 assert.equal(h.actions.some(x=>x.type==='loaded'||x.type==='arm'),false);assert.equal(h.reloads(),0);
});
