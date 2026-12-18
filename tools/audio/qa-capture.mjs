/* Development-only Playwright page.add_init_script. Do not copy into the player or ZIP.
 * Records just graph edges routed into the game page's AudioContext.destination. Never
 * requests a microphone, window, desktop, system loopback or another application's audio.
 * Expose __p52AudioChunk(payload) before navigation. Concatenate "chunk" bytes in seq order.
 * Stop via await __p52StopAudio() before closing the page. Timestamp in wall-clock ms.
 */
(() => {
  'use strict';
  if (window !== window.top || typeof window.__p52AudioChunk !== 'function' ||
      typeof AudioContext === 'undefined' || typeof AudioNode === 'undefined' ||
      typeof MediaRecorder === 'undefined' || window.__p52StopAudio) return;
  const connect = AudioNode.prototype.connect, disconnect = AudioNode.prototype.disconnect;
  const outputs = new WeakMap(), taps = new Map(), keepAlive = [];
  let ctx, bus, recorder, epoch=0, seq=0, lost=0, chunkCount=0, rawBytes=0, stopping=false;
  let queue=Promise.resolve(), closed=null, settled=null, error=null;
  const now=() => performance.timeOrigin+performance.now();
  function recordError(e){ error=String(e?.message||e).slice(0,200); }
  function emit(kind, blob=null, eventTime=null) {
    const n=seq++, observedEpochMs=now();
    queue=queue.then(async () => {
      let b64='';
      if(blob) {
        const bytes=new Uint8Array(await blob.arrayBuffer());let binary='';
        for(let i=0;i<bytes.length;i+=0x4000) binary+=String.fromCharCode(...bytes.subarray(i,i+0x4000));
        b64=btoa(binary);
      }
      await window.__p52AudioChunk({kind,seq:n,t0EpochMs:epoch,observedEpochMs,eventTimeMs:eventTime,
          mime:recorder?.mimeType||'',base64:b64});
      if(blob){ chunkCount++; rawBytes+=blob.size; }
    }).catch(e => { lost++;recordError(e); });
    return queue;
  }
  function monitor() {
    if(ctx || stopping) return;
    ctx=new AudioContext({sampleRate:48000}); // isolated recording bus, never connected to speaker
    bus=ctx.createMediaStreamDestination(); bus.channelCount=2;
    const type=['audio/webm;codecs=opus','audio/ogg;codecs=opus','audio/webm'].find(x=>MediaRecorder.isTypeSupported(x));
    if(!type) throw Error('no supported audio recording codec');
    recorder=new MediaRecorder(bus.stream,{mimeType:type,audioBitsPerSecond:128000});
    recorder.addEventListener('dataavailable',e=>{ if(e.data?.size) emit('chunk',e.data,Number.isFinite(e.timecode)?e.timecode:null);});
    recorder.addEventListener('error',e=>recordError(e.error||'MediaRecorder error'));
    closed=new Promise(resolve=>{settled=resolve;});
    recorder.addEventListener('stop',()=>{emit('stop').then(settled);},{once:true});
    epoch=now(); recorder.start(500); emit('start');
    void ctx.resume().catch(recordError);
  }
  function mirror(node,dest,out) {
    if(stopping || dest!==node.context.destination || !(node.context instanceof AudioContext)) return;
    monitor(); if(!bus) return;
    let tap=taps.get(node.context);
    if(!tap) {
      // MediaStream bridges contexts without crossing the separately isolated browser sessions.
      tap=node.context.createMediaStreamDestination(); tap.channelCount=2;
      const source=ctx.createMediaStreamSource(tap.stream);connect.call(source,bus);
      taps.set(node.context,tap);keepAlive.push(source);
    }
    let edges=outputs.get(node);
    if(!edges){edges=new Set();outputs.set(node,edges);}
    if(!edges.has(out)){connect.call(node,tap,out,0);edges.add(out);}
  }
  AudioNode.prototype.connect=function(destination,...args){
    const val=connect.call(this,destination,...args);
    try {mirror(this,destination,args[0]??0);}catch(e){recordError(e);}
    return val;
  };
  AudioNode.prototype.disconnect=function(...args){
    const val=disconnect.apply(this,args); // preserve native overloads/errors
    const edges=outputs.get(this),tap=taps.get(this.context);
    if(!edges||!tap)return val;
    try {
      if(!args.length)edges.clear(); // original disconnect removed the copies, too
      else if(typeof args[0]==='number')edges.delete(args[0]);
      else if(args[0]===this.context.destination){
        const selected=args.length>1?[args[1]]:[...edges];
        for(const n of selected){if(edges.has(n)){disconnect.call(this,tap,n,0);edges.delete(n);}}
      }
    }catch(e){recordError(e);}
    return val;
  };
  function arm(){try{monitor();if(ctx?.state==='suspended')void ctx.resume().catch(recordError);}catch(e){recordError(e);}}
  addEventListener('pointerdown',arm,{capture:true,passive:true});addEventListener('keydown',arm,{capture:true,passive:true});
  // Optional tester-side arm on a fresh page allows model loading silence to be recorded.
  window.__p52StartAudio=arm;
  window.__p52AudioState=()=>({t0EpochMs:epoch,seq,chunkCount,rawBytes,lost,error,graphCount:taps.size,
      state:recorder?.state||'unarmed',context:ctx?.state||'unarmed',mime:recorder?.mimeType||''});
  window.__p52StopAudio=async()=>{
    if(!stopping) {
      stopping=true;
      removeEventListener('pointerdown',arm,true);removeEventListener('keydown',arm,true);
      if(recorder && recorder.state!=='inactive')recorder.stop();
    }
    if(closed)await closed;
    if(ctx && ctx.state!=='closed')await ctx.close();
    for(const t of taps.values())for(const tr of t.stream.getTracks())tr.stop();
    if(bus)for(const tr of bus.stream.getTracks())tr.stop();
    return window.__p52AudioState();
  };
})();
