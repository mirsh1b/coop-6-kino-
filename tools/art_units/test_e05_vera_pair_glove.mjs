// Real moving glove in the second camera; actor skin must not hide the main
// action merely because its numeric transform exists on the table.
import assert from 'node:assert/strict';
import {setup} from './e05_transfer_metric_helpers.mjs';
const h=await setup('E05.S07.P04');
for(const t of [3.95,6.60,7.33,9.30]){
  h.present(t);h.cam.updateMatrixWorld(true);
  for(const a of Object.values(h.actors))a.mesh.traverseVisible(o=>{
    if(o.isSkinnedMesh){o.skeleton.update();o.computeBoundingSphere();if(o.boundingBox)o.computeBoundingBox();}
  });
  const points=[[-.025,-.014,.016],[0,0,.018],[.025,.018,.02]];
  const clear=points.map(p=>h.read('mitten_r',...p,true))
    .filter(([x,y,blocker])=>Math.abs(x)<.90&&Math.abs(y)<.88&&!blocker);
  assert.ok(clear.length,'glove is hidden or outside the active insert at '+t);
}
console.log('PASS: Vera sees the moving glove in all four action windows');
