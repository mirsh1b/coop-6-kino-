/** Real skinned vertices, actual baked role tracks, camera and environment GLB.
 * Run: node tools/art_units/test_e07_training_room.mjs .
 * Purely numerical, fast diagnostics. Not cinematic or two-PC certification.
 */
import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
const root=path.resolve(process.argv[2]||'.');
const src=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8').replace("j('art/units/E05.json')","j('art/units/E07.json')");
const H=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64')),T=H.T,round=x=>Number(x.toFixed(5));
const results={};const mat=(o)=>o.material.name;
for(const [id,side,lo,hi,z0,z1] of [['E07.S01.P15',1,-2.37,3.55,1.08,2.64],['E07.S01.P16',-1,0,3.83,1.005,2.52]]){
 const h=await H.setup(id),a=h.actors.vera,folder=h.obj('lesson_sealed_folder'),skin=[];
 a.mesh.traverse(m=>{
  if(!m.isSkinnedMesh||!/skin$/i.test(mat(m)))return;
  const ix=m.geometry.attributes.skinIndex,wt=m.geometry.attributes.skinWeight,ids=[];
  for(let i=0;i<ix.count;i++){
   let w=0;for(let j=0;j<4;j++)if(/^(hand|thumb|pinky|index|middle|ring).*_r$/.test(m.skeleton.bones[ix.getComponent(i,j)]?.name||''))w+=wt.getComponent(i,j);
   if(w>.80)ids.push(i);
  }
  if(ids.length)skin.push([m,ids]);
 });
 assert(skin.reduce((sum,z)=>sum+z[1].length,0)>1500,'skin must be measured, not just palm locator');
 const v=new T.Vector3(),p=new T.Vector3(),ray=new T.Raycaster(),meshes=[];h.sc.traverse(o=>{if(o.isMesh&&mat(o)!=='clear_glass')meshes.push(o)});
 // Fixed grid through the physical panes using each ACTUAL lens, not a stand-in
 // render. Ignore actors here; this measures architecture/background only.
 const exterior={},sampleTimes=[.55,3.85,6.70,9.25,10.8];let front=0,deep=0,empty=0,maxDepth=0;
 for(const t of sampleTimes){
  h.present(t);
  for(let i=0;i<32;i++)for(let j=0;j<20;j++){
   ray.setFromCamera({x:(i+.5)/16-1,y:(j+.5)/10-1},h.cam);
   const at=(side*4.051-ray.ray.origin.x)/ray.ray.direction.x;if(!(at>0))continue;
   ray.ray.at(at,v);if(-v.z<lo||-v.z>hi||v.y<z0||v.y>z1)continue;
   const hit=ray.intersectObjects(meshes,false)[0];if(!hit){empty++;continue;}
   if(hit.distance<at+.20){front++;continue;}
   const name=mat(hit.object);exterior[name]=(exterior[name]||0)+1;deep++;maxDepth=Math.max(maxDepth,hit.distance-at);
  }
 }
 assert(deep>85&&maxDepth>(id.endsWith('15')?9:2),'missing physical multi-plane side view '+id);
 assert(Object.keys(exterior).length>=6,'new area is just a flat image');
 let all=0,minTable=1,minCover=1,minPages=1,holdMin=1,holdMax=-1,hitFrames=0;
 // Including the approach, touch, final stationary contact and exact end.
 // Analytic surfaces in contemporaneous object-local coordinates with the
 // authored offset of the paper within its cover (not a bounding sphere).
 const details=[],intrusions=[];
 for(let frame=0;frame<=456;frame++){
  const t=7.20+frame/120;h.present(t);let held=1,minAny=1;
  for(const [m,ids] of skin){
   m.skeleton.update();for(const id of ids){
    m.getVertexPosition(id,v).applyMatrix4(m.matrixWorld);all++;
    if(Math.abs(v.x-1.14)<=.805&&Math.abs(-v.z-1.62)<=.310){minTable=Math.min(minTable,v.y-.9455);minAny=Math.min(minAny,v.y-.9455);}
    p.copy(v);folder.worldToLocal(p);
    if(Math.abs(p.x)<=.150&&Math.abs(-p.z)<=.105){minCover=Math.min(minCover,p.y-.014);minAny=Math.min(minAny,p.y-.014);held=Math.min(held,p.y-.014);}
    if(Math.abs(p.x)<=.1425&&Math.abs(-p.z-.012)<=.090){minPages=Math.min(minPages,p.y-.0215);minAny=Math.min(minAny,p.y-.0215);held=Math.min(held,p.y-.0215);}
   }
  }
  if(minAny<-.0002){hitFrames++;intrusions.push([round(t),round(minAny)])}
  if(t>=9.05){holdMin=Math.min(holdMin,held);holdMax=Math.max(holdMax,held);}
  if(frame%12===0)details.push([round(t),round(minAny),round(held)]);
 }
 results[id]={grid:{deep,frame:front,unhit:empty,maxDepthM:round(maxDepth),hits:exterior},hand:{sampledFrames:457,skinProbes:all,minTableM:round(minTable),minCoverM:round(minCover),minSheetM:round(minPages),holdRangeM:[round(holdMin),round(holdMax)],penetratingFrames:hitFrames,intrusions},details};
}
console.log(JSON.stringify(results));
for(const [id,r] of Object.entries(results)){assert(r.hand.penetratingFrames===0,'skin passed through object in '+id);assert(r.hand.holdRangeM[0]>=-.0002&&r.hand.holdRangeM[1]<.006,'held fingertips disconnected from notebook');}
