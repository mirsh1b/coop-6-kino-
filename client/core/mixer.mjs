// Speech, radio and room tone share a sample-accurate Web Audio clock. Audio is
// attached to scene events (not camera changes) and is never synthesized online.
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
export class SceneMixer {
  constructor({ context, fetcher=globalThis.fetch?.bind(globalThis), base=globalThis.location?.href }={}) {
    this.context=context; this.fetcher=fetcher; this.base=base; this.sends={};
    this.volumes={speech:1,radio:.92,ambience:.68}; this.cache=new Map();
    this.jobs=new Map(); this.nodes=new Map(); this.cues=[]; this.key=null;
    this.ducked=false; this.initialized=false; this.ready=false; this.lastPosition=0;
  }
  async unlock() {
    if (!this.context) { const C=globalThis.AudioContext||globalThis.webkitAudioContext;
      if (!C) throw Error('Браузер не поддерживает звук. Откройте ссылку в Edge или Chrome.');
      this.context=new C({latencyHint:'interactive'});
    }
    if (!this.initialized) {
      for(const bus of BUSES) { const gain=this.context.createGain(); gain.gain.value=this.volumes[bus]; gain.connect(this.context.destination); this.sends[bus]=gain; }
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
  stop() {
    for(const n of this.nodes.values()) if(n.source) { n.source.onended=null; try { n.source.stop(); n.source.disconnect(); } catch {} }
    this.nodes.clear(); if(this.ducked){this.ducked=false;this.applyGain('ambience');}
  }
  async prepare(sceneKey, cues, signal) {
    if(!this.initialized) throw Error('Сначала включите звук.');
    if(this.key!==sceneKey) { this.stop(); this.cues=[]; this.key=sceneKey; }
    const tracks=(cues||[]).filter(c=>c.url);
    const handles=new Set(tracks.map(c=>localMedia(c.url,this.base)));
    for(const url of this.cache.keys()) if(!handles.has(url))this.cache.delete(url);
    const list=[...handles]; let i=0;
    const run=async()=>{while(i<list.length){const url=list[i++];if(this.cache.has(url)) continue;
      if(signal?.aborted) throw new DOMException('Aborted','AbortError');
      const response=await this.fetcher(url,{signal,credentials:'same-origin',cache:'no-store'});
      if(!response.ok) throw Error('Не удалось получить звуковую дорожку');
      const buffer=await this.context.decodeAudioData(await response.arrayBuffer());
      if(!Number.isFinite(buffer.duration)||buffer.duration<=.02)throw Error('Пустая звуковая дорожка');
      if(signal?.aborted || this.key!==sceneKey) throw new DOMException('Aborted','AbortError');
      this.cache.set(url,{buffer,...envelope(buffer)});
    }};
    await Promise.all(Array.from({length:Math.min(3,list.length)},run));
    if(this.key!==sceneKey || signal?.aborted)throw new DOMException('Aborted','AbortError');
    this.cues=tracks.map(c=>({...c,bus:BUSES.includes(c.bus)?c.bus:'speech',url:localMedia(c.url,this.base)}));
  }
  update(t, playing, speed=1) {
    this.lastPosition=t;
    if(!playing || !this.ready || this.context?.state!=='running') { if(this.nodes.size||this.ducked)this.stop(); return; }
    const now=this.context.currentTime; let talk=false;
    for(const c of this.cues){
      const file=this.cache.get(c.url); if(!file) continue;
      const limit=Math.min(file.buffer.duration*1000,c.durationMs||Infinity);
      if(c.atMs<=t && t<c.atMs+limit && c.bus!=='ambience') talk=true;
      const key=keyOf(c); const existing=this.nodes.get(key);
      if(existing){if(existing.source && existing.speed!==speed){existing.source.playbackRate.setTargetAtTime(speed,now,.08);existing.speed=speed;}continue;}
      if(c.atMs>t+90 || c.atMs+limit<=t)continue;
      const source=this.context.createBufferSource(); source.buffer=file.buffer; source.connect(this.sends[c.bus]);
      source.playbackRate.value=speed;
      const n={source,speed}; this.nodes.set(key,n);
      source.onended=()=>{try{source.disconnect();}catch{} if(this.nodes.get(key)===n)n.source=null;};
      const offset=Math.max(0,(t-c.atMs)/1000), delay=Math.max(0,(c.atMs-t)/1000)/speed;
      source.start(now+delay,offset,Math.max(0,limit/1000-offset));
    }
    if(this.ducked!==talk){this.ducked=talk;this.applyGain('ambience',talk?.035:.22);}
  }
  expression(t) {
    // Driven by the current utterance's recorded amplitude, not a talk loop.
    for(const c of this.cues){if(c.bus==='ambience'||t<c.atMs||t>=c.atMs+c.durationMs) continue;
      const f=this.cache.get(c.url);if(!f)continue;const ix=(t-c.atMs)/f.stepMs,k=Math.floor(ix);
      return {speaker:c.speaker||null,mouth:(f.bins[k]||0)*(1-ix+k)+(f.bins[k+1]||0)*(ix-k)};
    } return {speaker:null,mouth:0};
  }
}
