// Real carried metal token in the second camera; actor skin must not hide the main
// action merely because its numeric transform exists on the table.
import assert from 'node:assert/strict';
import {setup,world} from './e05_transfer_metric_helpers.mjs';
const h=await setup('E05.S09.P04');
for(const t of [3.95,5.45,6.60,7.33,7.64]){
  h.present(t);h.cam.updateMatrixWorld(true);
  for(const a of Object.values(h.actors))a.mesh.traverseVisible(o=>{
    if(o.isSkinnedMesh){o.skeleton.update();o.computeBoundingSphere();if(o.boundingBox)o.computeBoundingBox();}
  });
  const points=[[0,0,.013],[.003,.002,.013],[-.002,.001,.012]];
  const clear=points.map(p=>h.read('thimble',...p,true))
    .filter(([x,y,blocker])=>Math.abs(x)<.90&&Math.abs(y)<.88&&!blocker);
  assert.ok(clear.length,'working object is hidden or outside the active insert at '+t);
}
// The authored next beat is the presenter's reaction, not another insert of the token.
h.present(9.8);h.cam.updateMatrixWorld(true);
const face=world(h.actors.hall_zoya.bones.head),ndc=face.clone().project(h.cam);
assert.ok(face.distanceTo(h.cam.position)>1.10&&Math.abs(ndc.x)<.85&&Math.abs(ndc.y)<.9,'presenter lost after the handoff');
console.log('PASS: Vera sees the real exhibit during its delivery and the following presenter reaction');
