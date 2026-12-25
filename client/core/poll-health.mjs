// Fixed-size, local-only diagnostic. No raw URLs, grants, nicknames, scene data,
// lines or options. No extra GET and no interception of fetch/presentation.
// These are different things: local recovery clock, required end, physical submit,
 // preflight witness and the later actually reported display receipt. Read-only.
function recoveryTrace(screen,now){
 const c=screen?.catchUp,ms=x=>Number.isFinite(x)&&x>=0?Math.round(x):null;
 return {catchUpMs:c?.active?ms(c.position(now)):null,catchUpEndMs:c?.active?ms(c.hi):null,
  stageSubmitMs:ms(screen?.picture?.lastSubmitted?.time),preflightWitnessMs:ms(screen?.firstPresented?.ms)};
}
export class PollHealth{
 constructor(now=()=>performance.now()){this.now=now;this.recent=[];this.pending=null;this.number=0;}
 // A null override means the ordinary wire deadline, not an unlimited fetch.
 open(query,{deadlineMs=null,retry=false}={}){const q=new URLSearchParams(query),entry={deadlineMs:Number.isFinite(deadlineMs)?Math.max(1,Math.min(4200,Math.ceil(deadlineMs))):null,retry:retry===true,n:++this.number,sent:Math.round(this.now()),fresh:q.has('fresh'),rev:q.has('rev')?Number(q.get('rev')):null,playedMs:q.has('playedMs')?Number(q.get('playedMs')):null,recover:q.has('recover'),full:!q.has('seen')};this.pending=entry;return entry;}
 finish(entry,outcome){if(!entry)return;const closed={...entry,ms:Math.max(0,Math.round(this.now()-entry.sent)),outcome};this.recent.push(closed);if(this.recent.length>16)this.recent.shift();if(this.pending===entry)this.pending=null;}
 read(screen){const t=this.now(),age=val=>Number.isFinite(val)?Math.max(0,Math.round(t-val)):null;return {version:1,now:Math.round(t),pending:this.pending?{...this.pending,ms:age(this.pending.sent)}:null,recent:this.recent.map(x=>({...x})),display:{phase:screen?.s?.phase||null,paused:!!screen?.s?.paused,rev:screen?.rev??null,ready:!!screen?.prepared,offline:!!screen?.offline,hidden:typeof document!=='undefined'&&document.hidden,needsLoad:!!screen?.s?.self?.needsLoad,hold:screen?.overlayMode||null,stalled:!!screen?.clock?.stalled,recovery:!!screen?.catchUp?.active,recoveryReady:!!screen?.s?.self?.recovery?.ready,playingFrameAgeMs:age(screen?.lastShownAt),rafAgeMs:age(screen?.lastBeatAt),sampleAgeMs:age(screen?.clock?.lastSample),ack:screen?.renderAck?.ms??null,queued:screen?.pendingPresent?.ms??null,...recoveryTrace(screen,t),...(screen?.voteMetrics?.snapshot()||{}),...(screen?.preflightMetrics?.snapshot()||{}),...(screen?.preflightComparison?.snapshot()||{})}};}
}
// Counts calls made by the real preflight, not successful heartbeats or ACKs.
// New object per scene/projection. No identifiers, text, URL, graph or timestamps.
const bump=(s,k)=>s[k]=Math.min(1e7,s[k]+1);
export class PreflightTelemetry {
 constructor(){this.s=Object.fromEntries(['pfFirstCalls','pfRepeatCalls','pfFirstNew','pfRepeatNew','pfFirstMaxMs','pfRepeatMaxMs','pfLostResets','pfLoadResets','pfLostHadZero','pfLoadHadZero','pfAccepted','pfWaitBeat','pfCovered','pfNoTicket','pfStale','pfMuted','pfOffline','pfRetainedCheck','pfRetainedAccepted'].map(k=>[k,0]));}
 reset(kind,knownZero){const k=kind==='lost'?'pfLost':kind==='load'?'pfLoad':null;if(!k)return;bump(this.s,k+'Resets');if(knownZero)bump(this.s,k+'HadZero');}
 draw(newlySubmitted,span){const s=this.s,type=s.pfFirstCalls?'pfRepeat':'pfFirst';bump(s,type+'Calls');if(newlySubmitted)bump(s,type+'New');if(Number.isFinite(span))s[type+'MaxMs']=Math.min(1e7,Math.max(s[type+'MaxMs'],Math.round(Math.max(0,span))));}
 considered(ticket,rev,online,uncovered,audible){const s=this.s;if(!ticket){bump(s,'pfNoTicket');return;}if(!ticket.afterBeat){bump(s,'pfWaitBeat');return;}if(ticket.rev!==rev){bump(s,'pfStale');return;}if(!online){bump(s,'pfOffline');return;}if(!uncovered){bump(s,'pfCovered');return;}if(!audible){bump(s,'pfMuted');return;}bump(s,'pfAccepted');}
 retained(accepted){bump(this.s,accepted?'pfRetainedAccepted':'pfRetainedCheck');}
 snapshot(){return {...this.s};}
}
