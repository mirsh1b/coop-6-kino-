// Graphics is a build choice, not a local player preference. The retail renderer
// never reads old profiles, URL parameters or adapter labels to select lower art.
export const GRAPHICS_PROFILE='high';
export function highQualityError(e){
 return e?.code==='high-context'?'Высокая графика недоступна. Включите аппаратное ускорение в браузере или откройте ссылку в браузере с WebGL 2.':null;
}
