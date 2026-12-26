import {PollHealth} from './core/poll-health.mjs';
import {expandProjection,pollQuery} from './core/projection.mjs';
import {Screen} from './core/screen.mjs';import {Lobby} from './core/lobby.mjs';import {request,isNewer,pollDelay} from './core/net.mjs';import {SceneMixer} from './core/mixer.mjs';
const $=id=>document.getElementById(id), mixer=new SceneMixer();let snapshot=null,fresh=true,forceFull=false,halt=false,publicAt=0,lastSent=-Infinity,wireGeneration=0;
let timer=null,scheduledAt=Infinity;
function schedulePoll(){
 const delay=pollDelay(snapshot,screen.offline),due=performance.now()+delay;
 if(halt||due>=scheduledAt)return;
 clearTimeout(timer);scheduledAt=due;
 timer=setTimeout(()=>{timer=null;scheduledAt=Infinity;poll();},delay);
}
async function callAction(action){
 if(halt)return;
 const time=performance.now(),g=wireGeneration;
 const s=await request('action',snapshot?.sceneTag&&!forceFull?{...action,seen:snapshot.sceneTag}:action);
 if(g===wireGeneration){
  accept(s,time);
  // Shorten an idle lobby/playing timer after ready, loaded or arm. An
  // outstanding request schedules its own successor, never a parallel loop.
  if(timer!==null)schedulePoll();
 }
 return s;
}
const screen=new Screen({mixer,action:callAction}),health=new PollHealth();
Object.defineProperty(globalThis,'p52PollHealth',{value:()=>health.read(screen),configurable:true});
const lobby=new Lobby({
 join:async(nick,role)=>{await mixer.unlock();if(halt)return;const t=performance.now();const s=await request('join',{protocol:1,nick,role});accept(s,t);await callAction({type:'ready',value:true});},
 ready:async value=>{if(value)await mixer.unlock();await callAction({type:'ready',value});},
 leave:async()=>{await request('action',{type:'leave'});snapshot=null;fresh=true;forceFull=false;wireGeneration++;lobby.seat(null);publicAt=0;}
});
function accept(s,sent,rebound=false){if(halt||!isNewer(rebound?null:snapshot,s,sent,lastSent))return;const full=expandProjection(s,snapshot);if(!full){forceFull=true;return;}s=full;forceFull=false;snapshot=s;lastSent=sent;if(!lobby.online)lobby.status(true);const outside=s.phase!=='lobby';if(!outside)lobby.seat(s);$('lobby').hidden=outside;$('screen').hidden=!outside;
 screen.accept(s,sent);
}
async function poll(){if(halt)return;const sent=performance.now(),g=wireGeneration,rebound=screen.offline;let entry;try{
 const query=pollQuery({fresh,forceFull,previous:snapshot,displayed:screen.renderAck});entry=health.open(query);const s=await request('state?'+query);health.finish(entry,g===wireGeneration?'ok':'obsolete');if(g===wireGeneration){fresh=false;accept(s,sent,rebound);}
 }catch(e){health.finish(entry,e.transport||e.code||'error');if(g===wireGeneration){if(e.status===401&&!(snapshot&&sent<lastSent)){snapshot=null;fresh=false;forceFull=false;screen.close();lobby.seat(null);$('lobby').hidden=false;$('screen').hidden=true;}else{lobby.status(false);if(snapshot&&snapshot.phase!=='lobby'){
 // A dropped request does not construct a fresh browser document. Retain the
 // last actual compositor cursor; the host handles real expiry and the client
 // negotiates any unobserved short gap through its normal drift/recovery gate.
 if(!screen.offline)wireGeneration++;screen.lost();forceFull=true;
 }else if(!snapshot)lobby.error(e.message);}}}
 if(halt)return;
 if((!snapshot||snapshot.phase==='lobby')&&(performance.now()>=publicAt||!lobby.online)){
  publicAt=performance.now()+1200;try{const p=await request('lobby');if(halt)return;lobby.public(p);lobby.status(true);}catch(e){lobby.status(false);lobby.error(e.message);}
 }
 schedulePoll();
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
// Warm the public renderer while players choose roles. No private scene or
// media is requested until the host grants it to this seat.
import('/assets/visual/stage.mjs').catch(()=>{});
