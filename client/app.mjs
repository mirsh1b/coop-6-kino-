import {Screen} from './core/screen.mjs';import {Lobby} from './core/lobby.mjs';import {request,isNewer} from './core/net.mjs';import {SceneMixer} from './core/mixer.mjs';
const $=id=>document.getElementById(id), mixer=new SceneMixer();let snapshot=null,fresh=true,halt=false,publicAt=0,lastSent=-Infinity;
async function callAction(action){const time=performance.now();const s=await request('action',action);accept(s,time);return s;}
const screen=new Screen({mixer,action:callAction});const lobby=new Lobby({
 join:async(nick,role)=>{await mixer.unlock();const t=performance.now();const s=await request('join',{protocol:1,nick,role});accept(s,t);await callAction({type:'ready',value:true});},
 ready:async value=>{if(value)await mixer.unlock();await callAction({type:'ready',value});},
 leave:async()=>{await request('action',{type:'leave'});snapshot=null;fresh=true;lobby.seat(null);publicAt=0;}
});
function accept(s,sent){if(!isNewer(snapshot,s,sent,lastSent))return;snapshot=s;lastSent=sent;lobby.status(true);lobby.seat(s);const outside=s.phase!=='lobby';$('lobby').hidden=outside;$('screen').hidden=!outside;
 screen.accept(s,sent);
}
async function poll(){const sent=performance.now();try{
 const ack=screen.renderAck,tail=ack&&snapshot?.sceneRev===ack.rev?'?rev='+encodeURIComponent(ack.rev)+'&playedMs='+encodeURIComponent(ack.ms)+'&recover=1&relay=1':'';const s=await request('state'+(fresh?'?fresh=1&relay=1':(tail||'?relay=1')));fresh=false;accept(s,sent);
 }catch(e){if(e.status===401){snapshot=null;fresh=false;screen.close();lobby.seat(null);$('lobby').hidden=false;$('screen').hidden=true;}else{lobby.status(false);if(snapshot&&snapshot.phase!=='lobby'){screen.lost();fresh=true;}else if(!snapshot)lobby.error(e.message);}}
 if((!snapshot||snapshot.phase==='lobby')&&(performance.now()>=publicAt||!lobby.online)){
  publicAt=performance.now()+1200;try{const p=await request('lobby');lobby.public(p);lobby.status(true);}catch(e){lobby.status(false);lobby.error(e.message);}
 }
 if(!halt)setTimeout(poll,snapshot&&snapshot.phase!=='lobby'?270:530);
}
window.addEventListener('pagehide',()=>{halt=true;screen.lost();mixer.stop();});window.addEventListener('pageshow',e=>{if(e.persisted){halt=false;fresh=true;poll();}});poll();
