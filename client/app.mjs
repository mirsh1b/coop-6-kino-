import {PollCadence} from './core/poll-cadence.mjs';
import {PollHealth} from './core/poll-health.mjs';
import {expandProjection,pollQuery} from './core/projection.mjs';
import {Screen} from './core/screen.mjs';import {Lobby} from './core/lobby.mjs';import {request,isNewer,stateRetryBudget,fastStateDeadline,restoredSeatView} from './core/net.mjs';import {SceneMixer,SPEECH_FRESH_MS} from './core/mixer.mjs';
const $=id=>document.getElementById(id), mixer=new SceneMixer();let snapshot=null,fresh=true,forceFull=false,halt=false,publicAt=0,lastSent=-Infinity,wireGeneration=0,accepted=0;
async function callAction(action){if(halt)return;const time=performance.now(),g=wireGeneration;const s=await request('action',action);if(g===wireGeneration)accept(s,time);return s;}
const screen=new Screen({mixer,action:callAction}),health=new PollHealth();
const cadence=new PollCadence();
Object.defineProperty(globalThis,'p52PollHealth',{value:()=>health.read(screen),configurable:true});
const lobby=new Lobby({
 join:async(nick,role)=>{await mixer.unlock();if(halt)return;const t=performance.now();const s=await request('join',{protocol:1,nick,role});if(halt)return;wireGeneration++;accept(s,t);await callAction({type:'ready',value:true});},
 ready:async value=>{if(value)await mixer.unlock();await callAction({type:'ready',value});},
 leave:async()=>{await request('action',{type:'leave'});if(!halt)forgetSeat();}
});
function forgetSeat(){
 wireGeneration++;snapshot=null;fresh=true;forceFull=false;lastSent=-Infinity;publicAt=0;
 screen.close();lobby.seat(null);$('lobby').hidden=false;$('screen').hidden=true;
}
function accept(s,sent,uncontestedRead=false){
 if(halt||!isNewer(null,s,sent,lastSent))return;
 const rebound=uncontestedRead&&restoredSeatView(snapshot,s);
 if(!rebound&&!isNewer(snapshot,s,sent,lastSent))return;
 const full=expandProjection(s,snapshot);if(!full){forceFull=true;return;}
 if(rebound){wireGeneration++;screen.close();}
 s=full;accepted++;forceFull=false;snapshot=s;lastSent=sent;if(!lobby.online)lobby.status(true);const outside=s.phase!=='lobby';if(!outside)lobby.seat(s);$('lobby').hidden=outside;$('screen').hidden=!outside;
 screen.accept(s,sent);
}
function retryBudget(){return stateRetryBudget(snapshot,screen,{now:performance.now(),windowMs:SPEECH_FRESH_MS,
 visible:!document.hidden,online:navigator.onLine!==false});}
async function readState(){
 let retryMs=0;
 for(;;){
  const sent=performance.now(),g=wireGeneration,observed=accepted;
  const query=pollQuery({fresh,forceFull,previous:snapshot,displayed:screen.renderAck});
  const deadline=retryMs||(!fresh&&!forceFull?fastStateDeadline(retryBudget(),health.recent):undefined);
  const entry=health.open(query,{deadlineMs:deadline,retry:!!retryMs});
  try{
   const s=await request('state?'+query,undefined,deadline);
   health.finish(entry,g===wireGeneration?'ok':'obsolete');
   if(!halt&&g===wireGeneration){fresh=false;accept(s,sent,accepted===observed);}
   return;
  }catch(e){
   health.finish(entry,e.transport||e.code||'error');
   // A concurrent successful join/action already proved newer authority. An
   // older error (including a 401) cannot disconnect that seat or its peer.
   if(halt||g!==wireGeneration||accepted!==observed)return;
   if(e.status===401){if(snapshot)forgetSeat();fresh=false;return;}
   if(!retryMs&&e.transport&&!fresh&&!forceFull){
    retryMs=retryBudget();
    if(retryMs)continue;
   }
   lobby.status(false);
   if(snapshot&&snapshot.phase!=='lobby'){
    // Retain the actual displayed cursor. A prolonged loss still takes the
    // shared recovery path; never mint a fresh seat, frame or clock sample.
    if(!screen.offline)wireGeneration++;screen.lost();forceFull=true;
   }else if(!snapshot)lobby.error(e.message);
   return;
  }
 }
}
async function poll(){if(halt)return;const sent=performance.now();await readState();
 if(halt)return;
 if((!snapshot||snapshot.phase==='lobby')&&(performance.now()>=publicAt||!lobby.online)){
  const g=wireGeneration,observed=accepted;publicAt=performance.now()+1200;try{const p=await request('lobby');if(!halt&&g===wireGeneration&&accepted===observed){lobby.public(p);lobby.status(true);}}catch(e){if(!halt&&g===wireGeneration&&accepted===observed){lobby.status(false);lobby.error(e.message);}}
 }
 if(!halt)setTimeout(poll,cadence.next(snapshot,sent,performance.now(),screen.offline));
}
// A history-cached document can outlive its seat or an entire host session.
// Mask the *whole* old document before freezing. Use the normal clean boot
// on Back/Forward, not a second poll loop sharing old ballots, media or timers.
// Ordinary tab/background or network recovery is unchanged.
window.addEventListener('pagehide',e=>{
 halt=true;wireGeneration++;
 if(e.persisted){
  $('shell').hidden=true;
  const notice=document.createElement('p');notice.setAttribute('role','status');
  notice.textContent='Восстанавливаем соединение с хостом…';document.body.append(notice);
 }
 screen.lost();mixer.stop();
});
window.addEventListener('pageshow',e=>{if(e.persisted)location.reload();});
poll();
