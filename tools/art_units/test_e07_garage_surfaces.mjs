/** E07.S01 garage: actual floor rays, material grants and physically scaled
 * two-role shot coverage. This is not a GPU render or colour/film acceptance. */
import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';
const root=path.resolve(process.argv[2]||'.'),src=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8').replace("j('art/units/E05.json')","j('art/units/E07.json')");
const H=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64')),T=H.T, ray=new T.Raycaster(),report={floorSamples:0,underTileMm:[],seats:[]};
const b=fs.readFileSync(path.join(root,'assets/visual/e07_garage.glb')),g=JSON.parse(b.subarray(20,20+b.readUInt32LE(12))),mats=['garage_cement','garage_green','bay_floor_aggregate','bay_floor_repair'];
for(const name of mats){
 const m=g.materials.find(x=>x.name===name);assert(m);const p=m.pbrMetallicRoughness;
 assert(p.baseColorTexture&&p.metallicRoughnessTexture&&m.normalTexture);for(const d of [p.baseColorTexture,p.metallicRoughnessTexture,m.normalTexture]){const i=g.images[g.textures[d.index].source];assert(i.bufferView!==undefined&&!i.uri);}
}
const times=[.125,1.4,4.2,6.6,8.9,10.4,12.1,14.4,15.85];
for(const sid of ['E07.S01.P17','E07.S01.P18']){
 const h=await H.setup(sid);h.present(0);const floor=[];const mesh=[];h.sc.traverse(o=>{if(o.isMesh&&o.material.name!=='clear_glass'){mesh.push(o);if(['bay_floor_aggregate','bay_floor_repair'].includes(o.material.name))floor.push(o);}});
 if(sid.endsWith('P17')){
  assert.equal(floor.length,2);
  // 50 off-edge random-like points genuinely inside both the floor plates
  // and supporting slab. Two distinct physical planes; no duplicate surface.
  for(const x of [-4.94,-2.81,.18,2.89,5.08])for(let i=0;i<10;i++){
   const z=-6.91+i*1.49+.031*(i%3);
   ray.set(new T.Vector3(x,1,z),new T.Vector3(0,-1,0));const ys=ray.intersectObjects(floor,false).map(q=>q.point.y);
   assert.equal(ys.length,2,[x,z,ys]);const delta=(ys[0]-ys[1])*1000;
   assert(Math.abs(ys[0]+.0005)<1e-5&&Math.abs(delta-8)<.015,[x,z,ys]);report.floorSamples++;report.underTileMm.push(+delta.toFixed(5));
  }
 }
 let visibleMin=999,visibleMax=0,rays=0,under=0;
 for(const t of times){h.present(t);let hits=0;for(let i=0;i<18;i++)for(let j=0;j<12;j++){ray.setFromCamera({x:(i+.5)/9-1,y:(j+.5)/6-1},h.cam);const q=ray.intersectObjects(mesh,false).find(a=>a.object.visible);rays++;if(!q&&ray.ray.direction.y<-.020)under++;if(mats.includes(q?.object.material.name))hits++;}visibleMin=Math.min(visibleMin,hits);visibleMax=Math.max(visibleMax,hits);}
 assert(visibleMin>=14&&under===0,[sid,visibleMin,under]);report.seats.push({sid,times:times.length,rays,minMaterialCells:visibleMin,maxMaterialCells:visibleMax,belowHorizonVoids:under});
}
report.underTileMm=[Math.min(...report.underTileMm),Math.max(...report.underTileMm)];console.log(JSON.stringify(report));
