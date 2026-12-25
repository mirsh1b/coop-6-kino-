// The authored High models, lights, camera and materials never depend on an
// adapter or URL. Raster size is a separate, explicit local preference for
// slow GPUs; missing/legacy settings always keep the original native output.
export const GRAPHICS_PROFILE='high';
export function bindRasterMode(picture,controls){
 const key='p52.render.raster.v1',ui=controls.filter(Boolean);let saved;
 try{saved=globalThis.localStorage?.getItem(key);}catch{}
 const apply=value=>{
  const mode=value==='smooth'?'smooth':'native';
  picture.setRasterMode(mode);for(const el of ui)el.value=mode;
  return mode;
 };
 apply(saved);for(const el of ui)el.addEventListener('change',()=>{
  const mode=apply(el.value);try{globalThis.localStorage?.setItem(key,mode);}catch{}
 });
}
export function highQualityError(e){
 return e?.code==='high-context'?'Высокая графика недоступна. Включите аппаратное ускорение в браузере или откройте ссылку в браузере с WebGL 2.':null;
}
