import assert from 'node:assert/strict';
import {setup,palm,world,T} from './e05_transfer_metric_helpers.mjs';

// The reverse is physically inside the hall, with the old card and film still
// moving independently. Ignore only the last few millimetres of the target;
// the performer's OWN clothes, head and the fixed fittings remain blockers.
const h=await setup('E05.S04.P02'),a=h.actors.vera,ray=new T.Raycaster(),counts={card:0,hand:0,film:0,title:0};
function witness(p,tol,meshes){
  const uv=p.clone().project(h.cam),dir=p.clone().sub(h.cam.position);assert.ok(Math.abs(uv.x)<.95&&Math.abs(uv.y)<.95);
  ray.set(h.cam.position,dir.clone().normalize());ray.near=h.cam.near;ray.far=dir.length()-tol;
  return ray.intersectObjects(meshes,false).find(q=>{
    const m=Array.isArray(q.object.material)?q.object.material[q.face.materialIndex]:q.object.material;
    return !(m?.transparent&&m.opacity<.65);
  })?.object.name||null;
}
for(let i=16;i<=76;i++){
  const t=i*.25;h.present(t);const meshes=[];h.scene.traverseVisible(o=>{if(o.isMesh){
    if(o.isSkinnedMesh){o.skeleton.update();o.computeBoundingSphere();}meshes.push(o);
  }});
  const card=witness(h.pt('transfer_card_blank',0,0,.002),.021,meshes);
  const hand=witness(palm(a,'l'),.052,meshes);
  // Moving film can pass across its neighbouring hand/medium. A coat,
  // neck, glazed cabinet, headphone stand or other fixture must not.
  for(const [what,hit] of [['card',card],['hand',hand]]){
    assert.ok(!hit||/^transfer_film(?:_|$)/.test(hit),`${what} hidden by ${hit} @${t}`);
    if(!hit)counts[what]++;
  }
  if(t===12||t===12.25){assert.equal(card,null);assert.equal(hand,null);
    assert.equal(witness(world(a.bones.lowerarm_l),.075,meshes),null);}
  if(t<=9){assert.equal(witness(h.pt('transfer_film',-.08,0,.006),.023,meshes),null);counts.film++;}
  if(t>=16.5){assert.equal(witness(h.pt('transfer_versions',-.015,0,.002),.018,meshes),null);counts.title++;}
}
assert.ok(counts.card>=59&&counts.hand>=54);assert.equal(counts.film,21);assert.equal(counts.title,11);
console.log(JSON.stringify(counts));
