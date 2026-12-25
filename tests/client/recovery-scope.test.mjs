import {test} from 'node:test';
import assert from 'node:assert/strict';
import {CatchUp} from '../../client/core/recovery.mjs';
import {Screen} from '../../client/core/screen.mjs';
import {SceneClock} from '../../client/core/clock.mjs';
import {StartGate} from '../../client/core/start-gate.mjs';

const window={sceneRev:4,fromMs:8220,toMs:9600,ready:true};
test('a reissued projection at the same revision and endpoint discards the old clock and old receipt',()=>{
 const c=new CatchUp();c.sync(window,4,{rev:4,scope:'previous',ms:9000},100,'previous');c.play(true,100);
 assert.equal(c.position(300),9200);
 const restored={...window,fromMs:8320,ready:false};
 c.sync(restored,4,{rev:4,scope:'previous',ms:9000},300,'restored');
 assert.equal(c.position(300),8320);assert.equal(c.moving,false);
 c.witnessed({rev:4,scope:'previous',ms:9600},'previous',320);
 assert.equal(c.position(320),8320);
 c.sync({...restored,ready:true},4,null,900,'restored');
 assert.equal(c.play(true,1000),8320);assert.equal(c.play(true,1400),8720);
 c.witnessed({rev:4,scope:'restored',ms:9600},'restored',1400);
 assert.equal(c.position(1400),9600);
});

test('a same-revision full Screen response must reset recovery even when the host reissued it in an action',t=>{
 const original=Object.getOwnPropertyDescriptor(globalThis,'document');
 Object.defineProperty(globalThis,'document',{value:{hidden:false},configurable:true});
 t.after(()=>{if(original)Object.defineProperty(globalThis,'document',original);else delete globalThis.document;});
 const noop=()=>{},n=performance.now(),role={role:'vera',character:'vera',holds:[],needsLoad:false,recovery:window};
 const state={phase:'playing',paused:true,pauseReasons:['recovery'],elapsedMs:9600,rev:41,sceneRev:4,sceneTag:'previous',scene:{id:'fixture',durationMs:16000},self:role};
 const c=new CatchUp();c.sync(window,4,{rev:4,scope:'previous',ms:9000},n-200,'previous');c.play(true,n-200);
 const sc=Object.assign(Object.create(Screen.prototype),{s:state,rev:4,showing:true,raf:1,prepared:true,localError:'',firstPresented:{rev:4,ms:9000},
  renderAck:{rev:4,scope:'previous',ms:9000},pendingPresent:{rev:4,scope:'previous',ms:9200},clock:new SceneClock(),catchUp:c,gate:new StartGate(),
  picture:{reset:noop},meter:{close:noop},mixer:{ready:false,stop:noop,disposeTake:noop,transition:noop},relay:{cue:null,reset:noop},captions:{clear:noop},inserts:{clear:noop},
  holdsInFlight:new Set(),markedCursor:()=>null,updateUI:noop,autoHold:noop,answersClear:noop});
 const next={...state,rev:42,sceneTag:'restored',self:{...role,needsLoad:true,recovery:{...window,fromMs:8320,ready:false}}};
 sc.accept(next,n);
 assert.equal(sc.renderAck,null);assert.equal(sc.pendingPresent,null);assert.equal(sc.catchUp.moving,false);
 assert.equal(sc.catchUp.position(performance.now()),8320,'new authority starts at its saved receipt, not the old projected clock');
});
