// Physical continuity of the reached alternate take: actual posed bones and simple props.
import assert from 'node:assert/strict';import fs from 'node:fs';import path from 'node:path';
const root=path.resolve(process.argv[2]||'.'),src=path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs');
const source=fs.readFileSync(src,'utf8').replace("const row=j('art/units/E05.json').shots[sid],sc=","const base=j('art/catalog.json').shots[sid];const row={...base,...base.performances.Nloss_Tpre},sc=");
const {setup,world,palm,round,j,bl}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));

const {T}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
const report={mount:{},rays:[],count:0,ownClothRays:0};
for(const [ch,holder] of [['M','timur'],['R','asya'],['K','denis'],['V','vera']]){
 const h=await setup('E08.T01.'+ch),dist=[];
 for(let i=0;i<=180;i++){
  const t=45+i*.25;h.present(t);
  const a=world(h.actors[holder].group),c=h.cam.position;
  dist.push(Math.hypot(a.x-c.x,a.z-c.z));report.count++;
  if(ch==='M'&&[53.75,54.25,55.25,56.5].includes(t)){
   const n=h.actors.nina,head=world(n.bones.head),point=head.clone().project(h.cam),hit=h.hit(head,n.group,true);
   report.rays.push([t,point.x,point.y,hit||null,point.z>-1&&point.z<1]);
  }
 }
 if(ch==='V'){
  const ray=new T.Raycaster(),garments=h.actors.vera.group;
  for(const t of [52.54,53.35,53.84,54.09,54.8,55.25,56.5,58.4]){
   h.present(t);h.scene.updateMatrixWorld(true);const meshes=[];
   garments.traverseVisible(o=>{if(o.isMesh){if(o.isSkinnedMesh){o.skeleton.update();o.computeBoundingSphere()}meshes.push(o)}});
   for(const x of [-.75,0,.75])for(const y of [-.65,0,.65]){
    ray.setFromCamera(new T.Vector2(x,y),h.cam);ray.near=h.cam.near;ray.far=.22;
    const hit=ray.intersectObjects(meshes,false).find(q=>!(q.object.material?.transparent&&q.object.material?.opacity<.65));
    assert.ok(!hit,'camera view enters own clothing at '+t);report.ownClothRays++;
   }
  }
 }
 report.mount[ch]=[Math.min(...dist),Math.max(...dist)];
 assert.ok(Math.min(...dist)>.21&&Math.max(...dist)<.32,ch+' camera detached from assigned original owner');
}
console.log(JSON.stringify(report));
assert.ok(report.rays.filter(r=>!r[3]&&r[4]&&Math.abs(r[1])<.9&&Math.abs(r[2])<.93).length>=3,'public response is obscured from the west observation camera');
