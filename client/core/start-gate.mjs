// A cold, newly prepared cut may only begin on a server-witnessed two-seat
// rendezvous. Deadlines are translated to the local monotonic clock once.
// A late listener never buys synchronization by dropping the first syllable.
export class StartGate {
 constructor(){this.clear();}
 clear(){this.id=null;this.rev=null;this.stage='';this.due=null;this.late=false;this.armed=false;this.queued=false;}
 inspect(s,now,age=0){const p=s.startPlan;
  if(!p||p.rev!==s.sceneRev||typeof p.id!=='string'||p.fromMs!==0||!['offer','go'].includes(p.stage)||s.self?.needsLoad||s.self?.recovery||s.paused&&s.pauseReasons?.some(x=>x!=='loading')){
   const cancel=!!this.id&&(s.phase!=='playing'||s.paused||s.sceneRev!==this.rev||this.due===null||now<this.due||this.late);this.clear();return cancel?'cancel':'none';}
  const changed=this.id!==p.id||this.rev!==p.rev;
  if(changed){this.clear();this.id=p.id;this.rev=p.rev;}
  if(p.stage==='offer'){this.stage='offer';return changed?'offer-new':'offer';}
  if(!Number.isFinite(p.atServerMs)||!Number.isFinite(s.serverTimeMs)){this.clear();return 'cancel';}
  if(this.stage!=='go'){
   this.due=now+p.atServerMs-s.serverTimeMs-Math.max(0,age);this.stage='go';
   // Under a single video beat, still start at zero (incl. a first cue at 0).
   // Above one beat the first listener waits while only this seat replays.
   this.late=this.due<now-18;if(!this.late)this.due=Math.max(now,this.due);this.queued=false;
  }
  return this.late?'late':'go';
 }
 position(now){return this.stage==='go'&&!this.late?Math.max(0,now-this.due):0;}
 lead(now){return this.stage==='go'&&!this.late?Math.max(0,this.due-now):null;}
}
