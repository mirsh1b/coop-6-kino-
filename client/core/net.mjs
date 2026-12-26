// No room identifiers, choices or private lines in the URL or browser storage.
// A lost submission is not retried blindly: the next snapshot decides the UI.
export class ApiError extends Error {constructor(code,message,status=0){super(message);this.code=code;this.status=status;}}
// One poll at a time. Only burst while a receipt or a release is imminent.
export function pollDelay(s,offline=false){
 if(offline)return 180;
 if(!s||s.phase==='finished')return 530;
 if(s.phase==='lobby')return s.self.ready?100:530;
 if(s.pauseReasons?.some(x=>['manual','background','connection','media'].includes(x)))return 180;
 if(s.startPlan||s.endBarrier||s.self.recovery||s.pauseReasons?.includes('drift'))return 35;
 if(s.phase==='loading'||s.paused)return s.self.needsLoad?140:55;
 if(s.phase==='choice')return s.self.submitted?75:150;
 return s.scene?.durationMs-s.elapsedMs<=450?35:160;
}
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
