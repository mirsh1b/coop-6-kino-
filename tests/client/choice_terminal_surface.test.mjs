// Exercise the real frame/receipt path with an observable in-memory stage.
// This regression is deliberately not a live High/Windows or acting claim.
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {Screen} from '../../client/core/screen.mjs';
import {Picture} from '../../client/core/picture.mjs';
import {promotePresentation} from '../../client/core/display-gate.mjs';

const noop=()=>{};
async function open(t,{receipt=23964,panel='choice-sheet',relay=false,scope='own',rev=4,covered=false,needsLoad=false,nowAt=24000}={}){
 const ui=new Map();const get=id=>{if(!ui.has(id))ui.set(id,{hidden:true,dataset:{}});return ui.get(id);};
 t.mock.method(globalThis,'requestAnimationFrame',()=>1);
 t.mock.method(globalThis.document,'getElementById',get);
 const canvas={hidden:false,width:1280,height:720,clientWidth:1280,clientHeight:720,dataset:{stageBackend:'software'}},el={hidden:true};
 let draws=0;const pic=new Picture({canvas,film:el,still:el,loader:async()=>({createStage:async()=>({preload:async()=>{},prepare:async()=>{},canRetainFrame:()=>true,draw:()=>{draws++;return true;}})})});
 const scene={durationMs:24000,shots:[{id:'one',kind:'stage',atMs:0,durationMs:24000}]};const self={role:'vera',needsLoad,submitted:panel==='choice-wait'};
 await pic.prepare(scene,self);pic.draw(receipt,{playing:true});assert.equal(draws,1);
 const ack=promotePresentation({ms:pic.presentation.ms,rev,scope},rev);
 const s={phase:'choice',sceneRev:4,sceneTag:'own',scene,paused:false,self};if(relay)s.decision={key:'fixture',relay:{}};
 const screen=Object.assign(Object.create(Screen.prototype),{s,firstPresented:{rev:4,scope,ms:0},picture:pic,prepared:true,showing:true,offline:false,catchUp:{active:false},gate:{},clock:{position:()=>nowAt},mixer:{update:noop},meter:{close:noop},relay:{update:noop,expression:()=>({speaker:null,mouth:0}),done:false},captions:{show:noop},inserts:{draw:noop},renderAck:ack,choiceAt:0});
 if(panel)get(panel).hidden=false;if(covered)get('hold').hidden=false;
 const frame=()=>Screen.prototype.frame.call(screen,performance.now());const pressure=()=>{const t=performance.now();pic.inputPriority.submitted(t-420,t);};
 return {screen,pic,draws:()=>draws,frame,pressure,get,ack,setTime:v=>{nowAt=v;}};
}
const globals=()=>{globalThis.requestAnimationFrame=()=>1;globalThis.document={hidden:false,getElementById:()=>null};};
for(const opt of [{receipt:23950,panel:'choice-sheet'},{receipt:23964,panel:'choice-wait'},{receipt:24000,panel:'choice-wait'}]){
 test(`admitted real ${opt.receipt}ms receipt with ${opt.panel} leaves time for two-seat input, never certifies another frame`,async t=>{
  globals();const o=await open(t,opt);o.frame();assert.equal(o.draws(),2,'submit the real exact final pose before retaining');assert.equal(o.pic.presentation.ms,24000);
  o.pressure();o.frame();assert.equal(o.draws(),2,'bounded software back-pressure applies');assert.equal(o.pic.presentation,null);assert.equal(o.screen.pendingPresent,null);assert.strictEqual(o.screen.renderAck,o.ack);
  o.setTime(23988);o.frame();assert.equal(o.draws(),3,'a different physical sample cannot reuse that surface');
 });
}
for(const [id,opt] of Object.entries({outside:{receipt:23949},wrongScope:{scope:'other'},staleRevision:{rev:3},covered:{covered:true},loading:{needsLoad:true},noPanel:{panel:null},privateVoice:{relay:true},futureReceipt:{receipt:24001}})){
 test(`choice wait cannot retain a surface for ${id}`,async t=>{globals();const o=await open(t,opt);o.frame();o.pressure();o.frame();assert.equal(o.draws(),3);assert.equal(o.screen.pendingPresent,null);});
}
