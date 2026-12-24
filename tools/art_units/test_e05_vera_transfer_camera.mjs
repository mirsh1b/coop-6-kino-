import assert from 'node:assert/strict';
import {setup,palm,T} from './e05_transfer_metric_helpers.mjs';

// The index/prop IDs here are restricted to Vera's shipped take. These checks
// concern sightlines through actual dressed meshes, not artistic approval.
const h=await setup('E05.S04.P06'),ray=new T.Raycaster(),a=h.actors.vera;
const cord=[3.23,3.438,4.355,4.9,5.57],lid=[8.47,9.61,10.5,11.96,12.13],label=[13.75,14.4,15.25];
const times=[0,1.3,2.50,...cord,6.45,7.05,7.62,8.15,...lid,12.75,...label,15.85,16.42,17];
let sightlines=0,nearRays=0;
for(const t of times){
  h.present(t);const meshes=[];
  h.scene.traverseVisible(o=>{
    if(!o.isMesh)return;
    for(let n=o;n;n=n.parent)if(n.userData?.stageGrantOnly===true&&!h.c.props.has(n.name))return;
    if(o.isSkinnedMesh){o.skeleton.update();o.computeBoundingSphere();}
    meshes.push(o);
  });
  function first(){return ray.intersectObjects(meshes,false).find(q=>{
    const m=Array.isArray(q.object.material)?q.object.material[q.face.materialIndex]:q.object.material;
    return !(m?.transparent && m.opacity<.65);
  });}
  function visible(p,tolerance,label){
    const uv=p.clone().project(h.cam),v=p.clone().sub(h.cam.position);
    assert.ok(uv.z>0&&uv.z<1&&Math.abs(uv.x)<.80&&Math.abs(uv.y)<.80,`${label} outside action-safe picture at ${t}`);
    ray.set(h.cam.position,v.clone().normalize());ray.near=h.cam.near;ray.far=v.length()-tolerance;
    const hit=first();assert.ok(!hit,`${label} behind ${hit?.object?.name} at ${t}`);sightlines++;
  }
  if(cord.includes(t)){visible(palm(a,'l'),.052,'working palm');visible(h.pt('transfer_cord8',0,0,.15),.021,'cord');}
  if(lid.includes(t)){visible(palm(a,'r'),.052,'working palm');visible(h.pt('review_blue_lid',-.104,-.233,.018),.032,'lid lip');}
  if(label.includes(t))visible(h.pt('transfer_duty_face',.015,0,.002),.014,'personal tab');
  for(const x of [-.54,0,.54])for(const y of [-.38,0,.38]){
    ray.setFromCamera(new T.Vector2(x,y),h.cam);ray.near=h.cam.near;ray.far=.34;
    assert.ok(!first(),`near-camera geometry at ${t}, ${x},${y}`);nearRays++;
  }
}
assert.equal(sightlines,23);assert.equal(nearRays,9*times.length);
console.log(JSON.stringify({sightlines,nearRays,filmSeconds:h.raw.duration}));
