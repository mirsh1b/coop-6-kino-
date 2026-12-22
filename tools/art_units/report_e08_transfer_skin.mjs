// Test the real, posed garment and skin against the actual 241×173×5 mm page.
// This is an offline contact report. It neither certifies what the player saw nor listens to audio.
import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
const root=path.resolve(process.argv[2]||'.'),step=Number(process.argv[3]||.25);
const branch=process.argv[4]||'Nsafe_Tpre';assert(['Nsafe_Tpre','Nwound_Tpre'].includes(branch));
assert(step>=.025&&step<=.5);
const source=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8')
 .replace("const row=j('art/units/E05.json').shots[sid],sc=",`const base=j('art/catalog.json').shots[sid],row={...base,...base.performances[${JSON.stringify(branch)}]},sc=`);
const H=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
const {T}=H,h=await H.setup('E08.T01.V'),leaf=h.obj('night_nina_page');
leaf.geometry.computeBoundingBox();const box=leaf.geometry.boundingBox;
const size=box.getSize(new T.Vector3());assert(size.distanceTo(new T.Vector3(.241,.005,.173))<.00001);
let meshes=[];
function strongest(mesh,i){
 const a=mesh.geometry.attributes;let best=-1,name='';
 for(let k=0;k<4;k++){const w=a.skinWeight.getComponent(i,k);if(w>best){best=w;name=mesh.skeleton.bones[a.skinIndex.getComponent(i,k)].name;}}
 return name;
}
for(const role of ['nina','adultb'])h.actors[role].mesh.traverse(o=>{
 if(!o.isSkinnedMesh||!o.visible||!/(skin|casualsuit|sportsuit|underlayer)/i.test(o.material.name))return;
 let upper=new Set(),faces=[];const a=o.geometry,idx=a.index.array;
 const label=Array.from({length:a.attributes.position.count},(_,i)=>strongest(o,i));
 for(let n=0;n<idx.length;n+=3){
  const tri=[idx[n],idx[n+1],idx[n+2]];
  if(!tri.some(i=>/spine|clavicle|upperarm|lowerarm|hand_|thumb|index_|middle|ring_|pinky|neck|pelvis/i.test(label[i])))continue;
  tri.forEach(i=>upper.add(i));faces.push(tri);
 }
 meshes.push({role,o,label,indices:[...upper],faces});
});
const tri=new T.Triangle(),rows=[];
for(const t of [...new Set([57.90,...Array.from({length:Math.floor(14/step)+1},(_,i)=>+(51+i*step).toFixed(6))])].sort((a,b)=>a-b)){
 h.present(t);leaf.updateMatrixWorld(true);const inv=leaf.matrixWorld.clone().invert();
 let hit={},grips={};
 for(const {role,o,label,indices,faces} of meshes){
  o.skeleton.update();let pos=[];const mat=o.material.name;
  for(const i of indices)pos[i]=o.getVertexPosition(i,new T.Vector3()).applyMatrix4(o.matrixWorld).applyMatrix4(inv);
  for(const f of faces){
   if(!box.intersectsTriangle(tri.set(pos[f[0]],pos[f[1]],pos[f[2]])))continue;
   const bone=f.map(i=>label[i]).sort()[1],key=role+'/'+mat+'/'+bone;hit[key]=(hit[key]||0)+1;
  }
  if(!/skin$/i.test(mat))continue;
  const a=h.actors[role],side=role==='nina'?'l':'r',el=H.world(a.bones['lowerarm_'+side]),wr=H.world(a.bones['hand_'+side]),kn=H.world(a.bones['middle_01_'+side]);
  const hand={wristFlexDeg:+(wr.clone().sub(el).angleTo(kn.clone().sub(wr))*180/Math.PI).toFixed(2)};
  for(const finger of ['thumb','index']){
   const pad=indices.filter(i=>label[i]===finger+'_03_'+side).map(i=>pos[i]);
   const above=finger==='thumb',over=pad.filter(p=>Math.abs(p.x)<size.x/2&&Math.abs(p.z)<size.z/2);
   hand[finger]={gapToSolidMm:+(1000*Math.min(...pad.map(p=>box.distanceToPoint(p)))).toFixed(2),
    overlappingPadVertices:over.length,
    signedSideClearMm:over.length?+(1000*Math.min(...over.map(p=>above?p.y-size.y/2:-size.y/2-p.y))).toFixed(2):null};
  }
  grips[role]=hand;
 }
 const points=[[-.1205,-.0865],[-.1205,.0865],[.1205,.0865],[.1205,-.0865]].map(([x,z])=>new T.Vector3(x,0,z).applyMatrix4(leaf.matrixWorld).project(h.cam)).map(q=>[(q.x+1)*480,(1-q.y)*270]);
 const area=Math.abs(points.reduce((sum,[x,y],i)=>{const [u,v]=points[(i+1)%4];return sum+x*v-u*y;},0))/2;
 rows.push({takeSec:t,projectedPagePx2:Math.round(area),contacts:hit,grips});
}
console.log(JSON.stringify({version:1,physicalPageMm:[241,173,5],sampleStepS:step,branch,rows,view:'V at 960×540; geometry only'}));
