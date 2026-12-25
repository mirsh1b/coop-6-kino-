import test from 'node:test';
import assert from 'node:assert/strict';
import {Picture} from '../../client/core/picture.mjs';

async function setup(backend='software'){
 const calls=[],moves=[],canvas={dataset:{stageBackend:backend},width:320,height:180,clientWidth:320,clientHeight:180,
  animate(keyframes){const movement={keyframes,cancel(){this.cancelled=true;}};moves.push(movement);return movement;}
 };
 const shot={id:'p',kind:'stage',atMs:0,durationMs:2000},scene={id:'scene',shots:[shot],durationMs:2000};
 const me={role:'vera',character:'vera',holds:[],needsLoad:false},state={scene,sceneTag:'ours',sceneRev:8,phase:'playing',self:me,paused:true,pauseReasons:['connection','loading']};
 const pic=new Picture({canvas,film:{},still:{},loader:async()=>({createStage:async()=>({preload:async()=>{},prepare:async()=>{},canRetainFrame:()=>true,draw:(time,ctx)=>{calls.push({time,ctx});return true;}})})});
 await pic.prepare(scene,me);pic.draw(781.1,{playing:true});const ack={scope:'ours',rev:8,ms:781};
 return{pic,me,state,scene,shot,ack,calls,moves,canvas};
}
test('real in-play witness required; software animates the visible canvas only and neither its story receipt nor film runs ahead',async()=>{
 const x=await setup();assert.equal(x.pic.drawPeerAmbient(x.state,x.ack,100),null);x.pic.noteWitness(x.ack);const seq=x.pic.sequence;
 assert.equal(x.pic.drawPeerAmbient(x.state,x.ack,100),x.shot);
 for(const t of [300,600,1100])assert.equal(x.pic.drawPeerAmbient(x.state,x.ack,t),x.shot);
 assert.equal(x.moves.length,1);assert.equal(x.moves[0].keyframes[0].transform,'scale(1)');assert.equal(x.calls.length,1,'no expensive GPU resubmission');assert.equal(x.pic.sequence,seq);assert.equal(x.pic.presentation,null);
 x.pic.draw(802,{playing:true});assert.equal(x.moves[0].cancelled,true);assert.equal(x.pic.presentation.ms,802);
});

test('hardware idle changes breathing but samples the exact proved shot/scene/take position without claiming another frame',async()=>{
 const x=await setup('hardware');x.pic.noteWitness(x.ack);const seq=x.pic.sequence;
 for(const t of [100,120,350,490])x.pic.drawPeerAmbient(x.state,x.ack,t);
 const idle=x.calls.filter(c=>c.ctx.waiting);assert.ok(idle.length>1);assert.ok(idle.at(-1).ctx.idleMs>0);
 for(const c of idle){assert.equal(c.time,781.1);assert.equal(c.ctx.sceneTimeMs,781.1);assert.equal(c.ctx.takeTimeMs,781.1);}
 assert.equal(x.pic.sequence,seq);assert.equal(x.pic.presentation,null);
});

test('recovery, own pause or loading, stale scope/role/revision, reduced motion and insert cannot use ambient presentation',async()=>{
 for(const mute of [
  x=>{x.state.phase='loading'},x=>{x.me.manualPause=true},x=>{x.state.pauseReasons.push('manual')},x=>{x.me.needsLoad=true},
  x=>{x.me.recovery={ready:true}},x=>{x.me.holds=['media']},x=>{x.state.sceneTag='other'},x=>{x.state.sceneRev=9},
  x=>{x.state.self={...x.me,role:'denis'}},x=>{x.state.self={...x.me,character:'other'}},x=>{x.pic.reducedMotion={matches:true}},
  x=>{x.shot.insert={kind:'phone'}},x=>{x.canvas.isConnected=false},x=>{x.pic.pendingKey='unprepared'},x=>{x.canvas.width=200}
 ]){
  const x=await setup();x.pic.noteWitness(x.ack);mute(x);assert.equal(x.pic.drawPeerAmbient(x.state,x.ack,100),null);assert.equal(x.moves.length,0);
 }
});

test('end barrier owes the actual terminal frame before any local idle; never round an early receipt up to the end',async()=>{
 const x=await setup();x.pic.noteWitness(x.ack);Object.assign(x.state,{paused:false,pauseReasons:[],endBarrier:true});
 assert.equal(x.pic.drawPeerAmbient(x.state,x.ack,5),null);x.pic.draw(2000,{playing:true,forceFinalFrame:true});
 const tail={...x.ack,ms:2000};x.pic.noteWitness(tail);assert.equal(x.pic.drawPeerAmbient(x.state,tail,10),x.shot);assert.equal(x.pic.presentation,null);
});
