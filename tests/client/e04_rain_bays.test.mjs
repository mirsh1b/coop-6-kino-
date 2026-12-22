import {test} from 'node:test';
import assert from 'node:assert/strict';
import {T,B,read,decode,glb} from './authoring/posed_court.mjs';
import {attachDressing} from '../../assets/visual/stage.mjs';
const main='assets/visual/e04_road.glb',dress='assets/visual/e04_s01_rain_context.glb';
function distance(scene,x,z,y0=3.19){
 const r=new T.Raycaster(B(x,y0,z),new T.Vector3(0,0,-1),.01,8);
 scene.updateMatrixWorld(true);
 return r.intersectObject(scene,true).filter(h=>h.object.visible&&h.object.material?.name!=='clear_glass'&&!h.object.material?.transparent).map(h=>[h.distance,h.object.name,h.object.material.name])[0];
}
test('only the granted street dressing opens three real shop apertures, backing stays neutral and visible',async()=>{
 const stock=await decode(main),copy=stock.clone(true),noChange=stock.clone(true),far=await decode(dress);
 const points=[-7.35,-2.12,.92].flatMap(c=>[[c+.23,1.18],[c-.26,.83],[c+.31,1.62]]);
 let before=points.map(([x,z])=>distance(stock,x,z));
 assert.ok(before.every(h=>h&&h[0]<.37));
 const baseOuter=noChange.getObjectByName('set_wall').geometry;
 attachDressing(copy,far);
 assert.notEqual(copy.getObjectByName('set_wall').geometry,baseOuter);
 assert.equal(stock.getObjectByName('set_wall').geometry,baseOuter);
 assert.equal(noChange.getObjectByName('set_wall').geometry,baseOuter);
 const after=points.map(([x,z])=>distance(copy,x,z));
 assert.ok(after.every(h=>h&&h[0]>.82&&h[0]<3.50),JSON.stringify({before,after}));
 for(const name of ['e04_pharmacy_door','e04_folding_sign','e04_receiver','e04_sign','e04_van','set_glaze']){
  assert.equal(stock.getObjectByName(name).geometry,copy.getObjectByName(name).geometry,name+' story asset modified');
 }
 assert.ok(points.every(([x,z],i)=>Math.abs(distance(stock,x,z)[0]-before[i][0])<1e-10));
});
test('meter-scale material maps stay within the scene, true staggered arcade is beyond the walk',async()=>{
 const stock=await decode(main),s=stock.clone(true),far=await decode(dress);attachDressing(s,far);
 const gl=glb(dress),keys=new Map(gl.materials.map(m=>[m.name,m]));
 for(const [name,mat] of [['set_wet','rain_aggregate'],['set_puddle','rain_water'],['set_sect','rain_paver'],['set_kerb','rain_granite']]){
  const mesh=s.getObjectByName(name),orig=stock.getObjectByName(name),pbr=keys.get(mat).pbrMetallicRoughness;
  assert.ok(keys.get(mat).normalTexture&&pbr.metallicRoughnessTexture&&pbr.baseColorTexture);
  assert.equal(mesh.material.name,mat);assert.equal(mesh.geometry.attributes.uv.count,orig.geometry.attributes.position.count);
  assert.equal(orig.geometry.attributes.uv,undefined);assert.notEqual(mesh.geometry,orig.geometry);
  assert.deepEqual(Array.from(mesh.geometry.attributes.position.array),Array.from(orig.geometry.attributes.position.array));
 }
 const donated=s.getObjectByName('e04_rain_arcade'),bb=new T.Box3().setFromObject(donated);assert.ok(-bb.max.z>9.6&&bb.getSize(new T.Vector3()).z>2.6);
 const arch=Object.entries(JSON.parse(read('art/units/E04.json')).shots).filter(([,v])=>v.dressing?.model===dress);
 assert.deepEqual(arch.map(([id])=>id),Array.from({length:6},(_,i)=>'E04.S01.P0'+(i+1)));
});
test('the three closest distant blocks have actual south AND east recessed windows, not printed screens',async()=>{
 const city=await decode(dress);city.updateMatrixWorld(true);
 for(const [x,y,w,d] of [[-32,-11.2,11.8,11],[-32,8.7,12.9,8.9],[6.2,24.3,14,10.5]]){
  for(const [o,dir] of [[B(x-w/2+w/Math.max(2,Math.floor(w/2.70))*.5,y-d/2-.055,1.18),new T.Vector3(0,0,-1)],
      [B(x+w/2+.055,y-d/2+d/Math.max(2,Math.floor(d/2.7))*.5,1.18),new T.Vector3(-1,0,0)]]){
   const intersect=new T.Raycaster(o,dir,.009,1.6).intersectObject(city,true).find(h=>h.object?.isMesh);
   assert.ok(intersect&&intersect.distance>=.36&&intersect.distance<=.90,'flat far bay at '+o.toArray()+': '+intersect?.distance);
  }
 }
});
test('neutral receiver casing travels under the original role-gated object, no fixed copy appears next to the car',async()=>{
 const stock=await decode(main),copy=stock.clone(true);attachDressing(copy,await decode(dress));
 const receiver=copy.getObjectByName('e04_receiver'),details=copy.getObjectByName('e04_receiver_relief');
 assert.equal(details.parent,receiver);assert.equal(receiver.userData.stageGrantOnly,true);
 assert.equal(copy.getObjectByName('shot_dressing').getObjectByName('e04_receiver_relief'),undefined);
 const orig=stock.getObjectByName('e04_receiver');assert.deepEqual(receiver.position.toArray(),orig.position.toArray());
 let cube;receiver.traverse(o=>{if(o.isMesh&&o.material.name==='rubber')cube=o});assert.equal(cube.visible,false);
 const bounds=new T.Box3().setFromObject(details);assert.ok(bounds.getSize(new T.Vector3()).y<.166);
 assert.equal(stock.getObjectByName('cab_part_34').material.name,'upholstery');assert.equal(copy.getObjectByName('cab_part_34').material.name,'cab_seat_weave');
});
