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
export function stageTransfers(timeoutMs=60000){
 const pending=new Set();let closed=false;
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
 const read=(url,method,label)=>run(async(signal,progress)=>{
  const response=await fetch(url,{credentials:'same-origin',cache:'default',signal});
  if(!response.ok)throw Error('Не загружен материал ('+label+'): '+response.status);
  progress();if(!response.body?.pipeThrough)return response[method]();
  const body=response.body.pipeThrough(new TransformStream({transform(chunk,ctrl){
   if(chunk.byteLength)progress();ctrl.enqueue(chunk);
  }}));
  return new Response(body,{headers:response.headers})[method]();
 });
 return {read,decode:run,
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
  close(){closed=true;for(const ctl of pending)ctl.abort(Error('Постановка закрыта.'));pending.clear();}
 };
}
