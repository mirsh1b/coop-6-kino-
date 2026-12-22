/** The factory panes have separate geometry from the frosted lower barrier.
 * A low-alpha cut-out discards the entire top row, so its native glass
 * semantic, BLEND mode, and actual metric thickness are intentionally tested. */
import fs from 'node:fs'; import path from 'node:path'; import {pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';
const root=path.resolve(process.argv[2]||'.'),visual=path.join(root,'assets/visual'),prefix=pathToFileURL(visual+'/').href;
const {MeshStandardMaterial}=await import(prefix+'vendor/three.mjs'),{finishMaterial}=await import(prefix+'look.mjs');
const rows=JSON.parse(fs.readFileSync(path.join(root,'art/units/E09.json'))).shots;
const paths=new Set(Object.entries(rows).filter(([id])=>/^E09\.S02[DV]\.P0[1-6]$/.test(id)).map(([,s])=>s.dressing.model));
assert.deepEqual([...paths].sort(),['assets/visual/e09_accounts_d.glb','assets/visual/e09_accounts_v.glb']);
for(const asset of paths){
 const b=fs.readFileSync(path.join(root,asset)),doc=JSON.parse(b.subarray(20,20+b.readUInt32LE(12)));
 const room=doc.meshes.find(m=>m.name==='press_quiet_room');assert(room);
 const find=name=>{
  const parts=room.primitives.filter(p=>doc.materials[p.material].name===name);
  assert.equal(parts.length,1,asset+' missing local '+name);
  const p=parts[0];return [doc.materials[p.material],doc.accessors[p.attributes.POSITION]];
 };
 const [clear,high]=find('clear_glass'),[fog,low]=find('fog');
 assert.equal(clear.alphaMode,'BLEND');assert.equal(fog.alphaMode,'BLEND');
 assert.equal(high.count,72);assert.equal(low.count,72);
 assert(high.min[1]>.95&&high.max[1]>2.7);assert(Math.abs(high.max[2]-high.min[2]-.009)<1e-5);
 assert(low.max[1]<.901&&low.min[1]<.12);assert.equal(fog.pbrMetallicRoughness.baseColorFactor[3],.49);
 const m=new MeshStandardMaterial({name:clear.name,transparent:true,opacity:clear.pbrMetallicRoughness.baseColorFactor[3]});
 finishMaterial(m,true);assert.equal(m.transparent,true);assert.equal(m.depthWrite,false);
 assert(m.alphaTest===0&&m.opacity>0&&m.opacity<.25,'upper pane gets discarded or hides the room');
 console.log(path.basename(asset), 'three upper panes, original lower barrier, native optical pass');
}
