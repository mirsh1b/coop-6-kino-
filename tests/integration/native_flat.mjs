// Isolated Windows diagnostic only. This module is never shipped in a candidate.
export async function createStage(canvas) {
 const g=canvas.getContext('2d'); if(!g) throw Error('Missing 2D diagnostic surface');
 let frames=0,role='denis';canvas.dataset.stageBackend='qa-flat';canvas.dataset.stageQuality='qa-fixture';
 return {async preload(){},async prepare(x){role=x.role;},draw(ms,ctx) {
  g.fillStyle=role==='vera'?'#345945':'#283a55';g.fillRect(0,0,canvas.width,canvas.height);
  g.fillStyle='#eee';g.fillRect(8+((ctx.sceneTimeMs??ms)/20)%Math.max(1,canvas.width-20),21,12,12);
  canvas.dataset.stageFrameCount=String(++frames);return true;
 },dispose(){}};
}
