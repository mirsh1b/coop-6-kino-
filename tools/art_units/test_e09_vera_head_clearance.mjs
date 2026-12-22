/** Check actual sightlines and updated skinned bounds on the legal H1 and crowded casts. */
import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';
const root=path.resolve(process.argv[2]||'.'),before=process.argv[3]&&path.resolve(process.argv[3]),Hsrc=fs.readFileSync(root+'/tools/art_units/e05_transfer_metric_helpers.mjs','utf8').replace("j('art/units/E05.json').shots[sid]",'sid').replace("'everyday':'trainee'","'everyday':person.role==='vera'?'elite':'trainee'");
const H=await import('data:text/javascript;base64,'+Buffer.from(Hsrc).toString('base64')),T=H.T,raw=H.j('art/units/E09.json').shots['E09.S06.P06'];const all=[];
for(const full of [false,true]){const spec={...raw,cast:raw.cast.filter(k=>full||!['denis','marina','gleb'].includes(k.role))};const h=await H.setup(spec),wr=h.actors.care_worker;
 const clips=[[h.c,h.raw]];if(before){const baseline=JSON.parse(fs.readFileSync(before));assert.deepEqual({...baseline,camera:h.raw.camera},h.raw);for(let i=0;i<h.raw.camera.length;i++){assert.deepEqual(h.raw.camera[i].slice(4,7),baseline.camera[i].slice(4,7));if(i<4||i===9)assert.deepEqual(h.raw.camera[i],baseline.camera[i]);}clips.push([H.readClip(baseline,H.curve),baseline]);}
 const res=clips.map(()=>({frames:0,subjectHidden:0,headBlock:0,foreignHeadBlock:0,subjectOffscreen:0,minHeadDist:9,pouchClear:0,objects:{}}));
 for(let f=0;f<=52;f++){const t=5.05+f/12;h.present(t);
  for(const a of Object.values(h.actors))a.mesh.traverse(o=>{if(o.isSkinnedMesh&&o.visible){o.skeleton.update();o.computeBoundingSphere();if(o.boundingBox)o.computeBoundingBox();}});
  const target=H.world(wr.bones.head),pp=new T.Box3().setFromObject(h.obj('record_pouch')).getCenter(new T.Vector3());
  for(let i=0;i<clips.length;i++){const c=clips[i][0],r=res[i];H.frameCamera(h.cam,c,t,T,H.B);h.cam.updateMatrixWorld(true);
   for(const a of Object.values(h.actors))r.minHeadDist=Math.min(r.minHeadDist,H.world(a.bones.head).add(H.B(0,0,.065)).distanceTo(h.cam.position));
   const q=target.clone().project(h.cam),v=pp.clone().project(h.cam);if(Math.abs(q.x)>.92||Math.abs(q.y)>.96||q.z<0||q.z>1)r.subjectOffscreen++;
   let hidden=0;for(const z of [.015,.075,.135]){const hit=h.hit(target.clone().add(H.B(0,0,z)),wr.group,true);if(hit){hidden++;r.objects[hit]=(r.objects[hit]||0)+1;
    if(/actor12_(face|hair|eyebrows)/.test(hit))r.headBlock++;else r.foreignHeadBlock++;}}
   r.subjectHidden+=Number(hidden===3);
   if(Math.abs(v.x)<.95&&Math.abs(v.y)<.96&&!h.hit(pp,h.obj('record_pouch'),true))r.pouchClear++;r.frames++;
  }}
 all.push({full,res});console.log(JSON.stringify({full,res}));{assert.equal(res[0].headBlock,0);assert.equal(res[0].subjectHidden,0);assert.equal(res[0].subjectOffscreen,0);assert.equal(res[0].foreignHeadBlock,0);assert.ok(res[0].minHeadDist>.45&&res[0].pouchClear===res[0].frames);if(before)assert.ok(res[1].headBlock>30&&res[1].minHeadDist<.18);}
}
