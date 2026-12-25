import {releaseStationCopyAnnex} from './station_copy_annex.mjs';

// Only fulfilled GL resources may delay the renderer's disposal. Decoding can
// outlive its chapter (or never finish); a late result never touches renderer.
export function stageRetirement(renderer,shadowTex,environments){
 const worlds=new Set(),assets=new Set(),cards=new Set(),released=new WeakSet();let closed=false;
 const release=v=>{if(v?.dispose&&!released.has(v)){released.add(v);v.dispose();}};
 const releaseMesh=o=>{release(o.geometry);release(o.skeleton);release(o.shadow);
  for(const m of [].concat(o.material||[])){if(!m||released.has(m))continue;for(const v of Object.values(m))if(v?.isTexture)release(v);release(m);}};
 const releaseWorld=w=>{
  releaseStationCopyAnnex(w.scenery);w.trainingYokes?.dispose();release(w.scene.getObjectByName('office-window-transmission')?.map);
  for(const it of w.portraitSurfaces.values())release(it.frame);
  w.readingBox?.dispose();w.aFitting?.dispose();w.serviceB?.dispose();w.scene.traverse(releaseMesh);
 };
 const releaseAsset=o=>o.traverse(releaseMesh);
 return {world:w=>closed?releaseWorld(w):worlds.add(w),asset:o=>closed?releaseAsset(o):assets.add(o),discardAsset:releaseAsset,card:t=>closed?release(t):cards.add(t),
  close(){if(closed)return;closed=true;
   // Release all uploaded resources while the renderer's listeners still exist.
   for(const w of worlds)releaseWorld(w);for(const a of assets)releaseAsset(a);for(const t of cards)release(t);
   for(const env of environments.values())release(env);release(shadowTex);renderer.dispose();
   worlds.clear();assets.clear();cards.clear();environments.clear();
  }};
}

// An authorized large model can take minutes on a slow VPN. Bound inactivity,
// not total transfer time: receiving bytes renews only this request's timer.
// A native decoder has no cancellation API; reject the caller on timeout
// without letting its eventual result become the next projection's asset.
export function stageTransfers(timeoutMs=60000,retryMs=250){
 const pending=new Set();let closed=false,scope=new AbortController(),unlink=()=>{};
 function setScope(signal){
  unlink();scope.abort();const ticket=new AbortController();scope=ticket;
  const stop=()=>ticket.abort();if(signal?.aborted)stop();else signal?.addEventListener('abort',stop,{once:true});
  unlink=()=>signal?.removeEventListener('abort',stop);
 }
 function backoff(signal,ticket,error){
  return new Promise((ok,no)=>{
   if(signal.aborted||ticket.aborted){no(signal.reason||error);return;}
   const clear=()=>{clearTimeout(timer);signal.removeEventListener('abort',cancel);ticket.removeEventListener('abort',cancel);};
   const cancel=()=>{clear();no(signal.reason||error);},timer=setTimeout(()=>{clear();ok();},retryMs);
   signal.addEventListener('abort',cancel,{once:true});ticket.addEventListener('abort',cancel,{once:true});
  });
 }
 async function run(load){
  if(closed)throw Error('Постановка закрыта.');
  const ctl=new AbortController(),signal=ctl.signal;pending.add(ctl);
  let timer,rejectAbort;const interrupted=new Promise((_,no)=>{rejectAbort=no;});
  const stop=()=>rejectAbort(signal.reason),progress=()=>{
   if(signal.aborted)return;clearTimeout(timer);
   timer=setTimeout(()=>ctl.abort(Error('Истекло время ожидания материала.')),timeoutMs);
  };
  signal.addEventListener('abort',stop,{once:true});progress();
  try{return await Promise.race([load(signal,progress),interrupted]);}
  // A body reader can reject with generic AbortError; Screen reserves that
  // name for a deliberately revoked projection, not a retryable failure.
  catch(e){throw signal.aborted?signal.reason:e;}
  finally{clearTimeout(timer);signal.removeEventListener('abort',stop);pending.delete(ctl);}
 }
 const read=(url,method,label)=>{const ticket=scope.signal;return run(async(signal,progress)=>{
  for(let attempt=0;;attempt++)try{
   const response=await fetch(url,{credentials:'same-origin',cache:'default',signal});
   if(!response.ok){const error=Error('Не загружен материал ('+label+'): '+response.status);
    error.temporary=[408,500,502,503,504].includes(response.status)&&!response.headers?.get?.('retry-after');throw error;}
   progress();if(!response.body?.pipeThrough)return await response[method]();
   const body=response.body.pipeThrough(new TransformStream({transform(chunk,ctrl){
    if(chunk.byteLength)progress();ctrl.enqueue(chunk);
   }}));
   return await new Response(body,{headers:response.headers})[method]();
  }catch(e){
   // Retry one idempotent same-grant GET, never JSON/decode, auth, dead
   // scopes, stalled native work or explicit server backoff instructions.
   if(attempt||signal.aborted||ticket.aborted||!(e?.temporary||e instanceof TypeError||e?.name==='NetworkError'))throw e;
   await backoff(signal,ticket,e);if(signal.aborted||ticket.aborted)throw signal.reason||e;progress();
  }
 });};
 return {read,setScope,decode:run,
  image:async url=>{
   const blob=await read(url,'blob','изображение');
   return run(signal=>new Promise((resolve,reject)=>{
    const img=new Image(),src=URL.createObjectURL(blob);
    const clear=()=>{img.onload=null;img.onerror=null;signal.removeEventListener('abort',cancel);URL.revokeObjectURL(src);};
    const cancel=()=>{clear();img.removeAttribute('src');reject(signal.reason);};
    img.onload=()=>{clear();resolve(img);};img.onerror=()=>{clear();reject(Error('Не загружено изображение.'));};
    signal.addEventListener('abort',cancel,{once:true});img.src=src;
   }));
  },
  close(){closed=true;unlink();scope.abort();for(const ctl of pending)ctl.abort(Error('Постановка закрыта.'));pending.clear();}
 };
}
