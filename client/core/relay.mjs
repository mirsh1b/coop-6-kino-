import {localMedia} from './mixer.mjs';
// Ordered radio exchanges use their own clock: the world (and other client)
// remain stopped at the decision. Reload stores only an offset for this seat,
// never the line, option, plot event or media permission.
export class PrivateRelay {
 constructor(mixer,{fetcher=globalThis.fetch?.bind(globalThis),storage,base=globalThis.location?.href}={}){this.mixer=mixer;this.fetcher=fetcher;try{this.storage=storage??globalThis.sessionStorage;}catch{this.storage=null;}this.base=base;this.run=0;this.key='';this.cue=null;this.buffer=null;this.source=null;this.elapsed=0;this.anchor=0;this.done=false;this.loading=false;this.error=null;this.lastSave=0;}
 position(){return Math.min(this.duration||0,this.elapsed+Math.max(0,this.source?(this.mixer.context.currentTime-this.anchor)*1000:0));}
 get savedKey(){return 'p52.relay.offset';}
 readMark(rev,role){try{const m=JSON.parse(this.storage?.getItem(this.savedKey)||'null');return m&&m.rev===rev&&m.role===role&&Number.isFinite(m.ms)&&m.ms>=0?m.ms:0;}catch{return 0;}}
 saveMark(){if(!this.cue)return;try{this.storage?.setItem(this.savedKey,JSON.stringify({rev:this.rev,role:this.role,ms:Math.round(this.position())}));}catch{}}
 hold(){if(!this.source)return;this.elapsed=this.position();const source=this.source;this.source=null;source.onended=null;try{source.stop();source.disconnect();}catch{}this.saveMark();}
 reset(forget=false){++this.run;this.abort?.abort();this.hold();this.key='';this.cue=null;this.buffer=null;this.elapsed=0;this.done=false;this.loading=false;this.error=null;if(forget){try{this.storage?.removeItem(this.savedKey);}catch{}}}
 async prepare(rev,role,decision){
  const cue=decision?.relay;if(!cue){if(this.cue)this.reset(true);return;}const key=rev+':'+role+':'+decision.key+':'+cue.id;
  if(this.key===key)return;this.reset(false);const run=this.run;this.key=key;this.rev=rev;this.role=role;this.cue=cue;this.loading=true;this.abort=new AbortController();
  try{if(!cue.url||cue.missingAudio||!(cue.durationMs>0))throw Error('Нет звука входящей реплики.');
   const res=await this.fetcher(localMedia(cue.url,this.base),{signal:this.abort.signal,cache:'no-store',credentials:'same-origin'});if(!res.ok)throw Error('Не удалось получить входящую реплику.');
   const buffer=await this.mixer.context.decodeAudioData(await res.arrayBuffer());if(run!==this.run)return;
   if(!(buffer.duration>0))throw Error('Пустая входящая реплика.');this.buffer=buffer;this.duration=buffer.duration*1000;this.elapsed=Math.min(this.readMark(rev,role),this.duration);this.done=this.elapsed>=this.duration-20;this.loading=false;
  }catch(e){if(run!==this.run||e.name==='AbortError')return;this.error=e;this.loading=false;throw e;}
 }
 update(allowed){if(!allowed||!this.mixer.ready||this.mixer.context?.state!=='running'){this.hold();return;}
  if(!this.buffer||this.done||this.loading||this.error)return;
  if(!this.source){const source=this.mixer.context.createBufferSource();source.buffer=this.buffer;source.connect(this.mixer.sends[this.cue.bus==='speech'?'speech':'radio']);this.source=source;this.anchor=this.mixer.context.currentTime;
   source.onended=()=>{try{source.disconnect();}catch{}if(this.source!==source)return;this.source=null;this.elapsed=this.duration;this.done=true;this.saveMark();};source.start(this.anchor,this.elapsed/1000);}
  const elapsed=this.position();if(elapsed-this.lastSave>280){this.saveMark();this.lastSave=elapsed;}
 }
}
