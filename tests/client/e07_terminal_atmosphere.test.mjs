import test from 'node:test';
import assert from 'node:assert/strict';
import {finishMaterial} from '../../assets/visual/look.mjs';
import {T,read,readClip,frameCamera,applyProps,curve,B,glb,decode} from './authoring/posed_court.mjs';
const grants=JSON.parse(read('art/units/E07.json')).shots;
const file='assets/visual/e07_airfield_atmosphere.glb', ids=['E07.S05.P09','E07.S05.P10'];
test('terminal atmosphere is private to the two authorised terminal plans, with a genuine external light/roof/ridge volume',()=>{
 const selected=[];
 for(let e=1;e<=10;e++)for(const [id,g] of Object.entries(JSON.parse(read(e===1?'art/catalog.json':'art/units/E'+String(e).padStart(2,'0')+'.json')).shots)){
  if(g.dressing?.model===file)selected.push(id);
 }
 assert.deepEqual(selected.sort(),ids);for(const id of ids)assert.equal(grants[id].model,'assets/visual/e07_airview.glb');
 const doc=glb(file),nodes=new Map(doc.nodes.map(n=>[n.name,n]));
 function bounds(name){
  const n=nodes.get(name);assert.ok(n,name);const p=doc.meshes[n.mesh].primitives[0],a=doc.accessors[p.attributes.POSITION];
  return {min:a.min,max:a.max};
 }
 const sky=bounds('air_window_daylight'),ridge=bounds('air_distant_ridgeline'),roof=bounds('air_service_roofs');
 // glTF Z is the negated Blender/North axis. These are three non-coplanar,
 // real metre ranges behind the original terminal's north wall at 4.2 m.
 assert.ok(-sky.max[2]>45&&-sky.min[2]>62);assert.ok(-ridge.max[2]>40&&-ridge.min[2]<46);
 assert.ok(-roof.max[2]>19&&-roof.min[2]<30.5);
 assert.equal(doc.images.length,1);const im=doc.images[0];assert.equal(im.mimeType,'image/jpeg');
 assert.ok(Number.isInteger(im.bufferView));assert.ok(!im.uri);assert.ok(!doc.animations?.length);
 assert.ok(!doc.nodes.some(n=>n.name.includes('far_airliner')||n.name.includes('pane')));
});
for(const id of ids)test(id+' keeps the original moving civil plane clear across the new exterior, without covering the terminal foreground',async()=>{
 const spec=grants[id],set=await decode(spec.model),dressing=await decode(file);
 set.add(dressing);
 const camera=new T.PerspectiveCamera(42,16/9,.06,110),clip=readClip(JSON.parse(read(spec.clip)),curve);
 const box=new T.Box3(),cent=new T.Vector3(),ndc=new T.Vector3(),dir=new T.Vector3();
 const ray=new T.Raycaster();dressing.updateMatrixWorld(true);const plane=set.getObjectByName('far_airliner');assert.ok(plane);
 const world={scenery:set,actors:{},n:{}};let visible=0,clear=0;const marks=[];
 for(let i=0;i<=40;i++){
  const t=.6+i*(6.8/40);applyProps(world,clip,t,T,B);set.updateMatrixWorld(true);
  frameCamera(camera,clip,t,T,B);camera.updateMatrixWorld(true);box.setFromObject(plane);box.getCenter(cent);
  ndc.copy(cent).project(camera);if(Math.abs(ndc.x)>.92||Math.abs(ndc.y)>.92||Math.abs(ndc.z)>=1)continue;
  visible++;marks.push(+cent.x.toFixed(3));dir.copy(cent).sub(camera.position);ray.set(camera.position,dir.clone().normalize());ray.near=.045;ray.far=dir.length()-.05;
  if(!ray.intersectObject(dressing,true).length)clear++;
 }
 assert.ok(visible>=12,'must cover real, in-frame aircraft poses rather than an empty range '+visible);
 assert.equal(clear,visible,'new roof/sky blocks the flight path');
 assert.ok(Math.max(...marks)-Math.min(...marks)>12,'original moving flight still crosses the real role view');
});

test('terminal soft sky is luminous air; distance fog remains enabled on ordinary surfaces',()=>{
 const mat=new T.MeshStandardMaterial({map:new T.Texture()});mat.name='air_haze_sky';finishMaterial(mat,true);
 assert.equal(mat.fog,false);assert.equal(mat.emissiveMap,mat.map);assert.ok(mat.emissiveIntensity>.70);
 const roof=new T.MeshStandardMaterial();roof.name='air_roof_slate';finishMaterial(roof,true);assert.equal(roof.fog,true);
});
