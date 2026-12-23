// Production shot dressing is explicit; a world is not reusable across different authorised dressing.
// Shared geometry caches still use the server's role-local stable keys.
const modelCacheKey=x=>x?.modelKey||x?.modelUrl;
// An authored object-only insert can have no on-screen performers. It must still
// have its own geometry and measured camera; a missing ticket is never a stage.
export function validateStageTicket(d){
 if(!d?.modelUrl||!Array.isArray(d.cast)||(!d.cast.length&&(d.setup!=='measured'||typeof d.clipUrl!=='string'||!d.clipUrl)))throw Error('Не опубликована геометрия для выбранного плана.');
}
export function worldKey(s){
 if(s.dressing!=null&&(!s.dressing||typeof s.dressing.modelUrl!=='string'||!s.dressing.modelUrl))throw Error('Для плана не опубликована дополнительная декорация.');
 if(s.surround!=null && (!s.dressing||!s.surround?.modelUrl))throw Error('Для улицы не опубликован дальний план.');
 return JSON.stringify([modelCacheKey(s),s.dressing?modelCacheKey(s.dressing):null,s.surround?modelCacheKey(s.surround):null,(s.cast||[]).map(x=>[x.role,modelCacheKey(x)])]);
}
