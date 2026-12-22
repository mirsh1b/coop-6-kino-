// Opposing deformed pads vs the actual curved brim, separately from the crown.
// Use --check for the contact/continuity regression; not proof of A/V quality.
import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';
const root=path.resolve(process.argv[2]||'.'),read=p=>JSON.parse(fs.readFileSync(path.join(root,p),'utf8'));
const row=read('art/units/E10.json').shots,raw=['P05','P06'].map(n=>read(row['E10.S03.'+n].clip));
assert.deepEqual(raw[0].actors.major,raw[1].actors.major,'two optics must see the same performed removal');assert.deepEqual(raw[0].props.call_officer_cap,raw[1].props.call_officer_cap);
let src=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8').replace("j('art/units/E05.json').shots[sid]","j('art/units/E10.json').shots[sid]").replace("?'everyday':'trainee'","?'everyday':'elite'").replace("t,t,'measured','base'","t,t+13,'measured','base'");
const {T,setup}=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64')),h=await setup('E10.S03.P06'),actor=h.actors.major,cap=h.obj('call_officer_cap'),vec=()=>new T.Vector3(),fingers={};
actor.mesh.traverseVisible(m=>{if(!m.isSkinnedMesh)return;const at=m.geometry.attributes;
 for(let i=0;i<at.position.count;i++){let max=0,k='';for(let j=0;j<4;j++){const wt=at.skinWeight.getComponent(i,j);if(wt>max){max=wt;k=m.skeleton.bones[at.skinIndex.getComponent(i,j)].name;}}
 if(max>.68&&(k==='thumb_03_r'||k==='index_03_r'))(fingers[k]??=[]).push([m,i]);}});
h.present(5.9);h.scene.updateMatrixWorld(true);const inv=new T.Matrix4().copy(cap.matrixWorld).invert(),brim=[];
cap.traverse(m=>{if(!m.isMesh)return;const pos=m.geometry.attributes.position,idx=m.geometry.index,pts=[];
 for(let i=0;i<pos.count;i++)pts.push(vec().fromBufferAttribute(pos,i).applyMatrix4(m.matrixWorld).applyMatrix4(inv));
 for(let i=0,n=idx?.count||pos.count;i+2<n;i+=3){const tr=new T.Triangle(...[0,1,2].map(j=>pts[idx?idx.getX(i+j):i+j])),p=tr.getMidpoint(vec()),ny=Math.abs(tr.getNormal(vec()).y);
  if(p.z>.04&&Math.hypot(p.x,p.z)>.112&&p.y<.036&&ny>.85){let a=tr.a,b=tr.b,c=tr.c,ux=b.x-a.x,uz=b.z-a.z,vx=c.x-a.x,vz=c.z-a.z,det=ux*vz-uz*vx;
   if(Math.abs(det)>1e-10)brim.push({tr,a,ux,uz,vx,vz,by:b.y-a.y,cy:c.y-a.y,ny,det});}}});
assert.equal(brim.length,36,'measure authored bill, not sides of the crown');assert.ok(fingers.thumb_03_r?.length&&fingers.index_03_r?.length);
const requested=Number(process.argv.find(q=>q.startsWith('--step='))?.slice(7)||.0125);assert.ok(requested>0&&requested<=.1,'0 < step <= .1');
const intervals=Math.ceil(3.4/requested),dt=3.4/intervals,probe=vec(),near=vec(),last={},speed={},worst={};
for(let i=0;i<=intervals;i++){const t=5.9+dt*i;h.present(t);h.scene.updateMatrixWorld(true);inv.copy(cap.matrixWorld).invert();
 for(const n of ['lowerarm_r','hand_r','index_03_r']){const world=actor.bones[n].getWorldPosition(vec()),local=world.clone().applyMatrix4(inv);speed[n]??={worldMps:0,capMps:0};
  if(last[n]){speed[n].worldMps=Math.max(speed[n].worldMps,world.distanceTo(last[n].world)/dt);speed[n].capMps=Math.max(speed[n].capMps,local.distanceTo(last[n].local)/dt);}last[n]={world,local};}
 for(const [finger,sign]of [['thumb_03_r',1],['index_03_r',-1]]){
  let nearest=Infinity,back=0;
  for(const [m,id]of fingers[finger]){m.getVertexPosition(id,probe).applyMatrix4(m.matrixWorld).applyMatrix4(inv);
   for(const {tr,a,ux,uz,vx,vz,by,cy,ny,det}of brim){
    tr.closestPointToPoint(probe,near);nearest=Math.min(nearest,probe.distanceTo(near)*1000);
    const dx=probe.x-a.x,dz=probe.z-a.z,u=(dx*vz-dz*vx)/det,v=(ux*dz-uz*dx)/det;
    if(u>=0&&v>=0&&u+v<=1)back=Math.max(back,-sign*(probe.y-a.y-u*by-v*cy)*ny*1000);}}
  const rec=worst[finger]??={maxGapMm:0,maxBacksideMm:0,within2Mm:0,total:0};rec.total++;if(nearest<=2)rec.within2Mm++;
  if(nearest>rec.maxGapMm){rec.maxGapMm=nearest;rec.gapAtSceneSeconds=+(13+t).toFixed(4);}if(back>rec.maxBacksideMm){rec.maxBacksideMm=back;rec.backAtSceneSeconds=+(13+t).toFixed(4);}
 }}
console.log(JSON.stringify({frames:intervals+1,brimTriangles:brim.length,scope:'shared body track P05/P06; two opposing pads, actual surface. Not an image or listening review.',worst,speed}));
if(process.argv.includes('--check')){assert.ok(dt<=.013,'regression requires at least 76.9 Hz');for(const r of Object.values(worst))assert.ok(r.maxGapMm<4.2&&r.maxBacksideMm<4.2,'opposing-pad envelope');
 assert.ok(speed.lowerarm_r.worldMps<1.8&&speed.hand_r.capMps<.45,'no isolated landmark jumps during carriage');}
