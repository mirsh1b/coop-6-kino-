import assert from 'node:assert/strict';
import {setup,palm,world,T} from './e05_transfer_metric_helpers.mjs';

// Real actor, cloth and set geometry. Keep the end of the sightline distinct
// from the object's own skin thickness; opaque clothes are never excluded.
const h=await setup('E05.S04.P05'),ray=new T.Raycaster(),a=h.actors.vera;
const times=[0, .625, 2.85, 3.438, 4.038, 4.5, 5, 5.604, 6.45, 7.1, 7.65, 8.1, 11.5, 11.8, 12.25, 12.75];
let hands=0,labels=0,rays=0;
for(const t of times){
  h.present(t);const meshes=[];
  h.scene.traverseVisible(o=>{if(!o.isMesh)return;
    if(o.isSkinnedMesh){o.skeleton.update();o.computeBoundingSphere();}meshes.push(o);
  });
  function first(){return ray.intersectObjects(meshes,false).find(q=>{
    const m=Array.isArray(q.object.material)?q.object.material[q.face.materialIndex]:q.object.material;
    return !(m?.transparent && m.opacity<.65);
  });}
  function direct(p,tolerance){const uv=p.clone().project(h.cam),vec=p.clone().sub(h.cam.position);
    assert.ok(Math.max(Math.abs(uv.x),Math.abs(uv.y))<.94,`crop at ${t}`);
    ray.set(h.cam.position,vec.clone().normalize());ray.near=h.cam.near;ray.far=vec.length()-tolerance;
    const hit=first();assert.ok(!hit,`${hit?.object.name} at ${t}`);
  }
  if(t>=3.438 && t<=5.604){direct(palm(a,'l'),.052);direct(world(a.bones.head),.135);hands++;}
  if([3.438,4.038,5.604].includes(t))direct(h.pt('transfer_cord8',0,0,.15),.019);
  if(t>=11.5){direct(h.pt('transfer_timebound',0,0,.002),.020);labels++;}
  for(const x of [-.54,0,.54])for(const y of [-.38,0,.38]){
    ray.setFromCamera(new T.Vector2(x,y),h.cam);ray.near=.060;ray.far=.36;
    assert.ok(!first(),`near-camera obstacle at ${t},${x},${y}`);rays++;
  }
}
assert.equal(hands,5);assert.equal(labels,4);assert.equal(rays,144);
console.log(JSON.stringify({hands,labels,nearRays:rays}));
