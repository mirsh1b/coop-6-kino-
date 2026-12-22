// Actual shipped triangles in metres. This is not a two-client A/V sign-off.
import fs from 'node:fs'; import path from 'node:path'; import assert from 'node:assert/strict'; import * as T from '../../assets/visual/vendor/three.mjs';
const arg=process.argv[2]||'assets/visual/e08_night_court.glb',data=fs.readFileSync(arg),len=data.readUInt32LE(12),g=JSON.parse(data.subarray(20,20+len)),bin=data.subarray(28+len),V=(x,y,z)=>new T.Vector3(x,z,-y);
function attr(id){let a=g.accessors[id],v=g.bufferViews[a.bufferView],type={5123:Uint16Array,5125:Uint32Array,5126:Float32Array}[a.componentType];return new type(bin.buffer,bin.byteOffset+(v.byteOffset||0)+(a.byteOffset||0),a.count*({SCALAR:1,VEC3:3,VEC2:2}[a.type]));}
let meshes=[]; for(let n of g.nodes){if(n.mesh==null)continue;for(let p of g.meshes[n.mesh].primitives){let geo=new T.BufferGeometry();geo.setAttribute('position',new T.BufferAttribute(attr(p.attributes.POSITION),3));geo.setIndex(new T.BufferAttribute(attr(p.indices),1));let m=new T.Mesh(geo,new T.MeshBasicMaterial({side:T.DoubleSide}));m.name=n.name;m.userData.mat=g.materials[p.material].name;meshes.push(m);}}
const ray=new T.Raycaster(),dist=(p,d,meshes)=>{ray.set(p,d);return ray.intersectObjects(meshes,false)[0]}, glass=meshes.filter(m=>m.name==='court_glazing'),solid=meshes.filter(m=>m.name!=='court_glazing');let probes=[];
for(let [pos,dir] of [[[-5.545,5.02,1.57],[0,1,0]],[[5.44,5.02,1.62],[0,1,0]],[[-6.23,3.55,1.795],[-1,0,0]],[[6.23,3.55,1.725],[1,0,0]],[[-3.38,6.17,1.67],[0,1,0]],[[3.48,6.17,1.72],[0,1,0]]]){
 let p=V(...pos),v=V(...dir),a=dist(p,v,glass),b=dist(p,v,solid);
 assert.ok(a&&b&&b.distance-a.distance>1.8,`opaque before genuine interior: ${pos} ${a?.object?.name} ${a?.distance} ${b?.object?.name} ${b?.distance}`);
 probes.push({glassM:+a.distance.toFixed(3),opaqueM:+b.distance.toFixed(3),surface:b.object.name});
}
const glassmat=g.materials.find(m=>m.name==='clear_glass');assert.equal(glassmat?.alphaMode,'BLEND');assert( glassmat.pbrMetallicRoughness.baseColorFactor[3]<.2);assert(glassmat.doubleSided);
const mats=['asphalt','stucco','gallery_laminate','gallery_sill','gallery_floor','gallery_terracotta'];for(const name of mats){let m=g.materials.find(x=>x.name===name);assert(m.normalTexture&&m.pbrMetallicRoughness.baseColorTexture&&m.pbrMetallicRoughness.metallicRoughnessTexture,name);}
const all=[...Object.values(JSON.parse(fs.readFileSync('art/catalog.json')).shots),...Object.values(JSON.parse(fs.readFileSync('art/units/E08.json')).shots)].filter(o=>o.model==='assets/visual/e08_night_court.glb');
const eligible=meshes.filter(m=>m.name.startsWith('court_')&&m.name!=='court_glazing');
let cams=0,probesActive=0,obstruct=[],seen=new Set();for(let x of all){
 const clips=[x.clip,...Object.values(x.performances||{}).map(v=>v.clip)].filter(Boolean);
 for(const cp of clips){if(seen.has(cp))continue;seen.add(cp); const clip=JSON.parse(fs.readFileSync(cp));const keys=clip.camera||[];
 // Every authored lens key tests the unobstructed line to its authored subject.
 for(let k of keys){if(!Array.isArray(k)||k.length<7)continue;cams++;let p=V(...k.slice(1,4)),target=V(...k.slice(4,7)),v=target.clone().sub(p);let distance=v.length();if(!distance)continue;
  // Only game targets in the court can represent an old landmark; exclude a
  // deliberately far subject/sky, which is supposed to see the new courtyard.
  if(Math.abs(target.x)>7.06||target.z < -5.69||target.z>3.1)continue;probesActive++; let h=dist(p,v.normalize(),eligible);
  if(h&&h.distance<distance-.035)obstruct.push([cp,k[0],h.object.name,h.distance,distance]);
 }
 }
}
assert.deepEqual(obstruct,[]); console.log(JSON.stringify({glassAndRear:probes,verifiedPbr:mats.length,consumerShotIds:all.length,distinctPerformanceClips:seen.size,authoredCameraKeys:cams,validInnerLandmarks:probesActive,newlyBlocked:obstruct.length},null,2));
