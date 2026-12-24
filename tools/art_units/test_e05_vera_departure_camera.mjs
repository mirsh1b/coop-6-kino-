// Final E05.S05 private table read is unchanged. The withdrawing camera must
// not pass through the people walking to the doorway immediately afterwards.
import assert from 'node:assert/strict';
import {setup,T} from './e05_transfer_metric_helpers.mjs';
const h=await setup('E05.S05.P06'),ray=new T.Raycaster(),uv=new T.Vector2();
let checked=0;
for(let i=50;i<=80;i++){
  const t=i/5; h.present(t); h.cam.updateMatrixWorld(true);
  const meshes=[];
  for(const a of Object.values(h.actors)) a.mesh.traverseVisible(o=>{
    if(!o.isMesh)return;
    if(o.isSkinnedMesh){o.skeleton.update();o.computeBoundingSphere();if(o.boundingBox)o.computeBoundingBox();}
    meshes.push(o);
  });
  assert.ok(meshes.length>0);
  for(const x of [-.30,0,.30])for(const y of [-.27,0,.27]){
    ray.setFromCamera(uv.set(x,y),h.cam);ray.near=.04;ray.far=.62;
    assert.equal(ray.intersectObjects(meshes,false).length,0,'near clothing at '+t+'s '+x+','+y);
    checked++;
  }
}
assert.equal(checked,279);console.log('PASS: 279 central skin clearance rays across the table-to-door departure');
