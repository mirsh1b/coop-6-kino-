// Witness-based correction: check the facial landmarks of BOTH real skinned
// meshes against the other performer's rendered outfit/body in the fixed
// opening lens. These rays do not judge audio, motion quality or eye acting.
import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';
const root=path.resolve(process.argv[2]||'.'),check=process.argv.includes('--report-only');
let s=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8')
 .replace("j('art/units/E05.json').shots[sid]","j('art/catalog.json').shots[sid]")
 .replace("?'everyday':'trainee'","?'everyday':'elite'").replace("t,t,'measured','base'","t,t,row.setup,'MB'");
const has=fs.readFileSync(path.join(root,'assets/visual/stage.mjs'),'utf8').includes('function refineReturnSheet(');
if(has) s=s.replace('export {curve,footing,still,actorFrom,perform,dressVisible,B};','export {curve,footing,still,actorFrom,perform,dressVisible,B,refineReturnSheet};')
 .replace('B,attachDressing}','B,attachDressing,refineReturnSheet}')
 .replace('applyProps(ctx,c,t,T,B);frameCamera','applyProps(ctx,c,t,T,B);for(const g of c.props.get("sheet").edgePinch||[])refineReturnSheet(actors[g.actor],ctx.n.sheet.o,g.hand,g.x,t);frameCamera');
const {setup,T}=await import('data:text/javascript;base64,'+Buffer.from(s).toString('base64'));const plan=process.argv.find(arg=>arg.startsWith('--plan='))?.slice(7)||'MB';
assert(['MB','VD','DC','HDA'].includes(plan));const h=await setup('E10.PR.'+plan),leaf=h.obj('sheet'),sheet=leaf.children[0];
sheet.geometry.computeBoundingBox();const {min,max}=sheet.geometry.boundingBox;

const v=new T.Vector3(),ray=new T.Raycaster(),probes={},meshes={};
for(const [id,a] of Object.entries(h.actors)){let tag=id==='denis'?'actor01':'actor02';const skin=a.mesh.getObjectByName(tag+'_face'),eyes=a.mesh.getObjectByName(tag+'_eyes').geometry.attributes.position,pos=skin.geometry.attributes.position,nrm=skin.geometry.attributes.normal,ep=new T.Vector3();for(let i=0;i<eyes.count;i++)ep.add(v.fromBufferAttribute(eyes,i));ep.multiplyScalar(1/eyes.count);
 const desire=[[-.030,.002,.013],[.030,.002,.013],[-.046,-.030,.009],[.046,-.030,.009],[0,-.038,.029],[0,-.057,.015],[0,.046,.006]];
 const sites=desire.map(([x,y,z])=>{let best=1e9,idx=-1;for(let i=0;i<pos.count;i++){if(nrm.getZ(i)<.6)continue;let d=v.fromBufferAttribute(pos,i).sub(ep);if(d.z<-.024)continue;let f=(d.x-x)**2+(d.y-y)**2+.35*(d.z-z)**2;if(f<best){best=f;idx=i;}}return idx;});probes[id]=[skin,sites];meshes[id]=[];a.mesh.traverseVisible(o=>{if(o.isMesh&&o.material?.opacity>=.65)meshes[id].push(o);});}
let by={denis:0,vera:0},badFrames=0,all=[];const L=Array.from({length:55},(_,i)=>5.6+i*.1);for(const t of L){
 h.present(t);for(const ms of Object.values(meshes))for(const m of ms)if(m.isSkinnedMesh){m.skeleton.update();m.computeBoundingSphere();}
 let rec={};for(const [id,[m,sites]]of Object.entries(probes)){const other=id==='denis'?'vera':'denis',count=[];for(const i of sites){let p=m.getVertexPosition(i,new T.Vector3()).applyMatrix4(m.matrixWorld),dir=p.clone().sub(h.cam.position);ray.set(h.cam.position,dir.clone().normalize());ray.near=.045;ray.far=dir.length()-.001;const hit=ray.intersectObjects(meshes[other],false)[0];if(hit)count.push(hit.object.name);}rec[id]=count.length;by[id]+=count.length;}if(rec.vera||rec.denis)badFrames++;all.push([+(t.toFixed(2)),rec.denis,rec.vera]);}
console.log(JSON.stringify({by,badFrames,total:L.length,sites:7}));if(!check){assert.equal(badFrames,0,'partner obscures speaking/listening face');assert(L.length===55);}
