import {PollHealth} from './core/poll-health.mjs';
import {expandProjection,pollQuery} from './core/projection.mjs';
import {Screen} from './core/screen.mjs';import {Lobby} from './core/lobby.mjs';import {request,isNewer} from './core/net.mjs';import {SceneMixer} from './core/mixer.mjs';
const $=id=>document.getElementById(id), mixer=new SceneMixer();let snapshot=null,fresh=true,forceFull=false,halt=false,publicAt=0,lastSent=-Infinity,wireGeneration=0;
async function callAction(action){const time=performance.now(),g=wireGeneration;const s=await request('action',action);if(g===wireGeneration)accept(s,time);return s;}
const screen=new Screen({mixer,action:callAction}),health=new PollHealth();
Object.defineProperty(globalThis,'p52PollHealth',{value:()=>health.read(screen),configurable:true});
const lobby=new Lobby({
 join:async(nick,role)=>{await mixer.unlock();const t=performance.now();const s=await request('join',{protocol:1,nick,role});accept(s,t);await callAction({type:'ready',value:true});},
 ready:async value=>{if(value)await mixer.unlock();await callAction({type:'ready',value});},
 leave:async()=>{await request('action',{type:'leave'});snapshot=null;fresh=true;forceFull=false;wireGeneration++;lobby.seat(null);publicAt=0;}
});
function accept(s,sent,rebound=false){if(!isNewer(rebound?null:snapshot,s,sent,lastSent))return;const full=expandProjection(s,snapshot);if(!full){forceFull=true;return;}s=full;forceFull=false;snapshot=s;lastSent=sent;if(!lobby.online)lobby.status(true);const outside=s.phase!=='lobby';if(!outside)lobby.seat(s);$('lobby').hidden=outside;$('screen').hidden=!outside;
 screen.accept(s,sent);
}
async function poll(){const sent=performance.now(),g=wireGeneration,rebound=screen.offline;let entry;try{
 const query=pollQuery({fresh,forceFull,previous:snapshot,displayed:screen.renderAck});entry=health.open(query);const s=await request('state?'+query);health.finish(entry,g===wireGeneration?'ok':'obsolete');if(g===wireGeneration){fresh=false;accept(s,sent,rebound);}
 }catch(e){health.finish(entry,e.transport||e.code||'error');if(g===wireGeneration){if(e.status===401&&!(snapshot&&sent<lastSent)){snapshot=null;fresh=false;forceFull=false;screen.close();lobby.seat(null);$('lobby').hidden=false;$('screen').hidden=true;}else{lobby.status(false);if(snapshot&&snapshot.phase!=='lobby'){
 // A dropped request does not construct a fresh browser document. Retain the
 // last actual compositor cursor; the host handles real expiry and the client
 // negotiates any unobserved short gap through its normal drift/recovery gate.
 if(!screen.offline)wireGeneration++;screen.lost();forceFull=true;
 }else if(!snapshot)lobby.error(e.message);}}}
 if((!snapshot||snapshot.phase==='lobby')&&(performance.now()>=publicAt||!lobby.online)){
  publicAt=performance.now()+1200;try{const p=await request('lobby');lobby.public(p);lobby.status(true);}catch(e){lobby.status(false);lobby.error(e.message);}
 }
 if(!halt)setTimeout(poll,snapshot&&snapshot.phase!=='lobby'?270:530);
}
window.addEventListener('pagehide',()=>{halt=true;screen.lost();mixer.stop();});window.addEventListener('pageshow',e=>{if(e.persisted){halt=false;fresh=true;poll();}});poll();
