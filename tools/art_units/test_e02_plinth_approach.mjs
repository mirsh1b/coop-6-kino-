/** Physical solid against actual lower-body skin; no renderer or audio needed. */
import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';
const root=path.resolve(process.argv[2]||'.'),old=process.argv[3]&&path.resolve(process.argv[3]);
const src=fs.readFileSync(root+'/tools/art_units/e05_transfer_metric_helpers.mjs','utf8').replace("j('art/units/E05.json').shots[sid]",'sid');
const H=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64')),T=H.T,cat={...H.j('art/catalog.json').shots,...H.j('art/units/E02.json').shots};
const summary=[];
for(const n of [5,6]){const conf=cat['E02.S02.P0'+n],s=await H.setup(conf),a=s.actors.asya,prev=old&&await H.setup({...conf,clip:path.relative(root,path.join(old,path.basename(conf.clip)))}),mesh=[];
 const v=new T.Vector3(),visible=o=>{for(let p=o;p;p=p.parent)if(!p.visible)return false;return true};
 a.mesh.traverse(o=>{if(!o.isSkinnedMesh||!visible(o))return;let idx=o.geometry.attributes.skinIndex,w=o.geometry.attributes.skinWeight;
  for(let i=0;i<idx.count;i++)for(let j=0;j<4;j++){if(w.getComponent(i,j)<.5)continue;const name=o.skeleton.bones[idx.getComponent(i,j)].name;
   if(/^(calf|thigh|foot|pelvis|spine)/.test(name))mesh.push([o.name,i]);break;}});
 // Body and cap. The stone cap shares a primitive with several lower mortar seams;
 // bound only its upper eight corners, not their combined extents.
 const slab=s.obj('street_plinth_2'),body=s.obj('street_plinth_1');s.present(0);
 function box(o,upper){const g=o.geometry.attributes.position,bb=new T.Box3();for(let i=0;i<g.count;i++){o.localToWorld(v.fromBufferAttribute(g,i));if(!upper||v.y>.475)bb.expandByPoint(v);}return bb;}
 const boxes=[box(body,false),box(slab,true)];assert(Math.abs(boxes[1].min.y-.4775)<1e-5);const vals=[];
 for(const h of [s,prev].filter(Boolean)){const hero=h.actors.asya,markers=mesh.map(([name,j])=>[hero.mesh.getObjectByName(name),j]);const st={frames:0,colliding:0,buriedVertices:0,deepestMm:0,maxFootStepMm:0,maxWristStepMm:0};let last=null;
  for(let f=0;f<=240;f++){const t=f/60;h.present(t);for(const q of new Set(markers.map(k=>k[0])))q.skeleton.update();let count=0;
   for(const[o,i]of markers){o.localToWorld(o.getVertexPosition(i,v));for(const b of boxes){const d=Math.min(v.x-b.min.x,b.max.x-v.x,v.y-b.min.y,b.max.y-v.y,v.z-b.min.z,b.max.z-v.z);if(d>1e-6){count++;st.deepestMm=Math.max(1000*d,st.deepestMm);}}}
   const points=['foot_l','foot_r','hand_l','hand_r'].map(k=>H.world(hero.bones[k]));
   if(last)for(let i=0;i<4;i++){const field=i<2?'maxFootStepMm':'maxWristStepMm';st[field]=Math.max(st[field],last[i].distanceTo(points[i])*1000);}last=points;
   st.frames++;st.buriedVertices+=count;st.colliding+=Number(count>0);
  }vals.push(st);
 }
 assert.equal(vals[0].colliding,0);assert.ok(vals[0].maxFootStepMm<100&&vals[0].maxWristStepMm<100);
 if(prev){const a0=s.raw.actors.asya,b0=prev.raw.actors.asya;
  const cp=structuredClone(s.raw);cp.actors.asya.root=b0.root;cp.actors.asya.feet=b0.feet;assert.deepEqual(cp,prev.raw,'no altered contacts, cast, other limbs, time, prop or camera');
  assert.deepEqual(a0.root.slice(2),b0.root.slice(2));
  for (const foot of ['l','r']){const c=a0.feet[foot],b=b0.feet[foot];assert.deepEqual(c.map(q=>[q[0],q[3]]),b.map(q=>[q[0],q[3]]));for(let i=1;i<c.length;i++){
    if(b[i][1]===b[i-1][1]&&b[i][2]===b[i-1][2])assert.deepEqual(c[i].slice(1),c[i-1].slice(1),'planted foot stays still');
    if(c[i][0]>=3.466667)assert.deepEqual(c[i],b[i]);}}
  assert.ok(vals[1].colliding>45&&vals[1].deepestMm>35);
 }summary.push({n,points:mesh.length,after:vals[0],before:vals[1]});}
console.log(JSON.stringify(summary));
