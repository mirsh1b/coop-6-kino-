import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';import {fileURLToPath} from 'node:url';
const root=fileURLToPath(new URL('../../',import.meta.url)),helper=fs.readFileSync(root+'tools/art_units/e05_transfer_metric_helpers.mjs','utf8').replace("path.resolve(process.argv[2]||'.')",JSON.stringify(root)).replace('art/units/E05.json','art/units/E08.json');
const {setup,T,B}=await import('data:text/javascript;base64,'+Buffer.from(helper).toString('base64'));
test('courtyard role camera clears the mounted notice and can see the lifted sheet',async()=>{
 const h=await setup('E08.S01.P04'),ray=new T.Raycaster(),meshes=[];h.sc.traverse(o=>{if(o.isMesh){for(let p=o;p;p=p.parent)if(!p.visible||p.userData.stageGrantOnly&&!h.c.props.has(p.name))return;meshes.push(o);}});
 for(let i=0;i<16;i++){
  const t=2.125+i*.125;h.present(t);for(let a of Object.values(h.actors))a.mesh.traverse(o=>{if(o.isSkinnedMesh&&o.visible){o.skeleton.update();o.computeBoundingSphere();}});
  const sheet=h.obj('night_nina_page'),goal=sheet.localToWorld(B(0,0,.002)),uv=goal.clone().project(h.cam);
  assert.ok(Math.abs(uv.x)<.85&&Math.abs(uv.y)<.85,'sheet outside the central image at '+t);
  assert.ok(!h.hit(goal,sheet,true),'sheet eclipsed by a body or the notice at '+t);
  let banner=0;
  for(let y=-3;y<=3;y++)for(let x=-3;x<=3;x++){
   ray.setFromCamera(new T.Vector2(x*.3,y*.3),h.cam);ray.near=h.cam.near;ray.far=h.cam.far;
   const hit=ray.intersectObjects(meshes,false).find(q=>!(q.object.material?.transparent&&q.object.material.opacity<.65));
   if(hit?.object.name.startsWith('p52_e08_gate_mount')&&hit.distance<.36)banner++;
   if(!x&&!y)assert.ok(!hit||hit.distance>.12,'geometry against lens at '+t);
  }
  assert.ok(banner<=24,'the mount occupies over half the central field at '+t);
 }
});
