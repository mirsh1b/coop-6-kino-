/** Real skinned cuff vs the independently posed sewn shell. Offline geometry only. */
import fs from 'node:fs';
import {T,read,readClip,block,curve,footing,still,actorFrom,perform,decode}
 from '../../tests/client/authoring/posed_court.mjs';
const actorFile='assets/visual/actor01.glb',propFile='assets/visual/e08_threshold_r1.glb';
const scene=new T.Scene(),actor=actorFrom(await decode(actorFile),'denis',new T.Texture());
scene.add(actor.group);
const sectionHeights=[130,135,138,141,144,147,150,153,156,159,162,165,168,171,174,177];
const garmentSamples=[135.6,137.5,139.5,142,145,148,151,154,157,160,163,166,169,172];
const isProfile=process.argv.includes('--profile');
// Centred validation rays are independent of mesh vertices and profile samples.
// A tiny angular offset avoids coincident triangle edges at a cardinal axis.
const angles=Array.from({length:isProfile?36:72},(_,k)=>(isProfile?k*10:k*5+.013)*Math.PI/180);
const takes=[
 ['threshold_p01',[9.4,10.2,11.3,12.5,13.8,15.2,17,18.3,20]],
 ['exit_wrap_r1p07',[0,1.3,2.4,3.8,5.1,6.4,7.6,8.5,10]]
];
function eachTriangle(o,toLocal){
 const g=o.geometry,ps=g.attributes.position,skin=g.attributes.skinIndex,weights=g.attributes.skinWeight;
 const vertices=[],w=[];
 for(let i=0;i<ps.count;i++){
  vertices[i]=toLocal(o.localToWorld(o.getVertexPosition(i,new T.Vector3())));
  if(!skin)continue;let sum=0;
  for(let k=0;k<4;k++)if(['lowerarm_r','hand_r'].includes(o.skeleton.bones[skin.getComponent(i,k)]?.name))sum+=weights.getComponent(i,k);
  w[i]=sum;
 }
 const buf=[],idx=g.index;
 for(let i=0;i<(idx?idx.count:ps.count);i+=3){
  const ids=[i,i+1,i+2].map(n=>idx?idx.getX(n):n);
  if(skin&&Math.max(...ids.map(n=>w[n]))<.65)continue;
  const tri=ids.map(n=>vertices[n]);
  if(tri.some(v=>!Number.isFinite(v.x))||tri.every(v=>v.y<.12)||tri.every(v=>v.y>.25))continue;
  buf.push(tri);
 }
 return buf;
}
function readShell(){
 return decode(propFile).then(source=>{
  const wrap=source.getObjectByName('thresh_wrap'),tris=[];source.updateMatrixWorld(true);
  wrap.traverse(o=>{if(o.isMesh)tris.push(...eachTriangle(o,p=>wrap.worldToLocal(p).add(new T.Vector3(0,.156,0))))});
  return tris;
 });
}
function liveOuter(){
 const bone=actor.bones.lowerarm_r,elbow=bone.getWorldPosition(new T.Vector3()),inv=bone.getWorldQuaternion(new T.Quaternion()).invert(),tris=[];
 for(const o of actor.uniforms.patrol.filter(o=>['Kit_patrol_Cuff_r','Kit_patrol_Jacket'].includes(o.name))){
  o.skeleton.update();tris.push(...eachTriangle(o,p=>p.sub(elbow).applyQuaternion(inv)));
 }
 return tris;
}
const ray=new T.Ray(),hit=new T.Vector3();
function sections(tris,heights){
 return heights.map(mm=>{
  const y=mm/1000,near=tris.filter(row=>!(row.every(p=>p.y<y)||row.every(p=>p.y>y)));
  return angles.map(a=>{
   ray.set(new T.Vector3(0,y,0),new T.Vector3(Math.cos(a),0,Math.sin(a)));let value=NaN;
   for(const [p,q,r] of near)
    if(ray.intersectTriangle(p,q,r,false,hit)){let rad=Math.hypot(hit.x,hit.z)*1000;value=Number.isFinite(value)?Math.max(value,rad):rad;}
   return value;
  });
 });
}
const ys=isProfile?sectionHeights:garmentSamples;
const outer=[],residual=[],shell=isProfile?[]:sections(await readShell(),ys);
for(const [id,times] of takes){
 const c=readClip(JSON.parse(read('assets/visual/clips/e08_'+id+'.json')),curve);
 for(const t of times){
  perform(actor,block(c,'denis',t,footing,still),{},t,t+(id.startsWith('exit')?20:0),'measured',null);scene.updateMatrixWorld(true);
  const stack=sections(liveOuter(),ys);outer.push(stack);
  if(!isProfile)for(let y=0;y<ys.length;y++)for(let k=0;k<angles.length;k++){
   const distance=shell[y][k]-stack[y][k];if(Number.isFinite(distance))residual.push([distance,id,t,ys[y],+(angles[k]*180/Math.PI).toFixed(3)]);else if(t===0)console.log('missing ray',ys[y],+(angles[k]*180/Math.PI).toFixed(3),shell[y][k],stack[y][k]);
  }
 }
}
if(isProfile){
 const radii=ys.map((y,j)=>angles.map((_,k)=>Math.max(...outer.map(row=>row[j][k]).filter(Number.isFinite))));
 const rows=radii.map((r,j)=>[ys[j],r.map((v,k)=>+(Math.max(v,.965*Math.max(r[(k+35)%36],r[(k+1)%36]))).toFixed(1))]);
 const data={schema:1,bone:'lowerarm_r',centerMm:156,axis:'bone +Y; radial X to +Z',sampledOuterMm:rows};
 fs.writeFileSync(new URL('./e08_r1_cuff_profile.json',import.meta.url),JSON.stringify(data)+'\n');
}else{
 residual.sort((a,b)=>a[0]-b[0]);const pct=f=>residual[Math.floor((residual.length-1)*f)][0];
 const stats={samples:residual.length,expected:18*angles.length*ys.length,min:residual[0],p05:pct(.05),median:pct(.5),p95:pct(.95),max:residual.at(-1),negative:residual.filter(x=>x[0]<0).length};
 console.log(JSON.stringify(stats));
 if(process.env.M4_SURFACE_GRID)for(const y of ys){const a=residual.filter(q=>q[3]===y).map(q=>q[0]);console.log(y,[a[0],a[Math.floor(a.length*.50)],a[Math.floor(a.length*.95)],a.at(-1)].map(f=>+f.toFixed(2)));}
 if(residual.length!==stats.expected||stats.min[0]<0||stats.max[0]>6||stats.median>3)process.exitCode=1;
}
