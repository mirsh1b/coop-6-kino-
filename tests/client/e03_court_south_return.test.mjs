import test from 'node:test';
import assert from 'node:assert/strict';
import {T, read, glb, decode, readClip, sample, frameCamera, B, curve} from './authoring/posed_court.mjs';

const base='assets/visual/e03_court.glb', wings='assets/visual/e03_court_entry.glb';
const south='assets/visual/e03_court_south_return.glb', reverse='E03.S04.P06';
const unit=JSON.parse(read('art/units/E03.json')).shots;
const later=Object.entries(unit).filter(([id,s])=>!id.startsWith('E03.S01.')&&[wings,south].includes(s.model));
const bin=p=>{const r=read(p);return r.subarray(28+r.readUInt32LE(12));};
const next=glb(south),older=glb(wings),newly=next.nodes.slice(older.nodes.length).map(x=>x.name);
const originalStage=await decode(base), wingStage=await decode(wings), southStage=await decode(south);
const part=(mesh,check)=>{for(let p=mesh;p;p=p.parent)if(check(p.name))return p.name;return '';};
function meshList(scene,predicate=()=>true){
 scene.updateMatrixWorld(true);const all=[];
 scene.traverse(o=>{if(o.isMesh&&predicate(o)){
  o.geometry.computeBoundingBox();all.push([o,o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld)]);
 }});return all;
}
const old=meshList(originalStage), expanded=meshList(wingStage), complete=meshList(southStage);
const backOnly=complete.filter(([o])=>part(o,n=>newly.includes(n)));
const annex=complete.filter(([o])=>part(o,n=>n.startsWith('e03_entry_')));
const r=new T.Raycaster(),uv=new T.Vector2(),point=new T.Vector3(),cam=new T.PerspectiveCamera(42,16/9,.045,110);
function intercept(list){const hits=[];for(const [mesh,box] of list)if(r.ray.intersectBox(box,point))hits.push(...r.intersectObject(mesh,false));return hits;}
function covered(list){for(const [mesh,box] of list)if(r.ray.intersectBox(box,point)&&r.intersectObject(mesh,false).length)return true;return false;}

test('one physical reverse enclosure joins the original wings; the other 23 shots continue the same courthouse',()=>{
 assert.equal(later.length,24);assert.deepEqual(later.reduce((a,[k])=>({...a,[k.slice(4,7)]:(a[k.slice(4,7)]||0)+1}),{}),{S02:8,S03:10,S04:6});
 assert.deepEqual(Object.keys(unit).filter(k=>unit[k].model===south),[reverse]);
 for(const field of ['nodes','meshes','materials','accessors','bufferViews','images','textures'])
  assert.deepEqual(next[field].slice(0,older[field].length),older[field],field);
 assert.deepEqual(bin(south).subarray(0,bin(wings).length),bin(wings));
 assert.deepEqual(next.scenes[0].nodes.slice(0,older.scenes[0].nodes.length),older.scenes[0].nodes);
 assert.ok(backOnly.every(([,b])=>b.min.z>=7.679));
 assert.equal(unit[reverse].clip,'assets/visual/clips/ce03s04p06.json');
 assert.equal(unit[reverse].dressing.model,'assets/visual/e03_crews_v.glb');
 let hit=x=>intercept(backOnly).sort((a,b)=>a.distance-b.distance)[0];
 r.near=.045;r.far=25;
 const ray=(x,y,z)=>r.set(B(x,y,z),B(0,-1,0));
 ray(1.08,-6.8,1.76);assert.ok(part(hit().object,n=>n==='e03_entry_south_caretaker'),'the arch opening looks through to real farther architecture');
 assert.ok(hit().distance>4.8);
 ray(1.08,-6.8,3.18);assert.ok(part(hit().object,n=>n==='e03_entry_south_border'),'the upper edge is a physical load-bearing cap');
 assert.ok(hit().distance<1.6);
 ray(2.51,-6.8,1.58);assert.ok(part(hit().object,n=>n==='e03_entry_south_masonry_arch'),'recess has actual brick depth and reveal');
});

test('all 24 real moving frusta keep a backing and added masonry cannot eclipse faces',()=>{
 let count=0,before=0;
 const proof={};const sun=B(-5.8,-4.02,5.04).normalize();
 const coords=Array.from({length:77},(_,i)=>[.985*(2*(i%11)/10-1),.985*(2*Math.floor(i/11)/6-1)]);
 for(const [id,s] of later){
  // The reverse now moves from one side of the working group to the other.
  // Keep the 4 Hz coverage for all 23 other lenses and also check the reverse midpoints.
  const c=readClip(JSON.parse(read(s.clip)),curve),n=Math.ceil(c.duration/(id===reverse?.125:.25));
  for(const t of [...Array.from({length:n+1},(_,i)=>c.duration*i/n),...(id===reverse?[2.252,8.981,18.75]:[])]){
   frameCamera(cam,c,t,T,B);cam.updateMatrixWorld(true);r.near=cam.near;r.far=cam.far;
   let misses=0;
   for(const [u,v] of coords){
    r.setFromCamera(uv.set(u,v),cam);count++;
    if(!covered(old)){before++;misses++;assert.ok(covered(s.model===south?complete:expanded),`${id} ${t}s ${u},${v}`);}
   }
   if(id===reverse&&[2.252,8.981,18.75].includes(t))proof[t]=misses;
   for(const a of c.actors.values()){
    const [x,y]=sample(a.root,t);assert.ok(Math.abs(x)<7&&y>-6,'architecture remains outside the occupied blocking');
    r.far=23;r.set(B(x,y,1.07),sun);assert.ok(!covered(annex),`${id} ${t}s intervenes in faces' key light`);
   }
  }
 }
 assert.ok(count>130000&&before>4500);
 assert.deepEqual(proof,{'2.252':11,'8.981':0,'18.75':24});
});
