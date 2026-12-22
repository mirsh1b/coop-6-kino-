/** E08.S02, the first ten seconds of the two elected body cameras. Real
 * animated facial meshes and opaque scene geometry, not an A/V signoff.
 * Run: node tools/art_units/test_e08_s02_canopy_read.mjs <checkout>.
 */
import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
const root = path.resolve(process.argv[2] || '.');
const common = fs.readFileSync(path.join(root, 'tools/art_units/e05_transfer_metric_helpers.mjs'), 'utf8');
const src = common
 .replace("const row=j('art/units/E05.json').shots[sid],sc=",
          "const base=j('art/catalog.json').shots[sid];const row={...base,...base.performances.Npre_Tpre},sc=")
 .replace("'everyday':'trainee'", "'everyday':(['denis','vera'].includes(person.role)?'patrol':'trainee')")
 .replace('42,16/9,.06,110', '42,16/9,.045,110');
const {setup, world, T, j, round} = await import('data:text/javascript;base64,' + Buffer.from(src).toString('base64'));

// Find the left/right surfaces in the indexed mesh, not a projected head box.
// Average deformed positions in their own local space before applying world matrix.
function facialSurfaces(actor) {
 const groups = [];
 actor.mesh.traverse(m => {
  if (!m.isSkinnedMesh || !/eyebrow|low-poly/.test(m.material.name)) return;
  const p = m.geometry.getAttribute('position'), ix = [...new Set(m.geometry.index.array)];
  for (const sign of [-1, 1]) {
   const ids = ix.filter(i => sign * p.getX(i) > 0);
   assert(ids.length >= 12, 'missing side of facial surface');
   groups.push([m, ids]);
  }
 });
 assert.equal(groups.length, 4, 'expected two eye centres and two brow centres');
 return groups;
}
const results = [];
for (const [view, wearer, target] of [['K','denis','timur'], ['V','vera','nina']]) {
 const h = await setup('E08.T01.' + view), actor = h.actors[target], groups = facialSurfaces(actor);
 const middle = j('assets/visual/clips/e08_t01_' + view.toLowerCase() + '_2.json');
 assert.deepEqual(h.raw.camera.at(-1), middle.camera[0], 'jump at the next slice');
 const tmp = new T.Vector3();
 let probes = 0, occluded = 0, cropped = 0, minMount = Infinity, maxMount = 0;
 for (let i=0; i<=200; ++i) {
  h.present(i/20);
  const a=world(h.actors[wearer].group), c=h.cam.position;
  const r=Math.hypot(a.x-c.x, a.z-c.z); minMount=Math.min(minMount,r); maxMount=Math.max(maxMount,r);
  const points=[world(actor.bones.head)];
  for (const [mesh, ids] of groups) {
   const v=new T.Vector3();
   for (const id of ids) v.add(mesh.getVertexPosition(id,tmp));
   points.push(mesh.localToWorld(v.multiplyScalar(1/ids.length)));
  }
  for(const p of points) {
   const q=p.clone().project(h.cam);
   occluded+=Number(!!h.hit(p,actor.group,true));
   cropped+=Number(q.z<=-1 || q.z>=1 || Math.abs(q.x)>=.98 || Math.abs(q.y)>=.98);
   probes++;
  }
 }
 results.push({view, poses:201, probes, occluded, cropped, minMountM:round(minMount), maxMountM:round(maxMount)});
}
console.log(JSON.stringify(results));
for (const q of results) {
 assert.equal(q.occluded,0,'opaque obstruction in '+q.view);
 assert.equal(q.cropped,0,'face crosses safe frame in '+q.view);
 assert(q.minMountM>.244 && q.maxMountM<.26,'detached body camera '+q.view);
}
