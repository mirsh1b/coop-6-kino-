import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import * as T from '../../assets/visual/vendor/three.mjs';
import {isInteriorSet,lightReturnRoom} from '../../assets/visual/look.mjs';
const root=process.env.P52_ROOM_ART_ROOT||process.cwd();
const load=p=>fs.readFileSync(path.join(root,p));
function unpack(rel){
 const raw=load(rel),n=raw.readUInt32LE(12);const g=JSON.parse(raw.subarray(20,20+n).toString());const bin=raw.subarray(28+n);
 function attr(id){const a=g.accessors[id],v=g.bufferViews[a.bufferView],start=bin.byteOffset+(v.byteOffset||0)+(a.byteOffset||0),k={SCALAR:1,VEC3:3,VEC2:2}[a.type],Ctor={5123:Uint16Array,5125:Uint32Array,5126:Float32Array}[a.componentType];return new Ctor(bin.buffer,start,k*a.count)}
 return {g,attr};
}
function sceneRoom(role){
 const {g,attr}=unpack('assets/visual/e06_return_room_'+role+'.glb');const root=new T.Group();
 for(const node of g.nodes){if(node.mesh===undefined)continue;for(const p of g.meshes[node.mesh].primitives){
   const geom=new T.BufferGeometry();geom.setAttribute('position',new T.BufferAttribute(attr(p.attributes.POSITION),3));geom.setIndex(new T.BufferAttribute(attr(p.indices),1));
   const obj=new T.Mesh(geom,new T.MeshBasicMaterial({side:T.DoubleSide}));obj.name=node.name;obj.userData.material=g.materials[p.material].name;root.add(obj);
 }}root.updateMatrixWorld(true);return {g,room:root};
}
const V=(x,y,z)=>new T.Vector3(x,z,-y);
for(const role of ['d','v'])test('E06 '+role+' has metre-deep glazing, working-surface contact and genuine mapped relief',()=>{
 const {g,room}=sceneRoom(role),ray=new T.Raycaster(),opaque=room.children.filter(o=>o.userData.material!=='clear_glass');
 for(const x of [-1.97,-1.36,-.63]){
   ray.set(V(x,2,1.95),V(0,1,0));const glass=ray.intersectObjects(room.children).find(h=>h.object.name==='glazing_return');
   assert.ok(glass&&glass.distance>.52&&glass.distance<.65,'missing physical glass at window');
   const h=ray.intersectObjects(opaque)[0];assert.ok(h&&h.distance>4.0&&h.distance<5.1,'opaque solid blocks gallery depth: '+h?.distance);
 }
 for(const x of [-.61,0,.61]){ray.set(V(x,.03,1.25),V(0,0,-1));const h=ray.intersectObjects(opaque)[0];assert.ok(h?.object.name==='return_desktop'&&Math.abs(h.point.y-1)<.00001,'contact surface changed');}
 const names=new Set(g.materials.filter(m=>m.normalTexture&&m.pbrMetallicRoughness.metallicRoughnessTexture).map(m=>m.name));
 for(const key of ['paint','underside','floor','desk_oak'])assert.ok(names.has(key),'missing physical material '+key);
 assert.ok(g.materials.find(m=>m.name==='strip_cover')?.emissiveFactor?.[0]>0);assert.equal(g.materials.find(m=>m.name==='clear_glass')?.alphaMode,'BLEND');
});
test('only two measured indoor views receive indoor probe/lights matching their actual ceiling geometry',()=>{
 const catalog=JSON.parse(load('art/units/E06.json'));assert.deepEqual(Object.entries(catalog.shots).filter(([,v])=>v.set==='inquiry').map(([k])=>k).sort(),['E06.S05.P03','E06.S05.P06']);
 assert.ok(isInteriorSet('inquiry'));assert.equal(isInteriorSet(catalog.shots['E06.S05.P04'].set),false);
 const sc=new T.Scene(),env=new T.Texture();lightReturnRoom(sc,env);
 assert.equal(sc.environment,env);assert.equal(sc.fog,null);
 assert.equal(sc.children.some(o=>o.isDirectionalLight),false);
 const {room}=sceneRoom('d');for(const [i,id] of ['return-desk-diffuser','return-back-diffuser','return-gallery-diffuser'].entries()){
  const l=sc.getObjectByName(id);assert.ok(l?.isSpotLight&&l.parent===sc);const groups=room.children.filter(o=>o.name==='return_practical_'+i);assert.ok(groups.length>0);
  const a=new T.Box3();for(const n of groups)a.expandByObject(n);const p=a.getCenter(new T.Vector3());assert.ok(l.position.distanceTo(p)<.12,'source detached from housing: '+id);
 }
});
