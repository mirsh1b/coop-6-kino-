// Native B branch gate: joinery aperture, textured floor, moving actors against both frames. Not A/V acceptance.
// node tools/art_units/test_e01_passage_b.mjs .
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
const root=path.resolve(process.argv[2]||'.');
const src=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8')
 .replace('perform,dressVisible,B};','perform,dressVisible,B,motion,cameraFor,paperAndProps};')
 .replace('dressVisible,B,attachDressing}','dressVisible,B,motion,cameraFor,paperAndProps,attachDressing}')+'\nexport {model};';
const h=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'));
const {T,B,model,actorFrom,perform,motion,cameraFor,attachDressing,paperAndProps}=h,vec=()=>new T.Vector3();
const sc=(await model('assets/visual/set01.glb')).clone(true),actors={},scene=new T.Scene();scene.add(sc);
attachDressing(sc,await model('assets/visual/p52_station_room_shell.glb'));
for(const [r,f] of [['denis','actor01'],['vera','actor02']]){const a=actorFrom(await model(`assets/visual/${f}.glb`),r,new T.Texture());h.dressVisible(a,'trainee');scene.add(a.group);actors[r]=a;}
const o=sc.getObjectByName('door'),n={door:{o,p:o.position.clone(),q:o.quaternion.clone()}},paper=new T.Group();scene.add(paper);
const d={set:'office',setup:'exit',shotId:'E01.S01.P05',shotDurationMs:10600,variant:'A'};
const w={actors,scenery:sc,n,paper},cam=new T.PerspectiveCamera(42,16/9,.045,110),ray=new T.Raycaster();

const rayLocal=new T.Raycaster(),rc=new T.Vector3(),v0=(x,y,z)=>new T.Vector3(x,y,z),roles=['denis','vera'];
const read=(t,k)=>{for(const r of roles)perform(actors[r],motion(r,'office','exit',t,t,k),{},t,t,'exit',k);
 paperAndProps(w,{...d,variant:k},t,t);scene.updateMatrixWorld(true);};
const opaque=o=>{for(let p=o;p;p=p.parent)if(!p.visible)return false;return o.isMesh && (!o.material?.transparent||o.material.opacity>=.68);};
function lightWindow(){let n=0,wall=0;for(let j=0;j<13;j++)for(let i=0;i<17;i++){
 const x=-.951+i*.0422,y=1.285+j*.0438,origin=o.localToWorld(v0(x,y,.4)),end=o.localToWorld(v0(x,y,-.4));
 rayLocal.set(origin,end.clone().sub(origin).normalize());rayLocal.near=.00001;rayLocal.far=.8;
 if(!rayLocal.intersectObject(o,true).some(a=>opaque(a.object))){n++;
 rayLocal.far=14;if(rayLocal.intersectObject(sc,true).some(a=>a.distance>.42&&opaque(a.object)))wall++;}
}return [n,wall];}
const cream=sc.getObjectByName('set_cream'),creamG=cream.geometry, floor=sc.getObjectByName('set_tile'),g=floor.geometry,m=floor.material;
read(0,'C');const before=lightWindow();read(0,'B');const after=lightWindow();
console.log('portal through/with background, from 221: before',before,'after',after);assert.equal(before[0],0);assert(after[0]>175&&after[1]>170);
const leaf=sc.getObjectByName('b_passage_leaf'),trim=sc.getObjectByName('b_passage_reveal');
assert(leaf.visible&&trim.visible);assert.equal(leaf.parent,o);assert.equal(sc.getObjectByName('b_wired_glass').material.opacity,.22);
const bFins=sc.getObjectByName('b_cast_columns');assert(bFins.isInstancedMesh&&bFins.count===38);assert.equal(sc.getObjectByName('b_cast_radiator').children.filter(n=>n.name==='b_header').length,2);
assert(cream.geometry!==creamG);const removedCreamTriangles=(creamG.index.count-cream.geometry.index.count)/3;assert.equal(removedCreamTriangles%19,0);assert(removedCreamTriangles>=19*12);
const origVeneer=o.children.find(x=>x.isMesh&&x.material.name==='veneer').material;assert.equal(sc.getObjectByName('b_lower_rail').material,origVeneer);
const bMap=floor.material.map,bG=floor.geometry,field=bMap.image;assert.equal(field.width,384);assert.equal(field.height,384);assert.notEqual(bG,g);assert.notEqual(floor.material,m);assert(floor.material.roughnessMap&&floor.material.bumpMap);
const uv=Array.from(bG.attributes.uv.array);assert(Math.max(...uv)-Math.min(...uv)>10);assert(Math.abs(sc.getObjectByName('b_threshold').position.y-.02)<1e-8);
let gap=0,nHold=0,rootMin=1e9,nFrames=0,inside=0,doorTouch=0;let skinChecks=0,trimChecks=0,camerasChecked=0;
const solid=sc.children.filter(q=>q.name==='b_passage_reveal')[0];const rails=solid.children.filter(m=>!m.name.includes('threshold'));const bbs=rails.map(m=>new T.Box3().setFromObject(m));const v=new T.Vector3();
for(let j=0;j<=212;j++){const t=j*.05;read(t,'B');nFrames++;
 const inv=o.matrixWorld.clone().invert();rootMin=Math.min(rootMin,actors.vera.group.position.distanceTo(actors.denis.group.position));
 if(t>=1.55&&t<=2.00001){const pp=h.palm(actors.vera,'l').applyMatrix4(inv),g=Math.hypot(Math.max(0,Math.abs(pp.x+1.07)-.075),Math.max(0,Math.abs(pp.y-.96)-.010),Math.max(0,Math.abs(pp.z-.078)-.030));gap=Math.max(gap,g);nHold++;}
 for(const r of roles){cameraFor(cam,w,{...d,role:r,variant:'B'},t,t);cam.updateMatrixWorld();assert(Number.isFinite(cam.matrixWorld.determinant()));camerasChecked++;
  const a=actors[r];a.mesh.traverseVisible(mesh=>{if(!mesh.isSkinnedMesh)return;for(let k=0;k<mesh.geometry.attributes.position.count;k+=j>=30&&j<=68?4:27){
   mesh.getVertexPosition(k,v).applyMatrix4(mesh.matrixWorld);skinChecks++;
   if(v.z< -3.50&&v.z>-3.80&&v.y>0.04){trimChecks++;if(bbs.some(b=>b.containsPoint(v)))inside++;}
   v.applyMatrix4(inv);if(v.x>-1.209&&v.x<-.012&&v.y>.03&&v.y<2.135&&Math.abs(v.z)<.033)doorTouch++;
  }});
 }
}console.log(JSON.stringify({removedCreamTriangles,nFrames,nHold,gap,rootMin,skinChecks,trimChecks,inside,doorTouch,camerasChecked}));assert(inside===0&&doorTouch===0);assert(gap<.006&&nHold===10&&rootMin>.9);
const baseUV=g.attributes.uv.array.slice();for(const k of ['A','C','D']){
 read(1.95,k);assert(!leaf.visible&&!trim.visible);assert.equal(floor.geometry,g);assert.equal(cream.geometry,creamG);assert.equal(floor.material,m);assert.equal(lightWindow()[0],0);
}read(0,'B');assert.equal(floor.geometry,bG);assert.equal(floor.material.map,bMap);assert.deepEqual(lightWindow(),after);assert.deepEqual(g.attributes.uv.array,baseUV);
w.serviceB.dispose();assert.equal(floor.geometry,g);assert.equal(sc.getObjectByName('b_passage_leaf'),undefined);
