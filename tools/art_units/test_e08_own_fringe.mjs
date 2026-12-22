// Posed frontal pupil rays; a geometry regression, not visual or A/V signoff.
import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
const root=path.resolve(process.argv[2]||'.'),old=process.argv.includes('--before');
let helper=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8')
 .replace("const row=j('art/units/E05.json').shots[sid],sc=","const base=j('art/catalog.json').shots[sid];const row={...base,...base.performances.Nsafe_Tpre},sc=")
 .replace("'everyday':'trainee'","'everyday':(['denis','vera'].includes(person.role)?'patrol':'trainee')");
if(old)helper=helper.replace('path.join(root,p)),n=',"path.join(root,p.replace('actor07_e08_take.glb','actor07.glb'))),n=");
const {setup,T,j}=await import('data:text/javascript;base64,'+Buffer.from(helper).toString('base64'));
const view=await setup('E08.T01.K'),actor=view.actors.timur;
const hair=actor.mesh.getObjectByName('actor07_hair'),eye=actor.mesh.getObjectByName('actor07_eyes');
const face=actor.mesh.getObjectByName('actor07_face'),r=new T.Raycaster(),p=eye.geometry.attributes.position;
const groups=[[],[]];for(let i=0;i<p.count;i++)if(p.getZ(i)>.128)groups[p.getX(i)>0?0:1].push(i);
assert.deepEqual(groups.map(s=>s.length),[24,24]);
const report={samples:[],probes:0,hairHits:0,bothVisible:0};
for(const t of [45,46,48,48.896,50,53,55,57,59,61,64,78,87]){
 view.present(t);
 for(const n of [eye,hair,face]){n.computeBoundingBox();n.computeBoundingSphere();}
 let counts=groups.map(indices=>{
  const c={open:0,hair:0,skin:0};
  for(let i of indices){
   const p=eye.getVertexPosition(i,new T.Vector3()).applyMatrix4(eye.matrixWorld);
   const v=p.clone().sub(view.cam.position);
   r.set(view.cam.position,v.clone().normalize());r.near=view.cam.near;r.far=v.length();
   const first=r.intersectObjects([hair,face],false)[0];c[!first?'open':first.object===hair?'hair':'skin']++;
  }
  return c;
 });
 report.probes+=48;report.hairHits+=counts.reduce((s,c)=>s+c.hair,0);
 report.bothVisible+=Number(counts.every(c=>c.open>=5));report.samples.push([t,counts]);
}
const rows=Object.entries(j('art/catalog.json').shots);
assert.deepEqual(rows.filter(([,row])=>row.cast?.some(a=>a.model.endsWith('/actor07_e08_take.glb')))
 .map(([id])=>id).sort(),['E08.T01.K','E08.T01.M','E08.T01.R','E08.T01.V']);
console.log(JSON.stringify(report));
if(!old){assert.equal(report.hairHits,0);assert(report.bothVisible>=12);}
