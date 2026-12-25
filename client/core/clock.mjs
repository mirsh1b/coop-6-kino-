// The LAN state is a clock sample, not an animation frame. Renderers always ask
// for a continuous local position. No clocks from different PCs are compared.
const clamp = (n, lo, hi) => Math.min(hi, Math.max(lo, n));
// Estimate how old a snapshot actually is. A busy compositor can defer the
// response callback by hundreds of ms on one machine; treating that as wire
// latency (or always adding 100 ms) produces spurious drift and repeated holds.
// The host snapshot is taken between request send and reply; time spent by
// the host after sampling is measured on its own monotonic clock. Therefore
// the host epoch offset lies in [epoch - receive + service, epoch - send].
// Crossing multiple asymmetric trips narrows that uncertainty even when no
// individual trip is short. No synchronized PC wall clocks are required.
export class SnapshotAge {
 constructor(){this.samples=[];}
 estimate(epoch,sent,received,service=0,preSample=0){
  const rtt=received-sent;
  if(!Number.isFinite(epoch)||!Number.isFinite(rtt)||rtt<0)return clamp(rtt/2||0,0,100);
  service=Number.isFinite(service)?clamp(service,0,rtt):0;
  preSample=Number.isFinite(preSample)?clamp(preSample,0,rtt-service):0;
  let lo=epoch-received+service,hi=epoch-sent-preSample;
  const sample={t:received,lo,hi};let best=sample;
  const prior=this.samples.filter(x=>received>=x.t&&received-x.t<60000);
  // Only keep the contiguous compatible clock era. A changed host epoch
  // (NTP, suspended or replaced host) must not contaminate the next sample.
  let start=0;
  for(let i=prior.length-1;i>=0;i--){
   const x=prior[i],pad=1.5+(received-x.t)*.0002;
   const lower=Math.max(lo,x.lo-pad),upper=Math.min(hi,x.hi+pad);
   if(lower>upper){start=i+1;break;}
   lo=lower;hi=upper;if(x.hi-x.lo<best.hi-best.lo)best=x;
  }
  this.samples=prior.slice(Math.max(start,prior.length-239));this.samples.push(sample);
  // A near-local exchange has negligible transport ambiguity; retain its
  // midpoint subject to the causal bounds. Otherwise use the minimax center.
  const offset=best.hi-best.lo<=18?clamp((best.lo+best.hi)/2,lo,hi):(lo+hi)/2;
  return clamp(received+offset-epoch,service,rtt);
 }
}
export class SceneClock {
  constructor(now = () => performance.now()) {
    this.now = now; this.age=new SnapshotAge(); this.revision = null; this.lastSample = -Infinity;
    this.anchor = 0; this.base = 0; this.end = 0; this.rate = 0;
    this.running = false; this.stalled = false; this.lastServerTime = -Infinity; this.lastSent = -Infinity; this.stateRevision = -Infinity;
  }
  position(now = this.now()) {
    return clamp(this.base + Math.max(0, now - this.anchor) * this.rate, 0, this.end);
  }
  freeze(now = this.now()) {
    this.base = this.position(now); this.anchor = now; this.rate = 0; this.running = false;
  }
  holdAt(position, now=this.now()) {
    this.base=clamp(Number(position)||0,0,this.end);this.anchor=now;this.rate=0;this.running=false;this.stalled=true;
  }
  // Initial presentation was witnessed at zero. The first accepted host
  // release starts there; later samples correct a normal poll's small delay
  // without a jump when the temporary two-seat startup plan is retired.
  startFromZero(now=this.now()){
    this.base=0;this.anchor=now;this.rate=1;this.running=true;this.stalled=false;
  }
  // Only for the first accepted post-hold sample. The next normal clock
  // samples already close this small gap gradually; never seek a running shot.
  retainSpokenStart(position,now){
    if(this.running&&!this.stalled&&this.rate===1&&this.anchor===now&&Number.isFinite(position)&&position>=0&&position<=this.base&&this.base-position<=300)this.base=position;
  }
  // sent/received are performance.now() on THIS client. Call on current
  // snapshots only. Loading, choice, and either player's pause stop both clocks.
  sample(s, sent, received = this.now()) {
    const revision = s.sceneRev ?? 0;
    if (!Number.isFinite(s.elapsedMs) || !Number.isFinite(sent) || !Number.isFinite(received)) return 'invalid';
    const remoteTime = Number(s.serverTimeMs);
    if (Number.isFinite(s.rev)) {
      if(s.rev<this.stateRevision || (s.rev===this.stateRevision && sent<this.lastSent))return 'stale';
      this.stateRevision=s.rev;this.lastSent=sent;
    } else if (Number.isFinite(remoteTime) && remoteTime < this.lastServerTime) return 'stale';
    if (received < this.lastSample || (this.revision !== null && revision < this.revision)) return 'stale';
    this.lastSample = received;
    if (Number.isFinite(remoteTime)) this.lastServerTime = remoteTime;
    const running = s.phase === 'playing' && !s.paused;
    const before = this.position(received);
    this.end = Math.max(0, Number(s.scene?.durationMs) || 0);
    const age=this.age.estimate(remoteTime,sent,received,s.sampleLagMs,s.preSampleMs);this.sampleAgeMs=age;
    const target = clamp(s.elapsedMs + (running ? age : 0), 0, this.end);
    const changed = revision !== this.revision;
    this.revision = revision;
    if (changed || !running || !this.running) {
      // A server-confirmed pause is the one exact restart point, including B13.
      // A client that has requested recovery must wait for that confirmation.
      if (this.stalled && running && !changed) return 'hold';
      this.stalled = false; this.base = target; this.anchor = received;
      this.rate = running ? 1 : 0; this.running = running;
      return changed ? 'scene' : (running ? 'resume' : 'hold');
    }
    const error = target - before;
    if (Math.abs(error) > 400) {
      this.freeze(received); this.stalled = true;
      return 'resync'; // caller asks host for a shared pause; never skip a beat
    }
    this.anchor = received; this.base = before;
    this.rate = 1 + clamp(error / 700, -0.07, 0.07);
    return 'track';
  }
}

// Captions are an interval query; no timeout or repeated utterance on a cut.
export function cuesAt(cues, t) {
  return (cues || []).filter(c => Number.isFinite(c.atMs) && c.atMs <= t && t < c.atMs + c.durationMs);
}
export function currentShot(shots, t, cameraId) {
  let candidate = null, alternate = null;
  for (const sh of shots || []) {
    if (sh.atMs > t || t > sh.atMs + sh.durationMs) continue;
    if (cameraId && sh.cameraId === cameraId) alternate = sh;
    if (!candidate || (!sh.cameraId && candidate.cameraId) || (sh.atMs > candidate.atMs && !candidate.cameraId)) candidate = sh;
  }
  return alternate || candidate;
}
