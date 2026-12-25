// Isolated structural test: a drawable memory surface, deterministic compositor
// beats and two independent Screen objects. No GPU, footage, or real-scene claim.
import readline from 'node:readline';
import {Picture} from '../../client/core/picture.mjs';
import {Screen} from '../../client/core/screen.mjs';
import {CatchUp} from '../../client/core/recovery.mjs';
import {pollQuery} from '../../client/core/projection.mjs';
import {promotePresentation} from '../../client/core/display-gate.mjs';
const seats=new Map(),quiet=()=>{},ui=new Map();
globalThis.document={hidden:false,getElementById(id){if(!ui.has(id))ui.set(id,{hidden:true,dataset:{},textContent:''});return ui.get(id);}};
globalThis.requestAnimationFrame=()=>1;globalThis.innerWidth=800;globalThis.innerHeight=450;
const answer=x=>console.log(JSON.stringify(x));
for await(const line of readline.createInterface({input:process.stdin})){
 const q=JSON.parse(line);
 if(q.cmd==='open'){
  const c={hidden:false,width:800,height:450,clientWidth:800,clientHeight:450,dataset:{}},n={hidden:true};
  const seat={count:0};
  const pic=new Picture({canvas:c,film:n,still:{hidden:true},loader:async()=>({createStage:async()=>({prepare:async()=>{},preload:async()=>{},canRetainFrame:()=>true,draw:()=>{seat.count++;return true;}})})});
  const scene={id:'fixture',durationMs:6000,shots:[{id:'one',kind:'stage',atMs:0,durationMs:6000}]};
  await pic.prepare(scene,{role:q.role});
  seat.screen=Object.assign(Object.create(Screen.prototype),{
   s:{phase:'playing',paused:true,sceneRev:q.rev,sceneTag:q.scope,scene,self:{role:q.role,needsLoad:false}},ready:true,rev:q.rev,
   picture:pic,prepared:true,showing:true,offline:false,catchUp:new CatchUp(),gate:{},lastMarkAt:Infinity,
   clock:{stalled:false,position:()=>0},meter:{close:quiet,frame:quiet},mixer:{update:quiet,expression:()=>({speaker:null,mouth:0})},
   inserts:{draw:quiet},captions:{show:quiet},relay:{update:quiet},touched:0,frames:0
  });seats.set(q.role,seat);answer({ok:true});continue;
 }
 const seat=seats.get(q.role),s=seat.screen;
 const mark=()=>{const p=s.picture.presentation;if(!p)throw Error('no real fixture submission');return {rev:s.rev,scope:s.s.sceneTag,ms:p.ms};};
 if(q.cmd==='draw'){
  s.picture.draw(q.at,{forceFinalFrame:true});s.renderAck=promotePresentation(mark(),s.rev);
 }else if(q.cmd==='prepare-recovery'){
  // A preflight reached the parked endpoint while a transition/cover lost its
  // playable receipt. Never substitute this witness for a host-confirmable ACK.
  s.picture.draw(q.rec.toMs,{forceFinalFrame:true});s.firstPresented=mark();
  s.s.self.recovery=q.rec;s.catchUp.sync(q.rec,s.rev,s.renderAck,0,s.s.sceneTag);s.catchUp.play(true,0);
 }else if(q.cmd==='queue-visible'){
  s.picture.draw(q.at,{forceFinalFrame:true});s.pendingPresent=mark();
 }else if(q.cmd==='enter'){
  s.s.self.recovery=q.rec;s.catchUp.sync(q.rec,s.rev,s.renderAck,0,s.s.sceneTag);s.catchUp.play(true,0);
 }else if(q.cmd==='beat'){
  Screen.prototype.frame.call(s,q.now);
 }else throw Error('unknown fixture command');
 const sent=new URLSearchParams(pollQuery({fresh:false,forceFull:false,previous:s.s,displayed:s.renderAck}));
 answer({sentMs:Number(sent.get('playedMs')),scopeMatches:sent.get('ackTag')===s.s.sceneTag,pendingMs:s.pendingPresent?.ms??null,physicalMs:s.picture.lastSubmitted?.time??null,submits:seat.count});
}
