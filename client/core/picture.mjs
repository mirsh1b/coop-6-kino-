import {ChoiceInputPriority} from './input-priority.mjs';
import {GRAPHICS_PROFILE} from './quality.mjs';
import {localMedia} from './mixer.mjs';
const clamp=(v,a,b)=>Math.min(b,Math.max(a,v));
export function shotsAt(shots,time,end=Infinity){
 // At a decision hold the *last displayed* shot, never the first frame of an
 // adjacent event. At an ordinary edit point the incoming shot wins.
 const t=end>0&&time>=end?Math.max(0,end-.001):Math.max(0,time);
 return (shots||[]).filter(s=>s.atMs<=t&&t<s.atMs+s.durationMs);
}
// A reviewed archival insert can revisit an already authorised stretch of a
// past take without moving the live world, hearing old dialogue or locking the
// following shot. Terms outside a marked archive are ignored.
export function visualTimeline(scene,shot,sceneMs,localMs){
 const archive=shot.frame==='archive'&&typeof shot.sourceTakeId==='string'&&Number.isFinite(shot.sourceOffsetMs)&&shot.sourceOffsetMs>=0;
 if(archive)return {takeId:shot.sourceTakeId,takeTimeMs:shot.sourceOffsetMs+localMs,archive:true};
 const take=scene.take||null;return {takeId:take?.id||scene.takeId||null,takeTimeMs:(take?.offsetMs??scene.takeOffsetMs??0)+sceneMs,archive:false};
}
function descriptor(shot,pose,scene){return {...(shot.visual||{}),shotId:shot.id,role:pose.role,character:pose.character||pose.role,variant:shot.variant||shot.visual?.variant||'base',cameraId:shot.cameraId||shot.visual?.cameraId||pose.role,
 takeId:scene.take?.id||scene.takeId||null,takeOffsetMs:scene.take?.offsetMs??scene.takeOffsetMs??0,takeDurationMs:scene.take?.totalMs??scene.takeDurationMs??0,
 shotDurationMs:shot.durationMs,...(shot.frame==='archive'&&shot.sourceTakeId?{sourceTakeId:shot.sourceTakeId,sourceOffsetMs:shot.sourceOffsetMs}:{} )};}
const clipKey=s=>s.id+'@'+s.atMs+'@'+(s.cameraId||'')+'@'+(s.variant||'');
async function loaded(el,event,signal){
 if(signal?.aborted)throw new DOMException('Aborted','AbortError');
 return new Promise((ok,no)=>{const done=fn=>v=>{el.removeEventListener(event,on);el.removeEventListener('error',bad);signal?.removeEventListener('abort',cancel);clearTimeout(timer);fn(v);},on=done(ok),bad=done(()=>no(Error('Не удалось декодировать изображение'))),cancel=done(()=>no(new DOMException('Aborted','AbortError')));const timer=setTimeout(bad,12000);el.addEventListener(event,on,{once:true});el.addEventListener('error',bad,{once:true});signal?.addEventListener('abort',cancel,{once:true});});
}
export class Picture {
 constructor({canvas,still,film,onStageInterrupted,loader=()=>import('/assets/visual/stage.mjs')}){
  this.canvas=canvas;this.still=still;this.film=film;this.loader=loader;this.onStageInterrupted=onStageInterrupted;this.contextError=null;this.stageProjected=false;this.stage=null;this.scene=null;this.pose=null;
  this.rasterMode='native';this.reducedMotion=globalThis.matchMedia?.('(prefers-reduced-motion: reduce)');this.inputPriority=new ChoiceInputPriority();this.choiceSurface=null;this.generation=0;this.lastSubmitted=null;this.prepared=new Map();this.currentKey='';this.pendingKey='';this.selection=null;this.current=null;this.problem=null;
  // A restored context does not restore the pixels of the old canvas or the
  // generated environment targets. Never use restore as proof of presentation.
  for(const name of ['webglcontextlost','webglcontextrestored'])this.canvas.addEventListener?.(name,()=>this.interruptContext());
  this.media=new Map();this.videoFrames=new WeakMap();this.presentation=null;this.sequence=0;this.lastVideoSync=0;
 }
 // Selecting a mode does not erase the existing canvas. Reallocate only in
 // the next real stage.draw, and do not retain its predecessor as that frame.
 setRasterMode(value){const mode=value==='smooth'?'smooth':'native';if(mode===this.rasterMode)return;
  this.stopPeerAmbient();this.witness=null;this.rasterMode=mode;this.lastSubmitted=null;this.choiceSurface=null;this.presentation=null;this.stage?.setRasterMode?.(mode);
 }
 interruptContext(){
  this.stopPeerAmbient();this.witness=null;this.choiceSurface=null;this.lastSubmitted=null;this.presentation=null;
  if(!this.stage&&!this.opening?.building)return;
  this.contextError??=Object.assign(Error('Потерян контекст WebGL 2.'),{code:'high-context-lost'});
  if(this.stageProjected&&this.problem!==this.contextError){this.problem=this.contextError;this.onStageInterrupted?.(this.contextError);}
 }
 // The native lost flag can precede DOM event delivery. Check it before an
 // outstanding stage submission can become a compositor witness on another beat.
 checkStage(){if(this.stageProjected&&(this.contextError||this.stage?.contextLost?.()))this.interruptContext();}
 // The canvas has one Stage owner. Multiple projections may share its opening;
 // a reset revokes that ownership even while a module or async factory is pending.
 openStage(){
  if(this.stage)return Promise.resolve(this.stage);if(this.opening)return this.opening.ready;
  const ticket={building:false};this.opening=ticket;
  const valid=()=>{if(this.opening!==ticket)throw new DOMException('Aborted','AbortError');};
  ticket.ready=(async()=>{try{
   if(this.canvas.dataset)this.canvas.dataset.graphicsQuality=GRAPHICS_PROFILE;const mod=await this.loader();valid();
   if(typeof mod.createStage!=='function')throw Error('Нет модуля постановки.');
   if(this.retiring)await this.retiring;valid();ticket.building=true;
   const stage=await mod.createStage(this.canvas);if(this.opening!==ticket){await stage.dispose?.();valid();}
   stage.setRasterMode?.(this.rasterMode);this.stage=stage;return stage;
  }finally{if(this.opening===ticket)this.opening=null;}})();return ticket.ready;
 }
 async prepare(scene,pose,signal){
  // Within a chapter adjacent lenses deliberately share their warm stage.
  // A new chapter acquires a new projection; retire the previous chapter's GPU
  // models before preloading it. Do not disturb an explicitly continuous take.
  if(scene?.shots?.length&&this.scene?.chapter&&scene.chapter&&this.scene.chapter!==scene.chapter&&
     !(this.scene.take?.id&&this.scene.take.id===scene.take?.id))this.reset();
  this.stopPeerAmbient();this.witness=null;const gen=++this.generation;this.choiceSurface=null;this.inputPriority.clear();this.lastSubmitted=null;this.problem=null;this.presentation=null;this.pendingKey='';this.currentKey='';this.current=null;
  if(!scene?.shots?.length)throw Error('Для этой сцены ещё нет разрешённых планов.');
  const desc=new Map(),assets=new Map();const hasStage=scene.shots.some(s=>s.kind==='stage');this.stageProjected=hasStage;this.checkStage();if(hasStage&&this.contextError)throw this.contextError;
  for(const s of scene.shots){if(!Number.isFinite(s.atMs)||!Number.isFinite(s.durationMs)||s.durationMs<=0)throw Error('Нет монтажной длительности плана.');
   if(s.kind==='stage')desc.set(clipKey(s),descriptor(s,pose,scene));}
  if(hasStage&&!this.stage)await this.openStage();
  // The Stage caches shared worlds and source models, but each shot may have
  // its own camera track. Overlap two authorized preloads so a slow LAN does
  // not charge one complete round trip per shot. Never parallelize prepare():
  // unlike preload it can install a new lens on the physical canvas.
  const current=()=>{if(signal?.aborted||gen!==this.generation)throw new DOMException('Aborted','AbortError');};
  current();const stage=this.stage,parallel=hasStage&&typeof stage.preload==='function';stage?.setProjectionSignal?.(signal);
  if(parallel){const tickets=[...desc.values()];let next=0,failed=false;
   const worker=async()=>{while(!failed&&next<tickets.length){current();const ticket=tickets[next++];
    try{await stage.preload(ticket);}catch(e){failed=true;throw e;}}};
   await Promise.all([worker(),worker()]);
  }
  // Prepare only THIS projection. A private cast/clip never enters a global preload.
  for(const s of scene.shots){current();
   if(s.kind==='stage'){
    if(!parallel)await stage.prepare(desc.get(clipKey(s)));
   }else if(['image','still','portrait','video','clip'].includes(s.kind)){
    const url=localMedia(s.url);if(assets.has(url))continue;const video=['video','clip'].includes(s.kind);
    let x=this.media.get(url);if(!x){
     x=video?document.createElement('video'):new Image(); x.alt=''; if(video){x.playsInline=true;x.muted=true;x.preload='auto';}
     const wait=loaded(x,video?'loadeddata':'load',signal);x.src=url;if(video)x.load();await wait;if(!video&&x.decode)await x.decode();
    }if(video){if(!Number.isFinite(x.duration)||x.duration*1000+80<s.durationMs)throw Error('Видеоплан короче монтажной шкалы.');this.watchVideo(x);}assets.set(url,x);
   }else throw Error('Неизвестный тип плана.');
  }
  if(signal?.aborted||gen!==this.generation)throw new DOMException('Aborted','AbortError');
  if(!shotsAt(scene.shots,0,scene.durationMs).length)throw Error('Начало плана не размечено.');
  for(const [url,node] of this.media){if(!assets.has(url)){this.releaseNode(node);}}
  this.media=assets;this.prepared=desc;this.scene=scene;this.pose=pose;
  const first=this.pick(0);await this.activate(first);
 }
 watchVideo(node){if(this.videoFrames.has(node))return;const record={mediaMs:null,serial:0,lastRead:-1,active:true,callback:null};this.videoFrames.set(node,record);
  if(node.requestVideoFrameCallback){const tick=(now,m)=>{if(!record.active)return;record.mediaMs=m.mediaTime*1000;record.serial=m.presentedFrames;record.callback=node.requestVideoFrameCallback(tick);};record.callback=node.requestVideoFrameCallback(tick);}}
 releaseNode(node){const record=this.videoFrames.get(node);if(record){record.active=false;if(record.callback!==null)node.cancelVideoFrameCallback?.(record.callback);this.videoFrames.delete(node);}node.pause?.();node.remove();node.removeAttribute('src');node.load?.();}
 stamp(ms,kind,width,height,backend,dropped=0){this.presentation={seq:++this.sequence,ms,kind,width:Math.max(0,Number(width)||0),height:Math.max(0,Number(height)||0),backend,dropped};}
 candidates(time){return this.scene?shotsAt(this.scene.shots,time,this.scene.durationMs):[];}
 pick(time){const a=this.candidates(time);if(!a.length)return null;
   if(this.selection&&!this.scene.cameraLock){const sh=a.find(x=>x.cameraId===this.selection);if(sh)return sh;}
   // An authored .HQ bodycam is this wounded seat's primary field source, not
   // an extra cam-* feed. An explicit player selection above still wins.
   return a.find(x=>x.cameraId===this.pose?.role)||a.find(x=>x.frame==='bodycam'&&x.id?.endsWith('.HQ')&&x.cameraId?.startsWith('hq-'))||a.find(x=>!x.cameraId)||a[0];}
 cameras(time){if(this.scene?.cameraLock||this.scene?.take||this.scene?.takeId)return [];const out=[];for(const s of this.candidates(time)){
   if(s.cameraId&&!out.some(x=>x.id===s.cameraId))out.push({id:s.cameraId,label:s.cameraLabel||`Камера ${out.length+1}`});}return out.length>1?out:[];}
 nextCamera(time){const cams=this.cameras(time);if(!cams.length)return;const id=this.pick(time)?.cameraId;this.selection=cams[(cams.findIndex(c=>c.id===id)+1)%cams.length].id;}
 show(node){this.canvas.hidden=this.canvas!==node;this.still.hidden=true;this.film.hidden=true;for(const el of this.media.values()){
    if(el!==node){el.hidden=true;el.pause?.();}else if(!el.isConnected){this.canvas.parentElement.append(el);el.hidden=false;}else el.hidden=false;
   }}
 async activate(s){if(!s)throw Error('В монтажной шкале есть пропуск.');const gen=this.generation,key=clipKey(s);if(key===this.currentKey)return;this.pendingKey=key;
  if(s.kind==='stage'){await this.stage.prepare(this.prepared.get(key));if(gen!==this.generation||this.pendingKey!==key)return;this.show(this.canvas);}
  else{const node=this.media.get(localMedia(s.url));if(!node)throw Error('План не был предзагружен.');this.show(node);}
  this.stopPeerAmbient();this.witness=null;this.currentKey=key;this.pendingKey='';this.choiceSurface=null;this.lastSubmitted=null;this.current=s;this.lastVideoSync=-Infinity;
 }
 // Keep an actual in-play submission only after Screen's next visible
 // compositor beat. Neither an elapsed poll nor a preflight frame may create
 // this anchor. It is local and is invalidated on every grant/lens/size change.
 noteWitness(ack){const pose=this.lastSubmitted;
  if(ack?.scope&&pose&&pose.shot===this.current&&Math.round(pose.time)===ack.ms)this.witness={rev:ack.rev,scope:ack.scope,ms:ack.ms,pose};
 }
 stopPeerAmbient(){this.peerAmbient?.animation?.cancel();this.peerAmbient=null;}
 drawPeerAmbient(state,ack,now){
  const me=state.self,proof=this.witness,shot=this.current,c=this.canvas,reasons=state.pauseReasons||[];
  // A submitted ballot already has normal authored idles. This path is for a
  // healthy viewer of a live cut, not boot, one's own recovery, or a pause.
  const peerHold=state.paused&&reasons.some(r=>['connection','background','loading','recovery','drift','media'].includes(r));
  const tail=!state.paused&&state.endBarrier&&ack?.ms===this.scene?.durationMs;
  if(this.reducedMotion?.matches||state.phase!=='playing'||!(peerHold||tail)||reasons.includes('manual')||
   !me||me.needsLoad||me.manualPause||me.recovery||me.holds?.length||this.problem||this.pendingKey||
   !state.sceneTag||ack?.scope!==state.sceneTag||proof?.scope!==state.sceneTag||proof.rev!==state.sceneRev||
   ack.rev!==proof.rev||ack.ms!==proof.ms||me.role!==this.pose?.role||me.character!==this.pose?.character||state.scene?.id!==this.scene?.id||shot?.kind!=='stage'||shot.insert||
   ['archive','credits','phone'].includes(shot.frame)||shot!==proof.pose.shot||c.hidden||c.isConnected===false||
   !this.stage?.canRetainFrame?.())return null;
  const a=proof.pose;if(a.w!==(c.clientWidth||c.width)||a.h!==(c.clientHeight||c.height)||a.bw!==c.width||a.bh!==c.height||
    a.dpr!==(globalThis.devicePixelRatio||1))return null;
  const local=clamp(a.time-shot.atMs,0,shot.durationMs),timeline=visualTimeline(this.scene,shot,a.time,local);
  const pose=(idleMs,waiting)=>({speaker:a.speaker,mouth:a.mouth,viseme:a.viseme,waiting,idleMs,paused:!waiting,finalFrame:!waiting,sceneTimeMs:a.time,...timeline});
  try{
   if(this.peerAmbient?.anchor!==a){
    this.stopPeerAmbient();
    // An intervening ordinary hold may have painted a different sample of this
    // same lens. Put the witnessed one back before animating any of its pixels.
    if(this.lastSubmitted!==a&&!this.stage.draw(local,pose(0,false)))return null;
    let animation;try{animation=c.animate?.([{transform:'scale(1)'},{transform:'scale(1.016)'}],
     {duration:4200,easing:'ease-in-out',iterations:Infinity,direction:'alternate'});}catch{/* Optional compositor effect: native idles remain available. */}
    this.peerAmbient={anchor:a,animation,since:now,last:-Infinity};this.lastSubmitted=null;this.choiceSurface=null;
   }
   const idle=this.peerAmbient;
   // On software leave GPU time for the partner's return: the compositor moves
   // just the already displayed canvas. On hardware also breathe the actors at
   // fixed world/shot/take time. Neither path emits a clock or frame receipt.
   if((c.dataset?.stageBackend==='hardware'||!idle.animation)&&now-idle.last>=120){
    this.stage.draw(local,pose(Math.max(0,now-idle.since),true));idle.last=now;
   }
   this.presentation=null;return shot;
  }catch(e){this.stopPeerAmbient();if(e?.code==='high-context-lost')this.interruptContext();else this.problem=e;return null;}
 }
 draw(time,{playing=false,waiting=false,idleMs=0,speaker=null,mouth=0,viseme=null,rate=1,forceFinalFrame=false,retainShown=false,inactiveFreeze=false,interactiveChoice=false,now=performance.now()}={}){
  this.stopPeerAmbient();if(waiting&&this.reducedMotion?.matches)idleMs=0;
  this.presentation=null;if(!this.scene || this.problem)return null;const s=this.pick(time);if(!s){this.problem=Error('Пропуск в монтажной шкале.');return null;}
  const key=clipKey(s);if(this.currentKey!==key){if(this.pendingKey!==key){const gen=this.generation;this.activate(s).catch(e=>{if(gen===this.generation&&this.pendingKey===key)this.problem=e;});}return this.current;}
  const local=clamp(time-s.atMs,0,s.durationMs),timeline=visualTimeline(this.scene,s,time,local);
  if(s.kind==='stage'){try{
   // A slow adapter can otherwise redraw the same waiting pose on every beat,
   // competing with the real two-seat rendezvous. Retain only a previously
   // submitted exact pose after Screen witnessed that cursor on a compositor beat.
   // Do not stamp a new presentation, even for the last frame of a scene.
   const last=this.lastSubmitted,w=this.canvas.clientWidth||this.canvas.width,h=this.canvas.clientHeight||this.canvas.height;
   // With no possible in-play receipt, repeating an identical uploaded pose
   // cannot make progress. When the clock is eligible again, ordinary draw
   // rules apply: no presentation was manufactured during this freeze.
   const frozen=inactiveFreeze&&!playing&&!waiting&&!forceFinalFrame&&!this.canvas.hidden&&this.canvas.isConnected!==false&&last?.bw===this.canvas.width&&last?.bh===this.canvas.height&&last?.dpr===(globalThis.devicePixelRatio||1);
   if((retainShown||frozen)&&!waiting&&last?.shot===s&&last.time===time&&last.speaker===speaker&&last.mouth===mouth&&((!last.viseme&&!viseme)||last.viseme?.every((v,i)=>v===viseme?.[i]))&&last.w===w&&last.h===h&&this.stage.canRetainFrame?.())return s;
   const softBallot=waiting&&interactiveChoice&&!playing&&this.canvas.dataset?.stageBackend==='software';
   const wall=softBallot?performance.now():0;
   if(softBallot){this.inputPriority.beat(wall);const surface=this.choiceSurface;
    if(this.inputPriority.defer(wall)&&surface?.shot===s&&surface.time===time&&surface.w===w&&surface.h===h&&surface.bw===this.canvas.width&&surface.bh===this.canvas.height&&surface.dpr===(globalThis.devicePixelRatio||1)&&!this.canvas.hidden&&this.stage.canRetainFrame?.())return s;
   }else{this.choiceSurface=null;this.inputPriority.clear();}
   const submitted=this.stage.draw(local,{speaker,mouth,viseme,waiting,finalFrame:forceFinalFrame||time>=this.scene.durationMs-1,idleMs:waiting?idleMs:0,sceneTimeMs:time,...timeline,paused:!playing&&!waiting});
   if(submitted===true&&this.canvas.width>0&&this.canvas.height>0){
    if(softBallot){this.inputPriority.submitted(wall,performance.now());this.choiceSurface={shot:s,time,w,h,bw:this.canvas.width,bh:this.canvas.height,dpr:globalThis.devicePixelRatio||1};}
    this.stamp(time,'stage',this.canvas.width,this.canvas.height,this.canvas.dataset?.stageBackend||this.canvas.dataset?.backend||this.canvas.dataset?.p52Backend||'WebGL2');
    this.lastSubmitted=waiting?null:{shot:s,time,speaker,mouth,viseme,w,h,bw:this.canvas.width,bh:this.canvas.height,dpr:globalThis.devicePixelRatio||1,seq:this.sequence};
   }
  }catch(e){if(e?.code==='high-context-lost')this.interruptContext();else this.problem=e;}}
  else if(['video','clip'].includes(s.kind)){const n=this.media.get(localMedia(s.url));const duration=Number.isFinite(n.duration)?n.duration:local/1000;
   const target=Math.max(0,Math.min(local/1000,duration-.001));const diff=target-n.currentTime;
   if(this.lastVideoSync===-Infinity || !playing && Math.abs(diff)>.055){n.currentTime=target;this.lastVideoSync=now;}
   else if(playing && now-this.lastVideoSync>300){if(Math.abs(diff)>.18){this.problem=Error('Видеоплан потерял синхронизацию.');return s;}n.playbackRate=clamp(rate+diff*.25,.93,1.07);this.lastVideoSync=now;}
   const frame=this.videoFrames.get(n),quality=n.getVideoPlaybackQuality?.();
   if(frame){if(!n.requestVideoFrameCallback&&quality){frame.serial=quality.totalVideoFrames-quality.droppedVideoFrames;frame.mediaMs=n.currentTime*1000;}
    if(frame.mediaMs!==null&&frame.serial!==frame.lastRead){frame.lastRead=frame.serial;this.stamp(s.atMs+clamp(frame.mediaMs,0,s.durationMs),'video',n.videoWidth,n.videoHeight,'video',quality?.droppedVideoFrames||0);}}
   if(playing&&n.paused&&!n.ended){n.play().catch(e=>{this.problem=e;});}else if(!playing&&!n.paused)n.pause();
  }else if(['image','still','portrait'].includes(s.kind)){const n=this.media.get(localMedia(s.url));if(n?.complete&&n.naturalWidth)this.stamp(time,'still',n.naturalWidth,n.naturalHeight,'image');}
  return s;
 }
 // Return the previous *submission object*, never a new presented timestamp.
 // Source changes and context loss clear it; a resize or another shot cannot
 // turn an old physical canvas image into a newly authorized opening frame.
 zeroSurface(){const a=this.lastSubmitted,c=this.canvas;
  if(!a||a.time!==0||a.speaker!==null||a.mouth!==0||a.shot!==this.current||a.shot!==this.pick(0)||a.shot?.kind!=='stage'||this.problem||this.pendingKey)return null;
  if(c.hidden||c.isConnected===false||a.w!==(c.clientWidth||c.width)||a.h!==(c.clientHeight||c.height)||a.bw!==c.width||a.bh!==c.height||a.dpr!==(globalThis.devicePixelRatio||1)||!this.stage?.canRetainFrame?.())return null;
  return a;
 }
 reset(){this.stopPeerAmbient();this.witness=null;this.contextError=null;this.stageProjected=false;const opening=this.opening;this.opening=null;
  // An import cannot allocate after revocation. A factory already running on
  // this canvas must clean up its own renderer before its successor starts.
  if(opening?.building){const retiring=opening.ready.catch(()=>{});this.retiring=retiring;retiring.then(()=>{if(this.retiring===retiring)this.retiring=null;});}
  this.generation++;this.choiceSurface=null;this.inputPriority.clear();this.lastSubmitted=null;this.scene=null;this.current=null;this.currentKey='';this.pendingKey='';this.selection=null;for(const n of this.media.values())this.releaseNode(n);this.media.clear();this.show(null);const old=this.stage;this.stage=null;
  const release=old?.dispose?.();if(release?.then){const retiring=Promise.resolve(release).catch(()=>{});this.retiring=retiring;
   retiring.then(()=>{if(this.retiring===retiring)this.retiring=null;});}}
}
