/** Two instances of the actual skinned meshes, with texture availability
 * verified against their own GLBs. No WebGL preview or appearance sign-off. */
import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';import {pathToFileURL} from 'node:url';
const root=path.resolve(process.argv[2]||'.'),folder=path.join(root,'assets/visual');
const src=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8').replace("j('art/units/E05.json')","j('art/units/E07.json')");
const H=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64')),T=H.T;
const {fitTrainingYokes}=await import(pathToFileURL(path.join(folder,'look.mjs')).href);
const a=await H.setup('E07.S01.P15'),untouched=await H.setup('E07.S01.P16'),records=[];
for(const [role,id] of [['denis','01'],['vera','02']]){
 const b=fs.readFileSync(path.join(folder,'actor'+id+'.glb')),g=JSON.parse(b.subarray(20,20+b.readUInt32LE(12)));
 const get=n=>g.materials[g.meshes[g.nodes.find(x=>x.name===n).mesh].primitives[0].material];
 const y=get('Kit_patrol_Coach_yoke'),j=get('Kit_patrol_Jacket');assert(!y.normalTexture&&!y.pbrMetallicRoughness.baseColorTexture);assert(j.normalTexture&&j.pbrMetallicRoughness.baseColorTexture);
 const donor=a.actors[role].mesh.getObjectByName('Kit_patrol_Jacket');
 // Headless numerical helper strips actual images for speed; the presence
 // checks above are on shipped donor bytes. Identity here checks aliasing.
 donor.material.map=new T.Texture();donor.material.normalMap=new T.Texture();if(j.pbrMetallicRoughness.metallicRoughnessTexture)donor.material.roughnessMap=new T.Texture();
}
const target=m=>m.getObjectByName('Kit_patrol_Coach_yoke'),orig=Object.fromEntries(['denis','vera'].map(role=>{const y=target(a.actors[role].mesh);return[role,{geometry:y.geometry,material:y.material,skeleton:y.skeleton}]}));
const fit=fitTrainingYokes(a.actors);assert.equal(fit?.pieces,2);let freed=0;
for(const role of ['denis','vera']){
 const y=target(a.actors[role].mesh),check=target(untouched.actors[role].mesh),g=orig[role].geometry,m=orig[role].material,d=a.actors[role].mesh.getObjectByName('Kit_patrol_Jacket').material;
 assert.strictEqual(check.geometry,g);assert.strictEqual(check.material,m);
 assert.notStrictEqual(y.geometry,g);assert.notStrictEqual(y.material,m);assert.strictEqual(y.skeleton,orig[role].skeleton);
 assert.strictEqual(y.material.map,d.map);assert.strictEqual(y.material.normalMap,d.normalMap);assert.equal(y.material.envMapIntensity,.38);
 assert.deepEqual(y.geometry.index.array,g.index.array);
 for(const k of ['skinIndex','skinWeight','uv'])assert.deepEqual(y.geometry.attributes[k].array,g.attributes[k].array);
 const pa=g.attributes.position,pb=y.geometry.attributes.position,na=g.attributes.normal;let max=0,altered=0;
 for(let i=0;i<pa.count;i++){
  const diff=new T.Vector3().fromBufferAttribute(pb,i).sub(new T.Vector3().fromBufferAttribute(pa,i)),norm=new T.Vector3().fromBufferAttribute(na,i).normalize();
  assert(diff.dot(norm)>-.0000003);max=Math.max(max,diff.length());if(diff.length()>.00001)altered++;
 }
 assert(max>.0013&&max<.0026&&altered>75);
 y.geometry.addEventListener('dispose',()=>freed++);y.material.addEventListener('dispose',()=>freed++);
 records.push({role,originalVertices:pa.count,changedVertices:altered,maxOutsetMm:+(max*1000).toFixed(3)});
}
fit.dispose();assert.equal(freed,4);for(const role of ['denis','vera']){assert.strictEqual(target(a.actors[role].mesh).geometry,orig[role].geometry);assert.strictEqual(target(a.actors[role].mesh).material,orig[role].material);}
assert.equal(fitTrainingYokes({}),null);console.log(JSON.stringify(records));
