// Bake the real collar and shoulder frame through a posed body tilt. The final
// raw file stays plain keyframes; the client needs no diagnostic logic.
import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';
const root=path.resolve(process.argv[2]),dest=path.resolve(process.argv[3]),basis=process.argv[4],rel=path.relative(root,dest);
assert(rel.startsWith('assets/visual/clips/e08_t01_m_3')&&!rel.includes('..'));
const src=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8').replace("const row=j('art/units/E05.json').shots[sid],sc=","const base=j('art/catalog.json').shots[sid];const row={...base,...base.performances."+basis+",clip:"+JSON.stringify(rel)+"},sc=");
const {setup,world,round,T}=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64')),h=await setup('E08.T01.M'),raw=h.raw,a=h.actors.timur;
const cap=(x)=>Math.max(0,Math.min(x,1)),smooth=x=>x*x*(3-2*x);
for(const t of [98.6,104.05])if(!raw.camera.some(q=>q[0]===t)){
 const i=raw.camera.findIndex(q=>q[0]>t),a=raw.camera[i-1],b=raw.camera[i],w=(t-a[0])/(b[0]-a[0]);
 raw.camera.splice(i,0,[t,...a.slice(1).map((v,k)=>+(v+(b[k+1]-v)*w).toFixed(6))]);}
for(const row of raw.camera){
 const t=row[0];if(t<=98.6)continue;if(t>=104.05)for(let k=4;k<row.length;k++)row[k]=raw.camera.at(-1)[k];h.present(t);
 const neck=world(a.bones.neck_01),left=world(a.bones.upperarm_l),right=world(a.bones.upperarm_r),up=world(a.bones.head).sub(world(a.bones.spine_03)).normalize(),across=left.sub(right).normalize();
 const front=new T.Vector3().crossVectors(across,up).normalize();
 // Align the direction with the public chest orientation before it rolls. A
 // small outward side pad keeps the lens outside the collar and cheek geometry.
 const mount=neck.clone().addScaledVector(up,-.070).addScaledVector(front,.203).addScaledVector(across,-.119);
 const w=smooth(cap((t-98.6)/1.82));row[1]=+(row[1]*(1-w)+mount.x*w).toFixed(6);row[2]=+(row[2]*(1-w)-mount.z*w).toFixed(6);row[3]=+(row[3]*(1-w)+mount.y*w).toFixed(6);
}
fs.writeFileSync(dest,JSON.stringify(raw)+'\n');
