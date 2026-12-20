// A single *authorized* non-verbal bed can span cuts within a locked take.
// Story time stops at choices, while sound has a separate active-time phase
// supplied by the host. No private dialogue, other POV bytes or plot data live here.
const pos=(n,d)=>((n%d)+d)%d;
export function scopedBed(take,cues){if(!take?.id||!Number.isFinite(take.totalMs)||take.totalMs<=0)return null;
 const a=(cues||[]).filter(c=>c.holdBed===true&&c.loop===true&&c.bus==='ambience'&&typeof c.fxId==='string'&&c.url&&!c.lineId&&!c.text);
 return a.length===1?a[0]:null;}
export class TakeBed {
 constructor(mixer){this.mixer=mixer;this.clear();}
 get phase(){return this.at+(this.source?Math.max(0,Math.min(this.mixer.context.currentTime,this.stopAt??Infinity)-this.anchor)*1000:0);}
 stop(){if(!this.source)return;this.at=this.phase;const old=this.source;if(this.scheduledKey!==null&&this.mixer.context.currentTime>=this.stopAt)this.consumedKey=this.scheduledKey;
  this.source=null;this.stopAt=Infinity;old.onended=null;try{old.stop();old.disconnect();}catch{};}
 clear(){this.stop();this.id=null;this.owner=null;this.fx=null;this.buffer=null;this.at=0;this.anchor=0;this.bound=false;this.stopAt=Infinity;this.scheduledKey=null;this.consumedKey=null;}
 grant(take,cue,owner){
  if(!take||!cue||!owner){this.clear();return false;}
  if(this.id!==take.id||this.owner!==owner){this.clear();this.id=take.id;this.owner=owner;this.at=take.offsetMs||0;}
  if(this.fx!==cue.fxId){this.stop();this.buffer=null;this.fx=cue.fxId;}
  return true;
 }
 charge(buffer,expectedMs){if(!buffer||Math.abs(buffer.duration*1000-expectedMs)>120)throw Error('Длина фоновой дорожки не совпадает с непрерывным дублем.');this.buffer=buffer;}
 align(sample){if(!this.id||!sample||sample.id!==this.id||!Number.isFinite(sample.activeMs)||sample.activeMs<0)return;
  // New/restarted sockets align to host phase. Normal tiny poll jitter never
  // reschedules a live source. Common pause freezes the exact local sample.
  if(!this.source){this.at=sample.activeMs;this.bound=true;}}
 run(allowed,leadSeconds=0,horizon=null){if(!allowed||!this.mixer.ready||this.mixer.context?.state!=='running'){this.stop();return;}
  const key=horizon?.key??null;if(this.source&&this.scheduledKey!==key)this.stop();
  if(key===null)this.consumedKey=null;
  else if(key===this.consumedKey||horizon.ms<=0){this.stop();return;}
  if(this.source||!this.buffer||!this.id)return;const ctx=this.mixer.context,src=ctx.createBufferSource();src.buffer=this.buffer;src.loop=true;src.connect(this.mixer.sends.ambience);
  this.anchor=ctx.currentTime+Math.max(0,leadSeconds);this.scheduledKey=key;this.stopAt=horizon?this.anchor+horizon.ms/1000:Infinity;this.source=src;
  try{src.start(this.anchor,pos(this.at/1000,this.buffer.duration));if(horizon){
    const allowance=horizon.ms;src.onended=()=>{if(this.source===src){this.at+=allowance;this.consumedKey=key;this.source=null;this.stopAt=Infinity;}try{src.disconnect();}catch{}};src.stop(this.stopAt);
  }}catch(e){this.source=null;this.stopAt=Infinity;try{src.disconnect();}catch{}throw e;}
 }
}
