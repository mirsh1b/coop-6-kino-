import {localMedia} from './mixer.mjs';
const clamp=(v,a,b)=>Math.min(b,Math.max(a,v));
export function shotsAt(shots,time,end=Infinity){
 // At a decision hold the *last displayed* shot, never the first frame of an
 // adjacent event. At an ordinary edit point the incoming shot wins.
 const t=end>0&&time>=end?Math.max(0,end-.001):Math.max(0,time);
 return (shots||[]).filter(s=>s.atMs<=t&&t<s.atMs+s.durationMs);
}
function descriptor(shot,pose,scene){return {...(shot.visual||{}),shotId:shot.id,role:pose.role,character:pose.character||pose.role,variant:shot.variant||shot.visual?.variant||'base',cameraId:shot.cameraId||shot.visual?.cameraId||pose.role,
 takeId:scene.take?.id||scene.takeId||null,takeOffsetMs:scene.take?.offsetMs??scene.takeOffsetMs??0,takeDurationMs:scene.take?.totalMs??scene.takeDurationMs??0,
 shotDurationMs:shot.durationMs};}
const clipKey=s=>s.id+'@'+s.atMs+'@'+(s.cameraId||'')+'@'+(s.variant||'');
async function loaded(el,event,signal){
 if(signal?.aborted)throw new DOMException('Aborted','AbortError');
 return new Promise((ok,no)=>{const done=fn=>v=>{el.removeEventListener(event,on);el.removeEventListener('error',bad);signal?.removeEventListener('abort',cancel);clearTimeout(timer);fn(v);},on=done(ok),bad=done(()=>no(Error('Не удалось декодировать изображение'))),cancel=done(()=>no(new DOMException('Aborted','AbortError')));const timer=setTimeout(bad,12000);el.addEventListener(event,on,{once:true});el.addEventListener('error',bad,{once:true});signal?.addEventListener('abort',cancel,{once:true});});
}
export class Picture {
 constructor({canvas,still,film,loader=()=>import('/assets/visual/stage.mjs')}){
  this.canvas=canvas;this.still=still;this.film=film;this.loader=loader;this.stage=null;this.scene=null;this.pose=null;
  this.generation=0;this.prepared=new Map();this.currentKey='';this.pendingKey='';this.selection=null;this.current=null;this.problem=null;
  this.media=new Map();this.lastVideoSync=0;this.stageName='';
 }
 async prepare(scene,pose,signal){
  const gen=++this.generation;this.problem=null;this.pendingKey='';this.currentKey='';this.current=null;
  if(!scene?.shots?.length)throw Error('Для этой сцены ещё нет разрешённых планов.');
  const desc=new Map(),assets=new Map();const hasStage=scene.shots.some(s=>s.kind==='stage');
  for(const s of scene.shots){if(!Number.isFinite(s.atMs)||!Number.isFinite(s.durationMs)||s.durationMs<=0)throw Error('Нет монтажной длительности плана.');
   if(s.kind==='stage')desc.set(clipKey(s),descriptor(s,pose,scene));}
  if(hasStage&&!this.stage){const mod=await this.loader();if(typeof mod.createStage!=='function')throw Error('Нет модуля постановки.');this.stage=await mod.createStage(this.canvas);}
  // Prepare only THIS projection. A private cast/clip never enters a global preload.
  for(const s of scene.shots){if(signal?.aborted||gen!==this.generation)throw new DOMException('Aborted','AbortError');
   if(s.kind==='stage'){
    const d=desc.get(clipKey(s));if(typeof this.stage.preload==='function')await this.stage.preload(d);else await this.stage.prepare(d);
   }else if(['image','still','portrait','video','clip'].includes(s.kind)){
    const url=localMedia(s.url);if(assets.has(url))continue;const video=['video','clip'].includes(s.kind);
    let x=this.media.get(url);if(!x){
     x=video?document.createElement('video'):new Image(); x.alt=''; if(video){x.playsInline=true;x.muted=true;x.preload='auto';}
     const wait=loaded(x,video?'loadeddata':'load',signal);x.src=url;if(video)x.load();await wait;if(!video&&x.decode)await x.decode();
    }assets.set(url,x);
   }else throw Error('Неизвестный тип плана.');
  }
  if(signal?.aborted||gen!==this.generation)throw new DOMException('Aborted','AbortError');
  if(!shotsAt(scene.shots,0,scene.durationMs).length)throw Error('Начало плана не размечено.');
  for(const [url,node] of this.media){if(!assets.has(url)){node.pause?.();node.remove();node.removeAttribute('src');node.load?.();}}
  this.media=assets;this.prepared=desc;this.scene=scene;this.pose=pose;
  const first=this.pick(0);await this.activate(first);
 }
 candidates(time){return this.scene?shotsAt(this.scene.shots,time,this.scene.durationMs):[];}
 pick(time){const a=this.candidates(time);if(!a.length)return null;
   if(this.selection&&!this.scene.cameraLock){const sh=a.find(x=>x.cameraId===this.selection);if(sh)return sh;}
   return a.find(x=>x.cameraId===this.pose?.role)||a.find(x=>!x.cameraId)||a[0];}
 cameras(time){if(this.scene?.cameraLock||this.scene?.take||this.scene?.takeId)return [];const out=[];for(const s of this.candidates(time)){
   if(s.cameraId&&!out.some(x=>x.id===s.cameraId))out.push({id:s.cameraId,label:s.cameraLabel||`Камера ${out.length+1}`});}return out.length>1?out:[];}
 nextCamera(time){const cams=this.cameras(time);if(!cams.length)return;const id=this.pick(time)?.cameraId;this.selection=cams[(cams.findIndex(c=>c.id===id)+1)%cams.length].id;}
 show(node){this.canvas.hidden=this.canvas!==node;this.still.hidden=true;this.film.hidden=true;for(const el of this.media.values()){
    if(el!==node){el.hidden=true;el.pause?.();}else if(!el.isConnected){this.canvas.parentElement.append(el);el.hidden=false;}else el.hidden=false;
   }}
 async activate(s){if(!s)throw Error('В монтажной шкале есть пропуск.');const gen=this.generation,key=clipKey(s);if(key===this.currentKey)return;this.pendingKey=key;
  if(s.kind==='stage'){await this.stage.prepare(this.prepared.get(key));if(gen!==this.generation||this.pendingKey!==key)return;this.show(this.canvas);}
  else{const node=this.media.get(localMedia(s.url));if(!node)throw Error('План не был предзагружен.');this.show(node);}
  this.currentKey=key;this.pendingKey='';this.current=s;this.lastVideoSync=-Infinity;
 }
 draw(time,{playing=false,waiting=false,idleMs=0,speaker=null,mouth=0,rate=1,now=performance.now()}={}){
  if(!this.scene || this.problem)return null;const s=this.pick(time);if(!s){this.problem=Error('Пропуск в монтажной шкале.');return null;}
  const key=clipKey(s);if(this.currentKey!==key){if(this.pendingKey!==key)this.activate(s).catch(e=>{this.problem=e;});return this.current;}
  const local=clamp(time-s.atMs,0,s.durationMs), take=this.scene.take||null;
  if(s.kind==='stage'){try{this.stage.draw(local,{speaker,mouth,waiting,idleMs:waiting?idleMs:0,sceneTimeMs:time,takeId:take?.id||this.scene.takeId||null,takeTimeMs:(take?.offsetMs??this.scene.takeOffsetMs??0)+time,paused:!playing&&!waiting});}catch(e){this.problem=e;}}
  else if(['video','clip'].includes(s.kind)){const n=this.media.get(localMedia(s.url));const duration=Number.isFinite(n.duration)?n.duration:local/1000;
   const target=Math.max(0,Math.min(local/1000,duration-.001));const diff=target-n.currentTime;
   if(this.lastVideoSync===-Infinity || !playing && Math.abs(diff)>.055){n.currentTime=target;this.lastVideoSync=now;}
   else if(playing && now-this.lastVideoSync>300){if(Math.abs(diff)>.18){this.problem=Error('Видеоплан потерял синхронизацию.');return s;}n.playbackRate=clamp(rate+diff*.25,.93,1.07);this.lastVideoSync=now;}
   if(playing&&n.paused&&!n.ended){n.play().catch(e=>{this.problem=e;});}else if(!playing&&!n.paused)n.pause();
  }
  return s;
 }
 reset(){this.generation++;this.scene=null;this.current=null;this.currentKey='';this.pendingKey='';this.selection=null;for(const n of this.media.values()){n.pause?.();n.remove();}this.media.clear();this.show(null);this.stage?.dispose?.();this.stage=null;}
}
