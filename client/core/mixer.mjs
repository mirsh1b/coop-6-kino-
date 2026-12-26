import {hasSpeechAt,speechExpression} from './speech-window.mjs';
import {connectDialogueBus,dialogueInput} from './dialogue-clarity.mjs';
import {TakeBed,scopedBed} from './take-bed.mjs';
// Speech, radio and room tone share a sample-accurate Web Audio clock. Audio is
// attached to scene events (not camera changes) and is never synthesized online.
// Fixed master headroom is applied once after all buses (including ordered radio).
export const SPEECH_FRESH_MS=1100; // same no-fresh-state budget as the visible player
export const MASTER_GAIN=10**(-2/20);
const BUSES = ['speech', 'radio', 'ambience'];
const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
const keyOf = c => `${c.id}@${c.atMs}`;
export function localMedia(raw, base = globalThis.location?.href) {
  const url = new URL(raw, base), root = new URL(base);
  if (!raw || url.origin !== root.origin || !['http:', 'https:'].includes(url.protocol) || url.username || url.password) throw Error('Недопустимый адрес материала');
  return url.href;
}
export function envelope(buffer, stepMs = 32) {
  const pcm = buffer.getChannelData(0), step = Math.max(1, Math.round(buffer.sampleRate * stepMs / 1000));
  const bins = new Float32Array(Math.ceil(pcm.length / step));
  for (let b=0;b<bins.length;++b) {
    const begin=b*step, end=Math.min(begin+step,pcm.length); let energy=0;
    for (let i=begin;i<end;i+=2) energy+=pcm[i]*pcm[i];
    const rms=Math.sqrt(energy/Math.ceil((end-begin)/2));
    bins[b]=clamp((rms-0.007)*6,0,1);
  }
  return {bins,stepMs};
}
// A stalled LAN body or a decoder which never calls back must not leave both
// seats on "loading" forever. Abort network I/O; some audio decoders cannot be
// cancelled, so race their completion *before* admitting a buffer to the cache.
export async function decodedTrack(context, fetcher, url, owner, timeoutMs=20000) {
  const job=new AbortController(),cancel=()=>job.abort(owner.reason);
  if(owner.aborted)throw owner.reason;
  owner.addEventListener('abort',cancel,{once:true});
  let notify;
  const aborted=new Promise((_,reject)=>{notify=()=>reject(job.signal.reason);job.signal.addEventListener('abort',notify,{once:true});});
  let timer;
  const progress=()=>{if(job.signal.aborted)return;clearTimeout(timer);timer=setTimeout(()=>job.abort(Error('Истекло время загрузки звуковой дорожки.')),timeoutMs);};
  progress();
  try {
    return await Promise.race([aborted,(async()=>{
      const read=async()=>{
        const response=await fetcher(url,{signal:job.signal,credentials:'same-origin',cache:'no-store'});
        if(!response.ok)throw Error('Не удалось получить звуковую дорожку');
        progress();
        // This is an inactivity budget, not a transfer-size or bandwidth cutoff.
        // Streams retain native backpressure. Older/test responses without a body
        // still get a deadline, and the decoder gets its own fresh interval.
        const body=response.body;
        return body?.pipeThrough&&typeof TransformStream==='function'
          ?await new Response(body.pipeThrough(new TransformStream({transform(chunk,out){if(chunk.byteLength)progress();out.enqueue(chunk);}}))).arrayBuffer()
          :await response.arrayBuffer();
      };
      // Only a dropped idempotent GET/body is retried once. Denied or missing
      // tickets, decode errors, timeouts and abandoned scenes must stay final.
      let bytes;
      try{bytes=await read();}catch(e){
        if(job.signal.aborted||e?.name!=='TypeError'&&e?.name!=='NetworkError')throw e;
        progress();bytes=await read();
      }
      if(job.signal.aborted)throw job.signal.reason;
      progress();const buffer=await context.decodeAudioData(bytes);
      if(!Number.isFinite(buffer.duration)||buffer.duration<=.02)throw Error('Пустая звуковая дорожка');
      return buffer;
    })()]);
  } finally {
    clearTimeout(timer);owner.removeEventListener('abort',cancel);job.signal.removeEventListener('abort',notify);
  }
}
export class SceneMixer {
  constructor({ context, fetcher=globalThis.fetch?.bind(globalThis), base=globalThis.location?.href, trackTimeoutMs=20000 }={}) {
    this.context=context; this.fetcher=fetcher; this.base=base; this.trackTimeoutMs=trackTimeoutMs; this.prepareJob=null; this.sends={};
    this.volumes={speech:1,radio:.92,ambience:.68}; this.cache=new Map();
    this.heard=new Map(); this.nodes=new Map(); this.cues=[]; this.key=null;
    this.speechUntil=Infinity;this.speechMiss=false;this.untilMs=Infinity;this.longBed=new TakeBed(this);this.bed=null; this.ducked=false; this.initialized=false; this.ready=false; this.lastPosition=0;
  }
  async unlock() {
    if (!this.context) { const C=globalThis.AudioContext||globalThis.webkitAudioContext;
      if (!C) throw Error('Браузер не поддерживает звук. Откройте ссылку в Edge или Chrome.');
      this.context=new C({latencyHint:'interactive'});
    }
    if (!this.initialized) {
      this.master=this.context.createGain();this.master.gain.value=MASTER_GAIN;this.master.connect(this.context.destination);
      for(const bus of BUSES) { const gain=this.context.createGain(); gain.gain.value=this.volumes[bus]; connectDialogueBus(this.context,gain,this.master,bus); this.sends[bus]=gain; }
      this.initialized=true;
    }
    // Must run in the actual user gesture, before awaiting any network call.
    if(this.context.state !== 'running') await this.context.resume();
    this.ready=this.context.state==='running';
    if(!this.ready) throw Error('Нажмите ещё раз, чтобы включить звук.');
  }
  setVolume(bus,value) {
    if (!BUSES.includes(bus) || !Number.isFinite(value)) return;
    this.volumes[bus]=clamp(value,0,1); this.applyGain(bus,.035);
  }
  applyGain(bus,fade=.1) {
    if(!this.sends[bus])return;
    const g=this.volumes[bus]*(bus==='ambience'&&this.ducked?.40:1);
    this.sends[bus].gain.setTargetAtTime(g,this.context.currentTime,fade);
  }
  // Ordinary spoken tracks have no finite host interval. Renew one Web Audio
  // stop on each *accepted* live clock sample, never on a draw/RAF. If JS
  // disappears the audio thread stops by itself; healthy polls do not restart
  // the source, pitch it, or move its start sample. Explicit catch-up has its
  // own authoritative end and must not be reduced by this watchdog.
  syncSpeechClock(live,hostMs){
    if(!live||this.context?.state!=='running'){this.speechUntil=Infinity;this.speechMiss=false;return false;}
    const now=this.context.currentTime,expired=now>=this.speechUntil;this.speechUntil=now+SPEECH_FRESH_MS/1000;
    for(const [key,n] of this.nodes){if(!n.source||n.speechStop==null)continue;
      if(n.speechStop<n.speechEnd&&now>=n.speechStop){
        this.remember(key,n,now);n.source.onended=null;try{n.source.disconnect();}catch{}this.nodes.delete(key);this.speechMiss=true;
      }else this.setSpeechStop(n);
    }
    // A future word may have been outside the last safe start window. A late
    // poll arriving before the next frame is not proof its opening was heard.
    if(expired&&Number.isFinite(hostMs)&&hostMs>this.lastPosition){
      for(const c of this.cues){if(c.bus==='ambience')continue;
        const key=keyOf(c),n=this.nodes.get(key),duration=Math.min(c.durationMs||Infinity,(this.cache.get(c.url)?.buffer?.duration||0)*1000);
        const due=Math.min(duration,hostMs-c.atMs);
        if(due<=Math.max(0,this.lastPosition-c.atMs))continue;
        const already=n?.speechEnd!=null&&now>=n.speechEnd&&n.speechStop===n.speechEnd?n.limit:this.heard.get(key)||0;
        if(due>already*1000+1){this.speechMiss=true;break;}
      }
    }
    const missed=this.speechMiss;this.speechMiss=false;return missed;
  }
  setSpeechStop(n){const stop=Math.min(n.speechEnd,this.speechUntil);
    if(stop!==n.speechStop){n.source.stop(stop);n.speechStop=stop;}
  }
  // The audio thread may have progressed while a software renderer or a poll
  // was stalled. A returned visual playhead must never replay audible syllables.
  remember(key,n,now,ended=false) {
    if(!n.once || (!ended && now<=n.when))return;
    const capped=n.speechStop!=null&&n.speechStop<n.speechEnd;
    const heard=ended&&!capped?n.limit:Math.min(n.limit,n.offset+Math.max(0,Math.min(now,n.speechStop??Infinity)-n.when)*n.speed);
    this.heard.set(key,Math.max(this.heard.get(key)||0,heard));
  }
  stopVoices() {
    const now=this.context?.currentTime||0;
    for(const [key,n] of this.nodes) if(n.source) {this.remember(key,n,now);n.source.onended=null; try { n.source.stop(); n.source.disconnect(); } catch {} }
    this.nodes.clear(); if(this.ducked){this.ducked=false;this.applyGain('ambience');}
  }
  stopBed() {if(!this.bed)return;try{this.bed.source.stop();this.bed.source.disconnect();this.bed.gain.disconnect();}catch{}this.bed=null;}
  stop({keepLong=false}={}) {this.stopVoices();this.stopBed();if(!keepLong)this.longBed.stop();}
  transition(scene,owner){const take=scene?.take,allowed=scopedBed(take,scene?.cues);
   const same=this.longBed.grant(take,allowed,owner);this.stop({keepLong:same});return allowed;
  }
  alignTake(sample){this.longBed.align(sample);}
  disposeTake(){this.longBed.clear();}
  waitBed(t,idleMs) {
    const c=this.cues.find(c=>c.holdBed&&c.loop&&c.fxId&&c.bus==='ambience'&&c.atMs<=t&&t<=c.atMs+c.durationMs+1);
    if(!c){this.stopBed();return;}if(this.bed?.key===keyOf(c))return;this.stopBed();const file=this.cache.get(c.url);if(!file)return;
    const src=this.context.createBufferSource(),gain=this.context.createGain();src.buffer=file.buffer;src.loop=true;src.connect(gain);gain.connect(this.sends.ambience);
    gain.gain.value=.0001;gain.gain.setTargetAtTime(.42,this.context.currentTime,.075);const offset=((Math.max(0,t-c.atMs)+Math.max(0,idleMs))/1000)%file.buffer.duration;
    src.start(this.context.currentTime,offset);this.bed={key:keyOf(c),source:src,gain};
  }
  async prepare(sceneKey, cues, signal, {take=null,owner=null}={}) {
    if(!this.initialized) throw Error('Сначала включите звук.');
    const issued=scopedBed(take,cues),long=this.longBed.grant(take,issued,owner);
    if(this.key!==sceneKey) { this.stop({keepLong:long});this.heard.clear(); this.cues=[]; this.key=sceneKey; }
    const tracks=(cues||[]).filter(c=>c.url);
    const handles=new Map();
    for(const c of tracks){
      if(long&&c===issued&&this.longBed.buffer)continue;
      const url=localMedia(c.url,this.base);
      // Authored visemes and non-speaking cues never read PCM envelopes.
      // Aggregate by URL: the same buffer can still serve a fallback speaker.
      const needsEnvelope=!!c.speaker&&c.bus!=='ambience'&&!(Array.isArray(c.envelope)&&c.envelopeHz>0);
      handles.set(url,handles.get(url)||needsEnvelope);
    }
    for(const url of this.cache.keys()) if(!handles.has(url))this.cache.delete(url);
    const list=[...handles],job=new AbortController();let i=0;
    this.prepareJob?.abort();this.prepareJob=job;
    const cancel=()=>job.abort(signal.reason);
    if(signal?.aborted)cancel();else signal?.addEventListener('abort',cancel,{once:true});
    const run=async()=>{while(i<list.length){
      if(job.signal.aborted)throw job.signal.reason;
      const [url,needsEnvelope]=list[i++];let file=this.cache.get(url);
      if(!file){
        const buffer=await decodedTrack(this.context,this.fetcher,url,job.signal,this.trackTimeoutMs);
        if(job.signal.aborted||this.key!==sceneKey)throw new DOMException('Aborted','AbortError');
        file={buffer};this.cache.set(url,file);
      }
      if(needsEnvelope&&!file.bins)Object.assign(file,envelope(file.buffer));
    }};
    try {
      await Promise.all(Array.from({length:Math.min(3,list.length)},run));
      if(job.signal.aborted||this.key!==sceneKey)throw new DOMException('Aborted','AbortError');
      if(long&&!this.longBed.buffer){const url=localMedia(issued.url,this.base);this.longBed.charge(this.cache.get(url)?.buffer,take.totalMs);this.cache.delete(url);}
      this.cues=tracks.filter(c=>!long||c!==issued).map(c=>({...c,bus:BUSES.includes(c.bus)?c.bus:'speech',url:localMedia(c.url,this.base)}));
    } finally {
      // Cancel siblings on failure and revoke this attempt, including a retry
      // of the same scene. Already-completed, authorized buffers remain usable.
      job.abort();signal?.removeEventListener('abort',cancel);
      if(this.prepareJob===job)this.prepareJob=null;
    }
  }
  update(t, playing, speed=1, {waiting=false,idleMs=0,leadMs=0,untilMs=Infinity}={}) {
    this.lastPosition=t;
    if(!this.ready||this.context?.state!=='running'){this.stop();return;}
    // A recovering seat has an authoritative finite interval. The AudioContext
    // can keep running for seconds without the next rAF; enforce the end on the
    // audio thread itself, not just on the next film tick. Ordinary play is unbounded.
    const edge=Number.isFinite(untilMs)?Math.max(0,untilMs):Infinity;
    if(edge!==this.untilMs){this.stopVoices();this.untilMs=edge;}
    const pre=Math.max(0,Math.min(5000,Number(leadMs)||0))/1000;
    this.longBed.run(playing||waiting,pre,edge===Infinity?null:{key:String(this.key)+'@'+edge,ms:Math.max(0,edge-t)});
    if(!playing){if(this.nodes.size||this.ducked)this.stopVoices();if(waiting)this.waitBed(t,idleMs);else this.stopBed();return;}
    this.stopBed();
    const now=this.context.currentTime; let talk=false;
    for(const c of this.cues){
      const file=this.cache.get(c.url); if(!file) continue;
      const from=Math.max(0,c.sampleOffsetMs||0)/1000; // authorized sub-window of this same original recording
      const looping=!!(c.loop&&c.fxId&&c.bus==='ambience');const full=looping?c.durationMs:Math.min((file.buffer.duration-from)*1000,c.durationMs||Infinity);
      const limit=Math.min(full,edge-c.atMs);if(limit<=0) continue;
      // Do not bend the pitch of spoken words in response to LAN jitter.
      const audioRate=c.bus==='ambience'?speed:1;
      if(c.atMs<=t && t<c.atMs+limit && c.bus!=='ambience') talk=true;
      const key=keyOf(c); const existing=this.nodes.get(key);
      if(existing){if(existing.source && existing.speed!==audioRate){existing.source.playbackRate.setTargetAtTime(audioRate,now,.08);existing.speed=audioRate;}continue;}
      // Look ahead on the AudioContext, not a future rAF: a 4-fps canvas does
      // not own speech onset. All queued nodes are stopped on coordinated hold.
      if(c.atMs>t+1500 || c.atMs+limit<=t)continue;
      const once=!looping, floor=once?(this.heard.get(key)||0):0;
      if(once&&floor>=limit/1000-.001)continue;
      const relative=(t-c.atMs)/1000,offset=Math.max(0,relative,floor);
      const delay=Math.max(0,offset-relative)/Math.max(.01,speed);
      // A seek backwards defers the unheard suffix; it does not play it early.
      const speechLease=edge===Infinity&&c.bus!=='ambience'&&Number.isFinite(this.speechUntil);
      if(delay>1.5||(speechLease&&now+pre+delay>=this.speechUntil))continue;
      const source=this.context.createBufferSource(); source.buffer=file.buffer; source.connect(dialogueInput(this,c,c.bus));
      source.playbackRate.value=audioRate;
      const n={source,speed:audioRate,offset,when:now+pre+delay,limit:limit/1000,once}; this.nodes.set(key,n);
      source.onended=()=>{try{source.disconnect();}catch{} if(this.nodes.get(key)===n){n.source=null;this.remember(key,n,this.context.currentTime,true);
        if(n.speechStop!=null&&n.speechStop<n.speechEnd){this.nodes.delete(key);this.speechMiss=true;}}};
      if(looping){source.loop=true;source.start(now+pre+delay,offset%file.buffer.duration);source.stop(now+pre+delay+Math.max(0,limit/1000-offset)/audioRate);}
      else{source.start(now+pre+delay,from+offset,Math.max(0,limit/1000-offset));
        if(speechLease){n.speechEnd=n.when+n.limit-n.offset;this.setSpeechStop(n);}}
    }
    if(this.ducked!==talk){this.ducked=talk;this.applyGain('ambience',talk?.035:.22);}
  }
  expression() {
    // The picture can rewind behind already-heard speech, and a pending
    // suffix is silent until its Web Audio start time. Drive the jaw from the
    // same authorized source/offset/horizon as the mixer, not the film clock.
    const now=this.context?.currentTime;
    if(this.ready&&this.context?.state==='running')for(const c of this.cues){
      if(!c.speaker||c.bus==='ambience')continue;
      const n=this.nodes.get(keyOf(c));if(!n?.source||now<n.when||(n.speechStop!=null&&now>=n.speechStop))continue;
      const offset=n.offset+(now-n.when)*n.speed;
      if(offset>=n.limit||!hasSpeechAt(c,offset*1000))continue;
      if(Array.isArray(c.envelope)&&c.envelopeHz>0){const ix=offset*c.envelopeHz,k=Math.floor(ix),f=ix-k;
        return speechExpression(c,offset*1000,clamp(((c.envelope[k]||0)*(1-f)+(c.envelope[k+1]||0)*f)/255,0,1));}
      const file=this.cache.get(c.url);if(!file)continue;const ix=(offset*1000+Math.max(0,c.sampleOffsetMs||0))/file.stepMs,k=Math.floor(ix),f=ix-k;
      return speechExpression(c,offset*1000,(file.bins[k]||0)*(1-f)+(file.bins[k+1]||0)*f);
    } return {speaker:null,mouth:0};
  }
}
