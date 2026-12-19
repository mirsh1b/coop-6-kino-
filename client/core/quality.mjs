// A local display preference, not part of the shared world or either choice.
// Auto selects the studio High pipeline on real GPUs; the renderer reports its
// actual backend independently, even when High is forced on a software adapter.
const names=new Set(['auto','high','compat']);export const validQuality=x=>names.has(x)?x:'auto';
const key='p52.pref.graphics';
export function readQuality(){try{return validQuality(localStorage.getItem(key));}catch{return 'auto';}}
export function deferProfileChange(current,requested,previous,next){
 if(!current||current===requested)return false;
 const before=previous?.take?.id||previous?.takeId,after=next?.take?.id||next?.takeId;
 return !!before&&before===after;
}
export function bindQuality({lobby,cinema,hint,field,store=globalThis.localStorage,onChange=()=>{}}){
 let value;try{value=validQuality(store?.getItem(key));}catch{value='auto';}
 const update=()=>{for(const n of [lobby,cinema])if(n&&n.value!==value)n.value=value;};update();
 const choose=e=>{value=validQuality(e.currentTarget.value);try{store?.setItem(key,value);}catch{}update();onChange(value);
  if(hint)hint.textContent=field?.dataset.stageBackend?'Профиль сохранён. Применится перед следующей сценой; непрерывный дубль не прервётся.':'Профиль сохранён на этом устройстве.';};
 for(const n of [lobby,cinema])n?.addEventListener('change',choose);return ()=>value;
}
