// Measured sight lines from the shipped character cameras, ignoring character
// meshes to test the backdrop. These are geometry probes, not screen area or A/V.
import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';
const root=path.resolve(process.argv[2]||'.'),src=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8').replace("const row=j('art/units/E05.json').shots[sid],sc=","const base=j('art/catalog.json').shots[sid],row={...base,...base.performances.Nsafe_Tpre},sc=");
const {setup,T}=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'));
const b=fs.readFileSync(path.join(root,'assets/visual/e08_night_court.glb'));const g=JSON.parse(b.subarray(20,20+b.readUInt32LE(12)));
const det=['court_west_airer','court_east_linen','court_east_planted_sill'],cloth=g.materials.find(m=>m.name==='court_laundry_linen');
assert(cloth.doubleSided&&cloth.normalTexture&&cloth.pbrMetallicRoughness.baseColorTexture&&cloth.pbrMetallicRoughness.metallicRoughnessTexture);
let tris=0,draws=0,nodes={};
for(const name of det){const n=g.nodes.find(n=>n.name===name);assert(n);
 const ps=g.meshes[n.mesh].primitives;let sum=0;
 for(const p of ps){const count=g.accessors[p.indices].count/3;assert(Number.isInteger(count));sum+=count;const pos=g.accessors[p.attributes.POSITION];
  assert(name===det[0]?pos.max[0]<-7.63:pos.min[0]>7.63,'all furniture must remain inside, beyond glazing');}
 tris+=sum;draws+=ps.length;nodes[name]=sum;
}
assert(tris<5300&&draws<=13,'bounded detail budget');
let results=[];
for(const role of ['K','V']){
 const h=await setup('E08.T01.'+role),rc=new T.Raycaster(),counts=[0,0,0],timeMarks=[new Set(),new Set(),new Set()];let rays=0;
 for(const t of [45,48,52,55,57.5,60,64,69,75,78,84,89]){h.present(t);
  for(let ix=0;ix<17;ix++)for(let iy=0;iy<11;iy++){rc.setFromCamera(new T.Vector2(-.92+1.84*ix/16,-.76+1.54*iy/10),h.cam);
   const v=rc.intersectObject(h.sc,true).find(q=>{for(let p=q.object;p;p=p.parent)if(!p.visible)return false;const m=Array.isArray(q.object.material)?q.object.material[q.face.materialIndex]:q.object.material;return !(m.transparent&&m.opacity<.65);});
   ++rays;if(!v)continue;const i=det.findIndex(x=>v.object.name===x||v.object.name.startsWith(x+'_'));if(i>=0){counts[i]++;timeMarks[i].add(t);}
  }}
 results.push({role,rays,counts,distinctTimes:timeMarks.map(s=>s.size)});
}
console.log(JSON.stringify({tris,draws,nodes,results}));const [k,v]=results;
assert(k.counts[0]>=6&&k.distinctTimes[0]>=3,'western linens invisible');
assert(v.counts[1]+v.counts[2]>=5&&Math.max(v.distinctTimes[1],v.distinctTimes[2])>=2,'eastern resident objects invisible');
