// A real seated skin/bench regression, not an artistic or Windows acceptance.
// This includes both scoped cameras and the authored support/contact geometry.
import fs from 'node:fs'; import path from 'node:path'; import assert from 'node:assert/strict';
const root=path.resolve(process.argv[2]||'.');
const source=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8').replace("j('art/units/E05.json')","j('art/units/E09.json')").replace("?'everyday':'trainee'","?'everyday':(['denis','vera'].includes(person.role)?'elite':'trainee')");
const {setup,T,palm,world}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
const vec=new T.Vector3(),ndc=new T.Vector2(),ray=new T.Raycaster();
function visible(o){for(;o;o=o.parent)if(!o.visible)return false;return true;}
let deepest=0,poses=0,bad=0,rays=0,minSupport=Infinity,closest=Infinity,vertexChecks=0,maxPalmError=0;
for(const n of [3,4]){
 const h=await setup('E09.S06.P0'+n),a=h.actors.asya;
 for(const t of [0,.5,1.3,2.4,3.8,5.25,7.7,9.95]){
  h.present(t);h.cam.updateMatrixWorld(true);a.group.updateMatrixWorld(true);let nearSupport=0;
  a.group.traverse(o=>{if(!o.isSkinnedMesh||!visible(o))return;o.skeleton.update();const attr=o.geometry.getAttribute('position');
   for(let i=0;i<attr.count;i++){
    o.getVertexPosition(i,vec);vec.applyMatrix4(o.matrixWorld);const x=vec.x,y=-vec.z,z=vec.y;vertexChecks++;
    if(Math.abs(x-2.27)<.31&&Math.abs(y+2.608)<.173){
     if(z>.39&&z<.4875){bad++;deepest=Math.max(deepest,.4875-z);}
     if(Math.abs(z-.4875)<.055)nearSupport++;
     if(z>=.4875)closest=Math.min(closest,z-.4875);
    }
   }
  });
  minSupport=Math.min(minSupport,nearSupport);assert(nearSupport>=50,'seated shell no longer close to cushioning');
  for(const s of ['l','r']){
   const f=world(a.bones['foot_'+s]);assert(Math.abs(f.y-.074)<.015,'foot not planted');
   // Both hands are now actual authored palm anchors, not standing idle IK.
   const target=h.c.actors.get('asya').hands[s];assert.equal(target.pad,'palm_locked');
   const p=palm(a,s);assert(p.y>.66&&p.y<.81,'lap gesture drift');
   if(t<=3.8){const uv=p.clone().project(h.cam);assert(Math.abs(uv.x)<1.02&&Math.abs(uv.y)<1.02,'supported hand cropped at primary reaction');}
  }
  for(const x of [-.32,0,.32])for(const y of [-.25,0,.25]){
   ray.setFromCamera(ndc.set(x,y),h.cam);ray.near=.04;ray.far=.19;
   const hit=ray.intersectObjects(Object.values(h.actors).map(a=>a.group),true).find(v=>visible(v.object));assert(!hit,'camera passes through actor');rays++;
  }
  poses++;
 }
 const original=h.raw;for(const inside of ['d','v']){
  const w=JSON.parse(fs.readFileSync(path.join(root,`assets/visual/clips/e09_return_wound_lamp_0${n}_${inside}.json`),'utf8'));
  for(const r of ['asya','care_worker'])assert.deepEqual(w.actors[r],original.actors[r]);assert.deepEqual(w.camera,original.camera);
 }
}
assert.equal(poses,16);assert.equal(rays,144);assert(deepest<.012,'hard seat compression beyond 12mm');assert(bad<35,'too much skin within the cushion');assert(closest<.03,'no plausible seating support');
console.log(JSON.stringify({poses,rays,vertexChecks,deepest,bad,minSupport,closest}));
