// No room identifiers, choices or private lines in the URL or browser storage.
// A lost submission is not retried blindly: the next snapshot decides the UI.
export class ApiError extends Error {constructor(code,message,status=0){super(message);this.code=code;this.status=status;}}
export async function request(path,payload,deadlineMs=4200){
 const controller=new AbortController();const timer=setTimeout(()=>controller.abort(),deadlineMs);
 try{
  const r=await fetch('/api/'+path,{method:payload===undefined?'GET':'POST',credentials:'same-origin',cache:'no-store',signal:controller.signal,headers:payload===undefined?{Accept:'application/json'}:{Accept:'application/json','Content-Type':'application/json'},body:payload===undefined?undefined:JSON.stringify(payload)});
  let data;try{data=await r.json();}catch(e){
   // Headers alone do not mean the body arrived. A timeout/lost stream must
   // use the ordinary reconnect path; never replay a possibly applied action.
   if(controller.signal.aborted||e?.name==='AbortError'||e instanceof TypeError)throw e;
   throw new ApiError('invalid','Хост вернул непонятный ответ.',r.status);
  }
  if(!r.ok||data?.error)throw new ApiError(data?.error||String(r.status),data?.message||'Хост отклонил запрос.',r.status);
  return data;
 }catch(e){if(e instanceof ApiError)throw e;const problem=new ApiError('connection','Связь с хостом прервана. Подключение будет восстановлено автоматически.');problem.transport=controller.signal.aborted?'timeout':'network';throw problem;}finally{clearTimeout(timer);}
}
export function isNewer(old,s,sent,lastSent){
 if(!s||s.protocol!==1||!s.self||!Number.isFinite(s.rev)||!Number.isFinite(s.sceneRev)||!Number.isFinite(s.serverTimeMs))return false;
 if(!old||s.rev>old.rev)return true;
 if(s.rev<old.rev)return false;
 return Number.isFinite(sent)&&Number.isFinite(lastSent)?sent>=lastSent:s.serverTimeMs>=old.serverTimeMs;
}

// A failed GET is not a new clock sample. One immediate state-only retry may
// use the *remaining* freshness budget of an already authorized playing cut.
// A real offline indication, a pause, a stale sample or an unprepared viewer
// instead takes the normal disconnected path immediately. Never retry a POST.
export function stateRetryBudget(s,view,{now,windowMs,visible,online}){
 if(!online||!visible||!view?.prepared||view.offline||view.localError||view.clock?.stalled||
    s?.phase!=='playing'||s.paused||s.startPlan||s.self?.needsLoad||s.self?.recovery)return 0;
 const left=Math.floor(windowMs-(now-view.clock?.lastSample));
 return Number.isFinite(left)&&left>=80&&left<=windowMs?left:0;
}

// A single stuck read must not consume the entire 4.2 s normal deadline on
// an otherwise fast LAN. No speculative parallel requests: abort the outlier
// first. Slow links, recent errors and small remaining grants opt out. The
// second read always uses the independently rechecked remaining budget above.
export function fastStateDeadline(budget,recent){
 if(!Number.isFinite(budget)||budget<450||!Array.isArray(recent)||recent.length<3)return undefined;
 const samples=recent.slice(-3);
 if(samples.some(p=>p.outcome!=='ok'||!Number.isFinite(p.ms)||p.ms<0||p.ms>120))return undefined;
 return Math.min(350,Math.max(240,Math.ceil(Math.max(...samples.map(p=>p.ms))*3+80)));
}

// A fresh authenticated full GET, issued *after* our last accepted response,
// can reveal a restarted host's older checkpoint before a single fetch fails.
// Scene tags are process/seat-local. Neither a delta nor an obsolete action
// may resurrect an earlier grant on the strength of a smaller revision alone.
export function restoredSeatView(old,s){
 if(!old||!s||old.self?.role!==s.self?.role||!s.self?.role||s.sceneUnchanged)return false;
 if(s.phase==='lobby'&&!s.scene)return s.rev<old.rev;
 return !!(old.scene&&s.scene&&old.sceneTag&&s.sceneTag&&s.sceneTag!==old.sceneTag&&s.sceneRev<=old.sceneRev);
}
