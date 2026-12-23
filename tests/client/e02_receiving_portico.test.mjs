import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';
import * as T from '../../assets/visual/vendor/three.mjs';import {GLTFLoader} from '../../assets/visual/vendor/gltf.mjs';
import {attachDressing} from '../../assets/visual/stage.mjs';
const root=new URL('../../',import.meta.url),file=p=>fs.readFileSync(new URL(p,root));
async function model(p){
 const b=file('assets/visual/'+p+'.glb'),n=b.readUInt32LE(12),doc=JSON.parse(b.subarray(20,20+n));
 delete doc.images;delete doc.textures;delete doc.samplers;
 for(const m of doc.materials||[])for(const md of [m,m.pbrMetallicRoughness||{}])for(const k of Object.keys(md))if(k.toLowerCase().includes('texture'))delete md[k];
 const js=Buffer.from(JSON.stringify(doc)),nl=(js.length+3)&~3,h=Buffer.alloc(20+nl,32);b.copy(h,0,0,20);h.writeUInt32LE(nl,12);js.copy(h,20);
 const out=Buffer.concat([h,b.subarray(20+n)]);out.writeUInt32LE(out.length,8);return(await new GLTFLoader().parseAsync(out.buffer.slice(out.byteOffset,out.byteOffset+out.byteLength),'')).scene;
}
const isShown=o=>{for(let p=o;p;p=p.parent)if(!p.visible)return false;return true};
test('two actual authorized square dressings: new leaves remain on their exact hinge at arbitrary angles; view rays still cannot look through',async()=>{
 const original=await model('set06');
 for(const suffix of ['d','v']){
 const base=original.clone(true),extra=await model('e02_s03_square_'+suffix);attachDressing(base,extra);base.updateMatrixWorld(true);
 assert(!base.getObjectByName('sq_phone_'+(suffix==='d'?'v':'d')));
 for(const side of ['left','right']){
 const sign=side==='left'?1:-1,target=base.getObjectByName(side+'entry'),dressed=base.getObjectByName('e02_receiving_'+side+'_leaf');
 assert.equal(dressed.parent,target);assert.equal(target.children.filter(o=>!o.visible).length,5);
 assert.equal(extra.getObjectByName(dressed.name).parent===target,false);
 for(const angle of [0,.28,-.38,.83]){
 target.rotation.y=angle;base.updateMatrixWorld(true);
 for(const x of [.20,.31,.52,.70,.81])for(const z of [1.13,1.34,1.52,1.72]){
   const p=target.localToWorld(new T.Vector3(sign*x,z,.18)),d=target.localToWorld(new T.Vector3(sign*x,z,-.08)).sub(p).normalize();const ray=new T.Raycaster(p,d,.001,.30);
   const hits=ray.intersectObject(dressed,true).filter(h=>isShown(h.object));assert(hits.length>0,side+' has a clear opening');
   assert(hits.some(h=>h.object.material?.name==='e02_backlight'),'lost opaque rear glazing');
 }
 }
 target.rotation.y=0;
 }
 }
 assert(!original.getObjectByName('e02_receiving_left_leaf'));assert(original.getObjectByName('leftentry').children.every(o=>o.visible));
});
test('new upper/slab materials stay entirely local to cutaway and both sources contain no external texture URI',()=>{
 for(const suffix of ['d','v']){
  const b=file('assets/visual/e02_s03_square_'+suffix+'.glb'),g=JSON.parse(b.subarray(20,20+b.readUInt32LE(12)));
  assert(g.images.every(x=>Number.isInteger(x.bufferView)&&!x.uri));const m=g.materials.find(x=>x.name==='yard_aggregate');assert(m.normalTexture&&m.pbrMetallicRoughness.metallicRoughnessTexture);
  const marker=g.nodes.find(x=>x.name==='city_court_wall_returns');assert(marker&&g.meshes[marker.mesh].primitives.some(p=>g.materials[p.material].normalTexture));
 }
});
