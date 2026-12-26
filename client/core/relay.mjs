import {hasSpeechAt,speechExpression} from './speech-window.mjs';
import {decodedTrack,localMedia,envelope} from './mixer.mjs';
import {dialogueInput} from './dialogue-clarity.mjs';
// Ordered radio exchanges use their own clock: the world (and other client)
// remain stopped at the decision. Reload stores only an offset for this seat,
// and opaque projection tag, never the line, option, plot event or media permission.
export function authorizedRelay(s){if(s?.phase!=='choice')return null;const own=s.self?.submitted?s.self?.relay:null,relay=own||s.decision?.relay;
 if(!relay)return null;const key=s.decision?.key||relay.key||(typeof relay.id==='string'&&relay.id.endsWith('.relay')?relay.id.slice(0,-6):null);
 return key?{relay,key,own:!!own,scope:typeof s.sceneTag==='string'&&s.sceneTag?s.sceneTag:null}:null;}
export class PrivateRelay {
 constructor(mixer,{fetcher=globalThis.fetch?.bind(globalThis),storage,base=globalThis.location?.href}={}){this.mixer=mixer;this.fetcher=fetcher;try{this.storage=storage??globalThis.sessionStorage;}catch{this.storage=null;}this.base=base;this.run=0;this.key='';this.cue=null;this.buffer=null;this.source=null;this.elapsed=0;this.anchor=0;this.done=false;this.loading=false;this.error=null;this.lastSave=0;}
 position(){return Math.min(this.duration||0,this.elapsed+Math.max(0,this.source?(this.mixer.context.currentTime-this.anchor)*1000:0));}
 get savedKey(){return 'p52.relay.offset';}
 readMark(rev,role){try{const m=JSON.parse(this.storage?.getItem(this.savedKey)||'null');return this.scope&&m&&m.scope===this.scope&&m.rev===rev&&m.role===role&&Number.isFinite(m.ms)&&m.ms>=0?m.ms:0;}catch{return 0;}}
 saveMark(){if(!this.cue||!this.scope)return;try{this.storage?.setItem(this.savedKey,JSON.stringify({scope:this.scope,rev:this.rev,role:this.role,ms:Math.round(this.position())}));}catch{}}
 hold(){if(!this.source)return;this.elapsed=this.position();const source=this.source;this.source=null;source.onended=null;try{source.stop();source.disconnect();}catch{}this.saveMark();}
 reset(forget=false){++this.run;this.abort?.abort();this.hold();this.key='';this.cue=null;this.buffer=null;this.curve=null;this.elapsed=0;this.lastSave=0;this.done=false;this.loading=false;this.error=null;if(forget){try{this.storage?.removeItem(this.savedKey);}catch{}}}
 async prepare(rev,role,decision){
  const cue=decision?.relay;if(!cue){if(this.cue)this.reset(true);return;}const scope=typeof decision.scope==='string'&&decision.scope?decision.scope:null;const key=JSON.stringify([rev,role,scope,decision.key,cue.id]);
  if(this.key===key)return;this.reset(false);const run=this.run;this.key=key;this.scope=scope;this.rev=rev;this.role=role;this.cue=cue;this.loading=true;this.abort=new AbortController();
  try{if(!cue.url||cue.missingAudio||!(cue.durationMs>0))throw Error('Нет звука входящей реплики.');
   // An ordered decision depends on this private relay finishing. Bound both
   // the transfer and decoder, and discard late completions after revocation.
   const buffer=await decodedTrack(this.mixer.context,this.fetcher,localMedia(cue.url,this.base),this.abort.signal,this.mixer.trackTimeoutMs);
   if(run!==this.run)return;
   this.buffer=buffer;this.curve=Array.isArray(cue.envelope)||!buffer.getChannelData?null:envelope(buffer);this.duration=buffer.duration*1000;this.elapsed=Math.min(this.readMark(rev,role),this.duration);this.done=this.elapsed>=this.duration-20;this.loading=false;
  }catch(e){if(run!==this.run||this.abort.signal.aborted)return;this.error=e;this.loading=false;throw e;}
 }
 expression(){if(!this.source||!this.cue)return {speaker:null,mouth:0};const cue=this.cue,pos=this.position();if(!hasSpeechAt(cue,pos))return {speaker:null,mouth:0};let a,h,scale;
  if(Array.isArray(cue.envelope)&&cue.envelopeHz>0){a=cue.envelope;h=1000/cue.envelopeHz;scale=255;}else if(this.curve){a=this.curve.bins;h=this.curve.stepMs;scale=1;}else return {speaker:cue.speaker||null,mouth:0};
  const x=pos/h,i=Math.floor(x),f=x-i;return speechExpression(cue,pos,Math.min(1,Math.max(0,((a[i]||0)*(1-f)+(a[i+1]||0)*f)/scale)));}
 update(allowed){if(!allowed||!this.mixer.ready||this.mixer.context?.state!=='running'){this.hold();return;}
  if(!this.buffer||this.done||this.loading||this.error)return;
  if(!this.source){const source=this.mixer.context.createBufferSource();source.buffer=this.buffer;source.connect(dialogueInput(this.mixer,this.cue,this.cue.bus==='speech'?'speech':'radio'));this.source=source;this.anchor=this.mixer.context.currentTime;
   source.onended=()=>{try{source.disconnect();}catch{}if(this.source!==source)return;this.source=null;this.elapsed=this.duration;this.done=true;this.saveMark();};source.start(this.anchor,this.elapsed/1000);}
  const elapsed=this.position();if(elapsed-this.lastSave>280){this.saveMark();this.lastSave=elapsed;}
 }
}
