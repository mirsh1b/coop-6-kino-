import {setText,setHidden} from './dom-state.mjs';
import {spokenResume} from './spoken-resume.mjs';
import {SPEECH_FRESH_MS} from './mixer.mjs';
import {PreflightComparison} from './preflight-comparison.mjs';
import {replacedGrant} from './projection.mjs';
import {StartGate} from './start-gate.mjs';
import {witnessedDecisionTail} from './input-priority.mjs';
import {coldScope,coldEntry} from './cold-surface.mjs';
import {ballotDisplay,ChoiceDelivery} from './choices.mjs';
import {PreflightTelemetry} from './poll-health.mjs';
import {demandDrift,promotePresentation,mayRetainPose} from './display-gate.mjs';
import {bindRasterMode,highQualityError} from './quality.mjs';
import {CatchUp} from './recovery.mjs';import {RenderMeter,performanceSink} from './metrics.mjs';import {PrivateRelay,authorizedRelay} from './relay.mjs';import {Inserts} from './inserts.mjs';import {SceneClock} from './clock.mjs';import {Picture} from './picture.mjs';import {Captions,captionSpeaker} from './captions.mjs';
const $=id=>document.getElementById(id);
const any=(a,k)=>(a||[]).includes(k);const fmt=ms=>{const s=Math.floor(Math.max(0,ms)/1000);return String(Math.floor(s/60)).padStart(2,'0')+':'+String(s%60).padStart(2,'0');};
function preference(key,def){try{const x=localStorage.getItem('p52.pref.'+key);return x===null?def:x;}catch{return def;}}
function savePref(k,v){try{localStorage.setItem('p52.pref.'+k,String(v));}catch{}}
export class Screen{
 constructor({mixer,action}){
  this.heldZero=null;this.hasPicture=false;this.preflightMetrics=new PreflightTelemetry();this.voteMetrics=new ChoiceDelivery();this.gate=new StartGate();this.preflight=null;this.firstPresented=null;this.mixer=mixer;this.catchUp=new CatchUp();this.meter=new RenderMeter(performanceSink);this.lastMarkAt=0;this.relay=new PrivateRelay(mixer);this.inserts=new Inserts($('frame'));this.action=action;this.s=null;this.clock=new SceneClock();this.picture=new Picture({canvas:$('stage'),still:$('still'),film:$('film'),onStageInterrupted:e=>this.interruptStage(e)});this.captions=new Captions($('subtitles'),$('speaker'),$('utterance'));
  bindRasterMode(this.picture,[$('render-mode'),$('lobby-render-mode')]);
  this.rev=null;this.prepared=false;this.loading=false;this.acked=false;this.localError='';this.offline=false;this.busy=false;this.key='';this.selected=null;this.holdsInFlight=new Set();this.lastFrame=0;this.choiceAt=0;this.touched=performance.now();this.frames=0;this.tag='';this.showing=false;this.raf=0;this.viewShot=null;this.noticeUntil=0;this.renderAck=null;this.pendingPresent=null;this.continuous=false;
  $('camera').addEventListener('click',()=>this.switchCamera());$('pause').addEventListener('click',()=>this.manual());$('fullscreen').addEventListener('click',()=>this.fullscreen());
  const openPrefs=()=>{if(!$('prefs').open)$('prefs').showModal();};
  $('preferences').addEventListener('click',openPrefs);$('hold-prefs').addEventListener('click',openPrefs);
  for(const bus of ['speech','radio','ambience']){const sl=$(bus+'-volume');let val=Number(preference(bus,sl.value));if(!Number.isFinite(val))val=Number(sl.value);sl.value=String(Math.min(100,Math.max(0,val)));this.mixer.setVolume(bus,Number(sl.value)/100);
   sl.addEventListener('input',()=>{this.mixer.setVolume(bus,Number(sl.value)/100);savePref(bus,sl.value);});}
  const cc=$('caption-toggle');cc.checked=preference('captions','1')==='1';this.captions.enabled=cc.checked;cc.addEventListener('change',()=>{this.captions.enabled=cc.checked;savePref('captions',cc.checked?'1':'0');});
  for(const type of ['pointerdown','keydown'])$('choice-sheet').addEventListener(type,e=>{if(e.isTrusted)this.picture.inputPriority.gesture(performance.now());},{passive:true,capture:true});
  $('confirm').addEventListener('click',()=>this.choose());$('hold-button').addEventListener('click',()=>this.onOverlay()?.catch?.(e=>this.notice(e.message)));
  $('frame').addEventListener('pointermove',()=>{this.touched=performance.now();});$('frame').addEventListener('pointerup',()=>{this.touched=performance.now();});
  document.addEventListener('visibilitychange',()=>{if(this.s?.scene&&this.showing){if(document.hidden){this.picture?.stopPeerAmbient?.();this.heldZero=null;this.pendingPresent=null;this.preflight=null;this.saveCursor();this.catchUp.play(false,performance.now());this.mixer.stop();this.relay.hold();this.clock.holdAt(this.renderAck?.ms??this.clock.position());}this.autoHold('background',document.hidden);}});
  window.addEventListener('keydown',e=>{if(!this.showing||e.repeat||e.ctrlKey||e.altKey||e.metaKey||$('prefs').open||/^(INPUT|SELECT|BUTTON|TEXTAREA)$/.test(e.target.tagName))return;
   if(e.code==='KeyF'){e.preventDefault();this.fullscreen();}else if(e.code==='KeyP'||e.code==='Space'){e.preventDefault();this.manual();}else if(e.code==='KeyC'){e.preventDefault();this.switchCamera();}});
 }
 saveCursor(){const a=this.renderAck;if(!a||!this.s)return;try{sessionStorage.setItem('p52.display.offset',JSON.stringify({rev:a.rev,role:this.s.self.role,scope:a.scope||null,ms:a.ms}));}catch{}}
 markedCursor(){try{const a=JSON.parse(sessionStorage.getItem('p52.display.offset')||'null');return a&&a.rev===this.s?.sceneRev&&a.role===this.s?.self.role&&a.scope===(this.s?.sceneTag||null)&&Number.isFinite(a.ms)?a:null;}catch{return null;}}
 notice(text){$('screen-status').textContent=String(text);$('screen-status').hidden=false;this.noticeUntil=performance.now()+4800;}
 fullscreen(){const p=document.fullscreenElement?document.exitFullscreen?.():$('screen').requestFullscreen?.();p?.catch(()=>this.notice('Включите полноэкранный режим клавишей F11.'));}
 manual(){if(!this.s?.scene||this.offline||this.busy)return;this.action({type:'pause',value:!this.s.self.manualPause}).catch(e=>this.notice(e.message));}
 switchCamera(){if(!this.s?.scene||!this.prepared||this.s.paused)return;this.picture.nextCamera(this.clock.position());this.touched=performance.now();}
 autoHold(reason,value,extra={}){const s=this.s;if(!s?.scene||this.offline)return;const present=any(s.self.holds,reason),key=`${s.sceneRev}:${reason}`;
  if(present===value||this.holdsInFlight.has(key))return;this.holdsInFlight.add(key);this.action({type:'hold',reason,value,rev:s.sceneRev,...extra}).catch(e=>{if(!['stale_scene','stale_start'].includes(e.code))this.notice(e.message);}).finally(()=>this.holdsInFlight.delete(key));}
 interruptStage(error){
  if(this.stageInterrupted||!this.showing||!this.s?.scene||this.s.phase==='finished')return;
  this.stageInterrupted=true;this.localError=error.message;this.cancel?.abort();this.loading=false;this.prepared=false;this.acked=false;
  this.pendingPresent=null;this.heldZero=null;this.preflight=null;this.firstPresented=null;this.hasPicture=false;
  // Keep the *already witnessed* cursor only. A browser restoration cannot
  // release this hold; a deliberate fresh document uses the normal seat recovery.
  this.saveCursor();this.catchUp.play(false,performance.now());this.mixer.stop();this.relay.hold();this.autoHold('media',true);this.updateUI();
 }
 lost(){if(!this.showing||this.offline)return;this.picture?.stopPeerAmbient?.();this.preflightMetrics.reset('lost',this.firstPresented?.ms===0);this.offline=true;this.pendingPresent=null;this.gate.clear();this.preflight=null;this.firstPresented=null;this.saveCursor();this.catchUp.play(false,performance.now());this.clock.holdAt(this.renderAck?.ms??this.clock.position());this.mixer.stop();this.relay.hold();this.acked=false;this.updateUI();}
 close(){this.stageInterrupted=false;this.heldZero=null;if(!this.showing)return;this.showing=false;this.hasPicture=false;this.gate.clear();this.preflight=null;this.firstPresented=null;$('sync-pill').hidden=true;this.catchUp.clear();this.meter.close();try{sessionStorage.removeItem('p52.display.offset');}catch{}this.s=null;this.cancel?.abort();this.mixer.stop();this.mixer.disposeTake();this.relay.reset(true);this.inserts.clear();this.captions.clear();this.picture.reset();this.clock=new SceneClock();cancelAnimationFrame(this.raf);this.raf=0;this.rev=null;this.prepared=false;this.loading=false;this.holdsInFlight.clear();this.key='';this.tag='';this.lastFrame=0;this.answersClear();if($('prefs').open)$('prefs').close();}
 accept(s,sent){
  if(s.phase==='lobby'){this.close();this.clock.age.estimate(s.serverTimeMs,sent,performance.now(),s.sampleLagMs);return;}
  const old=this.s,wasOffline=this.offline,now=performance.now();this.s=s;this.offline=false;this.showing=true;
  if(this.firstPresented||this.pendingPresent||this.preflight)this.picture?.checkStage?.();
  if(this.stageInterrupted){if(s.phase!=='finished')this.autoHold('media',true);this.updateUI();return;}
  const reissued=!!replacedGrant(old,s),changed=s.sceneRev!==this.rev||reissued;if(reissued){this.clock=new SceneClock();this.hasPicture=false;this.picture.reset();this.mixer.stop();this.mixer.disposeTake();this.relay.reset(true);this.captions.clear();this.clock.revision=null;} const cmd=this.clock.sample(s,sent,now);
  if(cmd==='resume'&&!changed&&!wasOffline&&this.prepared&&!this.localError&&!document.hidden&&!this.gate.id){
   const keep=spokenResume(old,s,this.renderAck,this.mixer,this.clock.position(now));if(keep!==null)this.clock.retainSpokenStart(keep,now);
  }
  if(changed){this.catchUp.clear();this.heldZero=null;this.preflightMetrics=new PreflightTelemetry();this.voteMetrics=new ChoiceDelivery();this.gate.clear();this.firstPresented=null;this.preflight=null;this.meter.close();const lastTake=old?.scene?.take||null,newTake=s.scene?.take||null;
   this.continuous=!!(lastTake?.id&&lastTake.id===newTake?.id&&newTake.offsetMs===lastTake.offsetMs+old.scene.durationMs);
   this.renderAck=null;this.pendingPresent=null;this.relay.reset(false);this.inserts.clear();this.cancel?.abort();this.cancel=new AbortController();this.rev=s.sceneRev;this.prepared=false;this.loading=false;this.acked=false;this.localError='';this.holdsInFlight.clear();this.mixer.transition(s.scene,s.self.role);const prior=old?.self?.character===s.self.character?this.captions.last:null;this.captions.clear();this.captions.last=prior;this.answersClear();this.tag='';this.lastFrame=0;this.viewShot=null;this.preparingAt=now;}
  this.catchUp.sync(s.self?.recovery,s.sceneRev,this.renderAck||this.markedCursor(),now,s.sceneTag);
  if(cmd!=='invalid'&&cmd!=='stale'){
   const live=s.phase==='playing'&&!s.paused&&!s.self.needsLoad&&!this.catchUp.active&&!this.clock.stalled;
   const missed=this.mixer.syncSpeechClock?.(live,s.elapsedMs);
   // A poll may be the first callback after an expensive frame. Do not lose
   // the unheard suffix by letting the new clock erase that stale interval.
   if(missed&&!changed&&!this.gate.id&&this.renderAck?.rev===s.sceneRev){this.clock.holdAt(this.renderAck.ms,now);this.mixer.stop();}
  }
  // The host can replace or revoke this seat's playback grant between two very
  // expensive picture frames. Stop the old audio at this received update, not
  // at the next rAF; continuing the unchanged, already-playing bounded grant
  // is deliberately left alone (otherwise every poll splits the same word).
  if(this.catchUp.active&&(!this.catchUp.moving||!s.self?.recovery?.ready||s.self.needsLoad||document.hidden||!this.prepared||this.localError)){
   this.mixer.stop();
  }
  if(s.takeBed){const rc=s.self?.recovery;const missing=rc?Math.max(0,rc.toMs-(this.catchUp.active?this.catchUp.position(now):rc.fromMs)):0;
   this.mixer.alignTake({id:s.takeBed.id,activeMs:Math.max(0,s.takeBed.activeMs-missing)});}
  if(s.scene?.take&&s.paused&&(s.pauseReasons||[]).some(x=>['manual','background','connection','drift','media'].includes(x)))this.mixer.longBed.stop();
  if(old&&!old.self?.needsLoad&&s.self?.needsLoad){if(!changed)this.preflightMetrics.reset('load',this.firstPresented?.ms===0);this.acked=false;this.firstPresented=null;this.preflight=null;}
  const priorStart=this.gate.id,gateState=this.gate.inspect(s,now,this.clock.sampleAgeMs||0);if(gateState==='cancel'||gateState==='offer-new'||(gateState==='go'&&priorStart&&priorStart!==this.gate.id))this.mixer.stop();
  const roleRelay=authorizedRelay(s);
  // A private radio node has its own Web Audio clock. Stop at the incoming
  // pause/load decision; waiting for a slow compositor can consume the line.
  if(this.relay.source&&!this.canPlayRelay(s,roleRelay))this.relay.hold();
  if(roleRelay&&this.mixer.ready){this.relay.prepare(s.sceneRev,s.self.role,roleRelay).catch(()=>{this.localError='Не удалось подготовить звук входящей реплики.';this.autoHold('media',true);this.updateUI();});}
  else if(this.relay.cue)this.relay.reset(true);
  if(old?.phase!=='choice'&&s.phase==='choice')this.choiceAt=now;
  if(!this.raf){this.raf=requestAnimationFrame(t=>this.frame(t));}
  if(s.phase==='finished'){this.mixer.stop();this.relay.hold();this.updateUI();return;}
  if(!this.mixer.ready||this.mixer.context?.state!=='running'){
   if(s.phase!=='loading'&&s.phase!=='lobby')this.autoHold('media',true);this.updateUI();return;
  }
  if(this.gate.stage==='offer'&&this.firstPresented?.rev===this.rev&&!document.hidden&&!this.gate.armed){const id=this.gate.id;this.gate.armed=true;this.action({type:'arm',id,rev:this.rev}).catch(e=>{if(this.gate.id===id)this.gate.armed=false;if(!['stale_start','not_armed','connection'].includes(e.code))this.notice(e.message);});}
  if(gateState==='go'&&this.prepared&&this.firstPresented?.rev===this.rev&&!document.hidden&&!this.localError&&this.gate.release(s,this.clock.sampleAgeMs||0)){
   this.clock.startFromZero(now);this.mixer.update(0,true,1);
  }
  if(this.gate.late&&s.phase==='playing'&&!s.paused&&!s.self.needsLoad){this.clock.holdAt(0,now);this.mixer.stop();this.autoHold('drift',true,{startId:this.gate.id});}
  if(cmd==='resync'&&!this.gate.id){if(this.renderAck?.rev===s.sceneRev)this.clock.holdAt(this.renderAck.ms,now);this.mixer.stop();}
  if(!this.gate.id&&demandDrift(this.clock,s))this.autoHold('drift',true);
  // Network transitions can arrive between costly software frames. Schedule
  // the upcoming sound immediately and stop it as soon as the host holds.
  if(this.prepared&&!document.hidden&&!this.catchUp.active&&!this.gate.id){if(s.phase==='playing'&&!s.paused&&!s.self.needsLoad&&!this.clock.stalled&&!this.localError)this.mixer.update(this.clock.position(now),true,this.clock.rate||1);else if(s.phase!=='choice'||s.paused)this.mixer.stop({keepLong:!!s.scene?.take&&s.phase==='loading'&&!(s.pauseReasons||[]).some(x=>['manual','background','connection','drift','media'].includes(x))});}
  if(!this.prepared&&!this.loading&&!this.localError&&s.scene)this.prepare();
  if(this.prepared){if(s.self.needsLoad&&!this.acked)this.signalLoaded();if(document.hidden)this.autoHold('background',true);else if(any(s.self.holds,'background'))this.autoHold('background',false);
   if(!this.localError&&any(s.self.holds,'media'))this.autoHold('media',false);if(!s.self.recovery&&s.paused&&any(s.self.holds,'drift'))this.autoHold('drift',false);}
  this.updateUI();
 }
 async prepare(){this.heldZero=null;const s=this.s,signal=this.cancel.signal,id=s.sceneRev;this.loading=true;this.acked=false;this.updateUI();
  try{const cues=s.scene?.cues||[];if(cues.some(c=>c.missingAudio||((c.lineId||c.fxId||c.text)&&(!c.url||!(c.durationMs>0)))))throw Error('Для этой сцены не готова звуковая дорожка.');
   await Promise.all([this.picture.prepare(s.scene,s.self,signal),this.mixer.prepare(`${id}:${s.sceneTag||s.self.role}`,cues,signal,{take:s.scene.take,owner:s.self.role})]);
   if(signal.aborted||id!==this.rev)return;this.prepared=true;this.loading=false;this.localError='';
   this.drawPreflight();if(this.picture.problem)throw this.picture.problem;this.updateUI();
  }catch(e){if(signal.aborted||id!==this.rev||e.name==='AbortError')return;this.loading=false;this.prepared=false;this.localError=highQualityError(e)||'Не удалось подготовить кино. '+(String(e.message).startsWith('Для этой сцены')?e.message:'Проверьте доступность локальных материалов.');this.autoHold('media',true);}
  this.updateUI();
 }
 zeroVisible(){return !document.hidden&&!this.offline&&$('hold').hidden&&!$('prefs').open&&this.mixer.context?.state==='running';}
 eligibleZero(proof){const s=this.s;return !!(proof&&coldEntry(s)&&!this.catchUp.active&&!this.localError&&this.prepared&&coldScope(s)===proof.scope&&this.picture.zeroSurface()===proof.surface);}
 queuePreflight(ticket){this.preflight=ticket;requestAnimationFrame(()=>{if(this.preflight!==ticket)return;
  // After an interruption re-witness the retained surface on a new *visible*
  // compositor opportunity. Never copy or reissue the poll/display cursor.
  if(ticket.held&&(!this.zeroVisible()||!this.eligibleZero(ticket.held))){this.preflight=null;return;}
  ticket.afterBeat=true;
 });}
 drawPreflight(){const s=this.s;if(!s?.scene||!this.prepared||document.hidden||this.offline||this.preflight)return;
  if(this.eligibleZero(this.heldZero)){
   if(this.zeroVisible()){this.preflightMetrics.retained(false);this.queuePreflight({rev:s.sceneRev,scope:s.sceneTag,ms:0,afterBeat:false,seq:this.heldZero.surface.seq,held:this.heldZero});}
   return; // the physical image already exists; redrawing below an overlay proves nothing
  }
  this.heldZero=null;
  const pos=this.catchUp.active?this.catchUp.position(performance.now()):(s.phase==='loading'&&s.elapsedMs===0?0:this.clock.position());
  if(this.picture.canvas?.dataset?.stageProfile==='1'){(this.preflightComparison??=new PreflightComparison()).check(this.picture,pos,s,this.renderAck,this.zeroVisible());}
  const prior=this.picture.presentation?.seq,started=performance.now();this.picture.draw(pos,{playing:false,forceFinalFrame:true});const a=this.picture.presentation;this.preflightMetrics.draw(!!a&&a.seq!==prior,performance.now()-started);if(a&&a.seq!==prior&&!this.picture.problem&&!this.picture.pendingKey)this.inserts?.onPaintedPreflight?.(a,this.picture.lastSubmitted);if(!this.picture.problem&&a&&a.width>0&&a.height>0&&!this.picture.pendingKey){this.hasPicture=true;this.queuePreflight({rev:s.sceneRev,scope:s.sceneTag||null,ms:a.ms,afterBeat:false,seq:a.seq});}
 }
 async signalLoaded(){if(this.acked||!this.prepared||this.firstPresented?.rev!==this.rev||this.firstPresented.held&&(!this.zeroVisible()||!this.eligibleZero(this.firstPresented.held))||this.mixer.context?.state!=='running'||document.hidden||this.offline)return;this.acked=true;try{await this.action({type:'loaded',rev:this.rev,...(this.firstPresented.ms===0?{startReady:true}:{})});}
 catch(e){this.acked=false;if(e.code!=='stale_scene')this.notice(e.message);}}
 answersClear(){this.key='';this.selected=null;this.busy=false;$('answers').replaceChildren();$('choice-sheet').hidden=true;$('choice-wait').hidden=true;$('confirm').disabled=true;}
 canPlayRelay(s,grant){return !!grant&&s.phase==='choice'&&!s.paused&&!s.self.needsLoad&&this.prepared&&!this.offline&&!this.catchUp.active&&!this.localError&&!document.hidden;}
 ballot(){return ballotDisplay(this.s,{prepared:this.prepared,offline:this.offline,problem:this.localError,relaying:!!authorizedRelay(this.s)&&!this.relay.done,shownKey:this.key});}
 renderChoices(){const s=this.s,d=s.decision;const open=s.phase==='choice'&&!s.paused&&this.prepared&&!this.offline&&!this.localError;
  const relaying=!!authorizedRelay(s)&&!this.relay.done;const waiting=open&&!relaying&&(s.self.submitted||!d||d.waitPeerAudio);const note=$('choice-wait');
  if(waiting)setText(note.lastElementChild,d?.waitPeerAudio?'Напарник дослушивает передачу.':s.self.submitted?'Ваш ответ принят. Ждём решения напарника.':'Сейчас отвечает напарник.');
  setHidden(note,!waiting);
  const view=this.ballot(),sheet=$('choice-sheet'),confirm=$('confirm');if(!view){setHidden(sheet,true);if(!confirm.disabled)confirm.disabled=true;return;}
  const {sig,locked}=view;if(sig!==this.key){this.key=sig;this.selected=null;$('choice-prompt').textContent=d.prompt||'Ваше решение';$('answers').replaceChildren();
   for(const option of d.options){const b=document.createElement('button');b.type='button';b.textContent=option.label;b.setAttribute('aria-pressed','false');
    b.addEventListener('click',()=>{const current=this.ballot();if(this.busy||!current||current.sig!==sig)return;this.selected=option.id;this.renderChoices();});$('answers').append(b);} }
  // Selection is local. Never auto-send it when the remote seat returns.
  const bs=$('answers').children;for(let i=0;i<bs.length;i++){bs[i].disabled=this.busy;bs[i].setAttribute('aria-pressed',String(d.options[i]?.id===this.selected));}
  confirm.disabled=locked||!this.selected||this.busy;const label=locked?'Ждём соединения':'Подтвердить';if(confirm.firstElementChild.textContent!==label)confirm.firstElementChild.textContent=label;
  sheet.toggleAttribute('data-transport-hold',locked);sheet.hidden=false;
 }
 async choose(){const s=this.s,d=s?.decision,v=this.ballot(),m=this.voteMetrics;m.mark('voteHandlers');
  if(this.busy||!v||v.locked||v.sig!==this.key||!d.options.some(o=>o.id===this.selected)){m.mark('voteGuarded');return;}
  this.busy=true;this.renderChoices();m.mark('voteStarted');
  const key=d.key;try{await this.action({type:'choice',key,option:this.selected,rev:s.sceneRev});m.mark('voteAcked');}
  catch(e){m.mark(e.code==='paused'?'votePaused':e.code==='connection'?'voteTransport':'voteRejected');this.notice(e.message);}finally{this.busy=false;if(this.s)this.renderChoices();}}
 overlay(mode,title='',info='',button=''){
  setHidden($('sync-pill'),true);this.overlayMode=mode;if(mode)this.pendingPresent=null;setHidden($('hold'),!mode);if(!mode)return;
  setText($('hold-title'),title);setText($('hold-info'),info);setHidden($('hold-button'),!button);setText($('hold-button'),button);
  // A cold or failed first frame covers the ordinary toolbar. The viewer can
  // still choose the lighter local mode without surrendering the seat.
  setHidden($('hold-prefs'),!['loading','missing','stage-interrupted'].includes(mode));
  const last=mode==='manual'&&this.captions.last;const ln=$('last-line');setHidden(ln,!last);const label=last?captionSpeaker(last,''):'';setText(ln,last?(label?label+': ':'')+last.text:'');
 }
 badge(kind,text){
  // A persistent status must stay mounted and visible across equal polls:
  // hiding and showing it each time cuts off screen-reader announcements.
  this.overlayMode=null;setHidden($('hold'),true);const n=$('sync-pill');
  if(n.dataset.reason!==kind)n.dataset.reason=kind;setText(n,text);setHidden(n,false);
 }
 async onOverlay(){switch(this.overlayMode){case 'stage-interrupted':if(this.stageInterrupted)location.reload();break;case 'unlock':await this.mixer.unlock();this.prepared=false;this.localError='';this.accept(this.s,performance.now());break;
 case 'manual':this.manual();break;case 'missing':this.localError='';this.loading=false;this.prepared=false;this.picture.problem=null;this.relay.reset(false);this.prepare();break;
 case 'finished':await this.action({type:'new_campaign'});break;}}
 updateUI(){const s=this.s;if(!s||!this.showing)return;this.renderChoices();$('pause').textContent=s.self.manualPause?'Продолжить':'Пауза';$('pause').disabled=!s.scene||s.phase==='finished'||this.offline;
  // During a transport wait the last authorized picture and any already
  // exposed ballot remain available. No time-based full-screen takeover.
  if(this.offline&&this.hasPicture&&!this.localError&&!this.stageInterrupted){this.badge('offline','Нет связи с хостом · переподключаемся');}
  else if(this.offline){this.overlay('offline','Связь прервана','Кино поставлено на паузу. Оставьте страницу открытой: вернёмся на это место после подключения.');}
  else if(s.phase==='finished'){this.overlay('finished','Конец сеанса',s.self.newConfirmed?'Ждём согласия напарника на новую кампанию.':'Прохождение сохранено. Начать новую историю можно только вдвоём.',s.self.newConfirmed?'':'Начать новую кампанию');}
  else if(this.stageInterrupted){this.overlay('stage-interrupted','Графический контекст потерян','Переоткройте этот экран, чтобы заново загрузить высокую графику и вернуться на своё место.','Переоткрыть экран');}
  else if(!this.mixer.ready||this.mixer.context?.state!=='running'){this.overlay('unlock','Вернуться к просмотру','Нажмите кнопку, чтобы разрешить звук в этом браузере и вернуться на своё место.','Продолжить со звуком');}
  else if(this.localError){this.overlay('missing','Материалы не готовы',this.localError,'Повторить загрузку');}
  else if(s.self.manualPause||any(s.pauseReasons,'manual')){this.overlay('manual','Общая пауза',s.self.manualPause?'Оба клиента стоят на одном моменте.':'Напарник поставил кино на паузу.',s.self.manualPause?'Снять свою паузу':'');}
  else if(any(s.pauseReasons,'connection')&&this.hasPicture){this.badge('link','Ждём связи с напарником');}
  else if(any(s.pauseReasons,'connection')){this.overlay('link','Ждём соединения','Когда оба места восстановят связь, кино продолжится с сохранённой позиции.');}
  else if(any(s.pauseReasons,'background')){if(this.hasPicture)this.badge('background',any(s.self.holds,'background')?'Возвращаем это окно к просмотру':'Окно напарника неактивно');else this.overlay('background','Окно просмотра неактивно','Верните оба окна на экран, чтобы продолжить синхронно.');}
  else if(s.self.recovery?.ready&&this.prepared&&!s.self.needsLoad){this.overlay(null);}
  else if(any(s.pauseReasons,'recovery')&&!s.self.recovery){if(this.hasPicture)this.badge('recovery','Напарник досматривает кадр');else this.overlay('recovery','Восстанавливаем общий кадр','Напарник досматривает пропущенный отрезок. Ваша дорожка не повторится.');}
  else if(this.hasPicture&&any(s.pauseReasons,'media')){this.badge('media',any(s.self.holds,'media')?'Восстанавливаем изображение и звук':'Напарник восстанавливает изображение и звук');}
  else if(!this.prepared||s.phase==='loading'||s.self.needsLoad||s.paused||this.clock.stalled){
   if(!this.hasPicture)this.overlay('loading','Синхронизация','Подготавливаем изображение и звук на обоих устройствах.');
   else if(this.prepared&&!s.self.needsLoad&&any(s.pauseReasons,'loading'))this.badge('sync','Ваш кадр готов · ждём второй экран');
   else if(!this.continuous||s.paused||this.clock.stalled)this.badge('sync',s.paused||this.clock.stalled?'Выравниваем кадр':'Готовим следующий план');else this.overlay(null);}
  else this.overlay(null);
 }
 frame(t){this.lastBeatAt=performance.now();this.raf=0;const s=this.s;if(!this.showing||!s)return;this.raf=requestAnimationFrame(x=>this.frame(x));
  if(this.noticeUntil&&t>this.noticeUntil){this.noticeUntil=0;$('screen-status').hidden=true;}
  const showTools=String(t-this.touched<2400||s.phase==='choice'||s.phase==='finished');if($('frame').dataset.tools!==showTools)$('frame').dataset.tools=showTools;
  if(this.pendingPresent||this.preflight)this.picture?.checkStage?.();
  if(!this.prepared||!s.scene||this.localError||s.phase==='finished'||document.hidden){this.picture?.stopPeerAmbient?.();this.lastFrame=0;this.meter.close();return;}
  // A submitted frame first has to survive one compositor opportunity, outside
  // the loading overlay. Only then may a seat advertise startReady.
  if(!this.firstPresented&&(s.self.needsLoad||s.phase==='loading')){const a=this.preflight;this.preflightMetrics.considered(a,s.sceneRev,!this.offline,$('hold').hidden,this.mixer.context?.state==='running');if(a&&!a.afterBeat)return;this.preflight=null;
   if(a?.rev===s.sceneRev&&this.zeroVisible()&&(!a.held||this.eligibleZero(a.held))){this.firstPresented=a;
    if(a.held)this.preflightMetrics.retained(true);
    else if(coldEntry(s)&&a.ms===0){const surface=this.picture.zeroSurface(),scope=coldScope(s);if(surface&&scope&&a.seq===surface.seq)this.heldZero={surface,scope};}
    if(s.self.needsLoad&&!this.acked)this.signalLoaded();}
   else{this.drawPreflight();this.updateUI();}return;
  }
  const resuming=this.catchUp.active&&s.self.recovery?.ready&&this.prepared&&!this.offline&&!s.self.needsLoad;
  const released=this.gate.stage==='go'&&!this.gate.late&&this.gate.queued;
  const ordinary=!this.offline&&!this.catchUp.active&&!s.self.needsLoad&&s.phase==='playing'&&!s.paused&&(!this.gate.id||released);
  // ACK the previous completed render on the next compositor beat, never the
  // server's speculative elapsed value or an unprepared camera transition.
  const confirmed=promotePresentation(this.pendingPresent,s.sceneRev,{hidden:document.hidden,covered:!$('hold').hidden,needsLoad:s.self.needsLoad,offline:this.offline});
  if(confirmed){this.renderAck=confirmed;this.picture.noteWitness?.(confirmed);this.catchUp.witnessed(confirmed,s.sceneTag,t);if(t-this.lastMarkAt>300){this.saveCursor();this.lastMarkAt=t;}}
  this.pendingPresent=null;
  // An unresponsive poll must not allow the camera to drift several unseen
  // seconds into danger. Freeze near the last presented frame, not at wall time.
  if(ordinary&&!this.clock.stalled&&t-this.clock.lastSample>SPEECH_FRESH_MS&&this.renderAck?.rev===s.sceneRev){this.clock.holdAt(this.renderAck.ms,t);this.mixer.stop();this.autoHold('drift',true);}
  const tscene=this.catchUp.active?this.catchUp.play(!!resuming,t):this.gate.id&&!released?0:this.clock.position(t);
  const playing=ordinary&&!this.clock.stalled||!!resuming&&tscene<this.catchUp.hi, visiblePlayback=ordinary&&!this.clock.stalled||!!resuming;
  const waiting=s.phase==='choice'&&!s.paused&&!this.offline&&!this.catchUp.active;
  if(!playing)this.meter.close();
  if(playing&&this.lastFrame>0&&t-this.lastFrame>=100){if(performance.getEntriesByName('p52:late-frame').length>=160)performance.clearMarks('p52:late-frame');performance.mark('p52:late-frame',{detail:{delayMs:Math.round(t-this.lastFrame),sceneRev:s.sceneRev}});}
  this.lastFrame=playing?t:0;if(playing)this.frames++;
  const idle=waiting?Math.max(0,t-this.choiceAt):0;
  this.mixer.update(tscene,playing,resuming?1:this.clock.rate||1,{waiting,idleMs:idle,untilMs:resuming?this.catchUp.hi:undefined});
  const activeRoleRelay=authorizedRelay(s),canRelay=this.canPlayRelay(s,activeRoleRelay);
  const oldDone=this.relay.done;this.relay.update(canRelay);
  if(activeRoleRelay?.own&&this.relay.done&&s.self.relayNeedsAck&&this.relayAck!==this.relay.key&&t>=(this.relayRetryAt||0)){
   const ackKey=this.relay.key;this.relayAck=ackKey;this.action({type:'relay_done',rev:s.sceneRev,key:activeRoleRelay.key}).catch(e=>{if(this.relayAck===ackKey){this.relayAck=null;this.relayRetryAt=performance.now()+800;}if(e.code!=='connection'&&e.code!=='stale_scene')this.notice(e.message);});}

  if(this.relay.cue&&(oldDone!==this.relay.done||this.relay.done&&$('choice-sheet').hidden&&waiting))this.renderChoices();
  const interactiveChoice=waiting&&!s.self.needsLoad&&$('hold').hidden&&!(activeRoleRelay&&!this.relay.done)&&(!$('choice-sheet').hidden||!$('choice-wait').hidden)&&tscene===s.scene.durationMs&&witnessedDecisionTail(this.renderAck,s.sceneRev,s.sceneTag,s.scene.durationMs);
  const ambient=(s.paused||s.endBarrier)&&!this.offline&&!this.catchUp.active&&!this.gate.id&&this.hasPicture&&$('hold').hidden&&!$('prefs').open&&this.picture.drawPeerAmbient?.(s,this.renderAck,t);
  const shot=ambient||this.picture.draw(tscene,{playing,waiting,idleMs:idle,interactiveChoice,inactiveFreeze:!visiblePlayback&&!waiting&&!this.gate.id&&!this.catchUp.moving,retainShown:mayRetainPose(this.renderAck,this.firstPresented,s.sceneRev,s.sceneTag,tscene,!!resuming),...(playing?this.mixer.expression(tscene):canRelay?this.relay.expression():{speaker:null,mouth:0}),rate:resuming?1:this.clock.rate||1,forceFinalFrame:!!resuming&&tscene>=this.catchUp.hi-1,now:t});
  if(this.picture.problem){this.localError=highQualityError(this.picture.problem)||'Не удалось воспроизвести план без потери синхронизации.';this.mixer.stop();this.autoHold('media',true);this.updateUI();return;}
  const shown=this.picture.presentation;if(shown){this.hasPicture=true;this.lastShownAt=performance.now();}
  if(visiblePlayback&&shown&&!this.picture.pendingKey&&!this.picture.problem&&$('hold').hidden){this.pendingPresent={rev:s.sceneRev,scope:s.sceneTag||null,ms:Math.min(s.scene.durationMs,Math.round(shown.ms))};
   if(this.picture.canvas?.dataset?.stageProfile==='1')(this.preflightComparison??=new PreflightComparison()).queued(this.pendingPresent,shown,this.picture.lastSubmitted);
   if(playing&&shown.kind!=='still')this.meter.frame(t,{rev:s.sceneRev,kind:shown.kind,width:shown.width,height:shown.height,backend:shown.backend,viewportWidth:innerWidth,viewportHeight:innerHeight,dropped:shown.dropped});}
  const note=$('cut-note');if(resuming){if(note.hidden){note.textContent='ВОССТАНОВЛЕНИЕ СВЯЗИ';note.hidden=false;}}else if(!note.hidden)note.hidden=true;
  const activeRelay=this.relay.cue&&!this.relay.done&&canRelay;
  if(activeRelay){this.captions.show([{...this.relay.cue,atMs:0}],this.relay.position(),{suppress:this.relay.loading});}
  else this.captions.show(s.scene.cues||[],tscene,{suppress:!playing});
  // A network/load hold may keep the last physically witnessed private credits
  // card on its own still-visible picture. Never draw the next page early.
  const suppressInsert=!playing&&!waiting&&(!this.hasPicture||this.offline||s.self.needsLoad||!!this.localError);
  const heldInsert=suppressInsert&&this.hasPicture&&!this.localError?{cursor:this.renderAck,rev:s.sceneRev,scope:s.sceneTag}:null;
  // Describe the physical held lens, not the host's possibly later clock.
  const pictureTime=ambient?(this.picture.peerAmbient?.anchor?.time??this.renderAck.ms):tscene;
  this.inserts.draw(shot,suppressInsert,heldInsert);const cams=this.picture.cameras(pictureTime);setHidden($('camera'),!cams.length);
  if(cams.length)setText($('camera'),(cams.find(c=>c.id===shot?.cameraId)?.label||'Камера')+' ›');
  const body=(shot?.frame==='bodycam'||s.scene.take||s.scene.takeId);setHidden($('view-stamp'),!body);if(body){setText($('call-sign'),shot?.callSign||'НАГРУДНАЯ КАМЕРА');setText($('timecode'),fmt((s.scene.take?.offsetMs??s.scene.takeOffsetMs??0)+pictureTime));}
 }
}
