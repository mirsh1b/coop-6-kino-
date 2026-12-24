// Opening load, both role cameras share the same choreography. Measures the real
// skinned faces against the indexed furniture triangles and the palms against
// the moving trolley grip. Not a substitute for presentation or audio review.
import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
const root = path.resolve(process.argv[2] || '.');
const source = fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8')
  .replace("j('art/units/E05.json').shots[sid]", "j('art/catalog.json').shots[sid]");
const H = await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
const h = await H.setup('E02.S02.P02'), {T} = H;
const read = p => JSON.parse(fs.readFileSync(path.join(root,p)));
const first = read('assets/visual/clips/ce02s02p01.json'), second = read('assets/visual/clips/ce02s02p02.json');
for (const who of ['porterb','porterd']) assert.deepEqual(first.actors[who],second.actors[who]);
assert.deepEqual(first.props.chair,second.props.chair); assert.deepEqual(first.props.trolley,second.props.trolley);
const face={};for(const role of ['porterb','porterd']){let f;h.actors[role].mesh.traverse(o=>{if(o.isSkinnedMesh&&/_face$/i.test(o.name))f=o;});if(!f)throw Error('skin missing');const a=f.geometry.attributes,pts=[];for(let i=0;i<a.position.count;i++){let wt=0;for(let k=0;k<4;k++)if(/^(head|jaw)$/.test(f.skeleton.bones[a.skinIndex.getComponent(i,k)].name))wt+=a.skinWeight.getComponent(i,k);if(wt>.8&&i%19===0)pts.push(i);}face[role]={f,pts};}
let refs=[];for(const prop of ['chair','trolley'])h.obj(prop).traverse(o=>{if(!o.isMesh)return;const a=o.geometry,ps=a.attributes.position,ix=a.index,ts=[];for(let j=0;j<(ix?.count||ps.count);j+=3){const v=[j,j+1,j+2].map(n=>new T.Vector3().fromBufferAttribute(ps,ix?ix.getX(n):n));ts.push(v);}a.computeBoundingBox();refs.push({prop,o,ts,bb:a.boundingBox});});
const rays=[[.12,.21,1],[-.12,-.21,-1],[1,.09,.16],[-1,-.09,-.16]].map(v=>new T.Vector3(...v).normalize()),dst=new T.Vector3(),ray=new T.Ray(),tri=new T.Triangle(),close=new T.Vector3();
let poses=0,maxSeam=0;
for(let i=0;i<=64;i++){let t=i*.25;poses++;h.present(t);let hits={};
 for(const [role,{f,pts}] of Object.entries(face)){f.skeleton.update();const vertices=pts.map(n=>f.getVertexPosition(n,new T.Vector3()).applyMatrix4(f.matrixWorld));
  for(const {prop,o,ts,bb}of refs){const inv=o.matrixWorld.clone().invert();for(const vert of vertices){const v=vert.clone().applyMatrix4(inv);if(!bb.containsPoint(v))continue;
    let score=0;for(let k=0;k<4;k++){ray.set(v,rays[k]);let d=[];for(const [a,b,c]of ts)if(ray.intersectTriangle(a,b,c,false,dst))d.push(dst.distanceTo(v));
    d.sort((a,b)=>a-b);score+=d.filter((x,n)=>!n||x-d[n-1]>.0001).length%2;}
    if(score>=3){const k=[role,prop,o.material.name].join('/');let old=hits[k]||{n:0,depth:0};let distance=Infinity;for(const [a,b,c]of ts)distance=Math.min(distance,tri.set(a,b,c).closestPointToPoint(v,close).distanceTo(v));old.n++;old.depth=Math.max(old.depth,Math.round(distance*1000));hits[k]=old;}
   }}
 }
 for(const v of Object.values(hits)){if(t>=.50 && t<=15.75)assert.equal(v.n,0,`face in load @ ${t}: ${JSON.stringify(hits)}`);else maxSeam=Math.max(maxSeam,v.depth);}

}

assert.ok(maxSeam<=18, 'unchanged endpoint clearance worsened: '+maxSeam);
let maxGrip=0, gripPoses=0;
for(let i=0;i<=46;i++){
 const t=2.1+i*.1;h.present(t);let grip;
 h.obj('trolley').traverse(m=>{if(m.isMesh && m.material.name==='grip')grip=m;});
 assert.ok(grip,'physical crossbar missing');
 const box = new T.Box3().setFromObject(grip);
 for(const who of ['porterb','porterd']){
   const mm=1000*box.distanceToPoint(H.palm(h.actors[who],'r'));
   maxGrip=Math.max(maxGrip,mm);assert.ok(mm<30,`${who} palm away from bar: ${mm}mm @${t}`);
   gripPoses++;
 }
}
console.log(JSON.stringify({sharedRoleClips:2,facialPoses:poses,gripPoses,maxGripMm:+maxGrip.toFixed(2),existingEndpointMm:maxSeam}));
