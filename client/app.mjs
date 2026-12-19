import {expandProjection,pollQuery} from './core/projection.mjs';
import {Screen} from './core/screen.mjs';import {Lobby} from './core/lobby.mjs';import {request,isNewer} from './core/net.mjs';import {SceneMixer} from './core/mixer.mjs';
const $=id=>document.getElementById(id), mixer=new SceneMixer();let snapshot=null,fresh=true,forceFull=false,halt=false,publicAt=0,lastSent=-Infinity,wireGeneration=0;
async function callAction(action){const time=performance.now(),g=wireGeneration;const s=await request('action',action);if(g===wireGeneration)accept(s,time);return s;}
const screen=new Screen({mixer,action:callAction});const lobby=new Lobby({
 join:async(nick,role)=>{await mixer.unlock();const t=performance.now();const s=await request('join',{protocol:1,nick,role});accept(s,t);await callAction({type:'ready',value:true});},
 ready:async value=>{if(value)await mixer.unlock();await callAction({type:'ready',value});},
 leave:async()=>{await request('action',{type:'leave'});snapshot=null;fresh=true;lobby.seat(null);publicAt=0;}
});
function accept(s,sent,rebound=false){if(!isNewer(rebound?null:snapshot,s,sent,lastSent))return;const full=expandProjection(s,snapshot);if(!full){forceFull=true;return;}s=full;forceFull=false;snapshot=s;lastSent=sent;if(!lobby.online)lobby.status(true);const outside=s.phase!=='lobby';if(!outside)lobby.seat(s);$('lobby').hidden=outside;$('screen').hidden=!outside;
 screen.accept(s,sent);
}
async function poll(){const sent=performance.now(),g=wireGeneration,rebound=fresh&&screen.offline;try{
 const query=pollQuery({fresh,forceFull,previous:snapshot,displayed:screen.renderAck});const s=await request('state?'+query);if(g===wireGeneration){fresh=false;accept(s,sent,rebound);}
 }catch(e){if(e.status===401&&!(snapshot&&sent<lastSent)){snapshot=null;fresh=false;screen.close();lobby.seat(null);$('lobby').hidden=false;$('screen').hidden=true;}else{lobby.status(false);if(snapshot&&snapshot.phase!=='lobby'){if(!fresh)wireGeneration++;screen.lost();fresh=true;}else if(!snapshot)lobby.error(e.message);}}
 if((!snapshot||snapshot.phase==='lobby')&&(performance.now()>=publicAt||!lobby.online)){
  publicAt=performance.now()+1200;try{const p=await request('lobby');lobby.public(p);lobby.status(true);}catch(e){lobby.status(false);lobby.error(e.message);}
 }
 if(!halt)setTimeout(poll,snapshot&&snapshot.phase!=='lobby'?270:530);
}
window.addEventListener('pagehide',()=>{halt=true;screen.lost();mixer.stop();});window.addEventListener('pageshow',e=>{if(e.persisted){halt=false;fresh=true;poll();}});poll();
