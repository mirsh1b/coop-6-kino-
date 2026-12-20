// An existing permitted decision may stay in place while the *partner* catches
// up. This is presentation only, never permission to send votes through a hold.
const shortReasons=new Set(['connection','loading','recovery','drift']);
export function ballotDisplay(s,{prepared,offline,problem,relaying,shownKey}){
 const d=s?.decision;
 if(s?.phase!=='choice'||!s.self||!prepared||offline||problem||s.self.submitted||!d||d.waitPeerAudio||relaying||!Array.isArray(d.options)||!d.options.length)return null;
 const sig=JSON.stringify([s.sceneRev,s.sceneTag??null,s.self.role??null,s.self.character??null,d.key,d.options]);
 const locked=!!s.paused||!!s.self.needsLoad;
 if(locked){
  // Never materialize the private options under a new permission, a manual or
  // background hold, or on first arrival. Only retain what this seat already saw.
  const reasons=s.pauseReasons||[];
  if(sig!==shownKey||!reasons.length||!reasons.every(x=>shortReasons.has(x)))return null;
 }
 return {sig,locked};
}

// Bounded, numeric counters only. No options, grants, private text or URLs.
// Zero handlers after a trusted click is different from a rejected host POST.
export class ChoiceDelivery {
 constructor(){this.counts={voteHandlers:0,voteGuarded:0,voteStarted:0,voteAcked:0,votePaused:0,voteTransport:0,voteRejected:0};}
 mark(k){if(Object.hasOwn(this.counts,k))this.counts[k]=Math.min(1e7,this.counts[k]+1);}
 snapshot(){return {...this.counts};}
}
