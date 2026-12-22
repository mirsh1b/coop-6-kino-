// The before/after sees the real CPU skin and frameCamera matrices, not screen evidence.
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

const root=path.resolve(process.argv[2]||'.'), before=process.argv.includes('--before');
const helpers=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8')
 .replace("export async function setup(sid){","export async function setup(sid,flip,baseline){")
 .replace("const row=j('art/units/E05.json').shots[sid]",`const base=j('art/units/E09.json').shots[sid],
           row=flip?{...base,...base.insideVeraCut}:base`)
 .replace("const raw=j(row.clip);","const file=row.clip||row.performances.IV.clip;const raw=j(file);if(baseline)raw.camera=baseline(file);")
 .replace("'everyday':'trainee'","'everyday':['denis','vera'].includes(person.role)?'elite':undefined");
const {setup,T,world,round}=await import('data:text/javascript;base64,'+Buffer.from(helpers).toString('base64'));
const baseline=before?(file)=>JSON.parse(execFileSync('git',['show','a5652c1:'+file],{cwd:root,encoding:'utf8'})).camera:null;
const shots=[['01',false],['02',false],['03',false],['04',false],['09',false],['10',false],['09',true],['10',true]];
const results={};
for(const [n,flip] of shots){
 const {actors,cam,raw,present,hit}=await setup('E09.S05.P'+n,flip,baseline),pts=new Map();
 for(const [role,a] of Object.entries(actors)){
  const members=[];
  a.mesh.traverse(m=>{
   if(!m.isSkinnedMesh||!m.visible)return;
   const i=m.geometry.getAttribute('skinIndex'),w=m.geometry.getAttribute('skinWeight');
   if(!i||!w)return;
   const b=new Set(m.skeleton.bones.flatMap((bone,k)=>/^(head|neck_01)$/.test(bone.name)?[k]:[])), rows=[];
   for(let n=0;n<w.count;n++){
    let weight=0;
    for(let k=0;k<4;k++)if(b.has(i.getComponent(n,k)))weight+=w.getComponent(n,k);
    if(weight>.5)rows.push(n);
   }
   if(rows.length)members.push([m,rows]);
  });
  assert(members.length>0,role);pts.set(role,members);
 }
 const series=new Set(Array.from({length:raw.duration*8+1},(_,i)=>i/8));
 if(raw.duration===8){series.add(4.066);series.add(5.091);}
 const result={samples:0,triVertices:0,minimum:[Infinity],reported:{},denseNear:0,nearAnyArchitecture:0};
 const xy=new T.Vector3(),prev=new Map(),tmp=new T.Vector3();
 for(const t of [...series].sort((a,b)=>a-b)){
  present(t);result.samples++;
  const eye=world(cam);
  const corners=[eye,...[[-1,-1],[-1,1],[0,0],[1,-1],[1,1]].map(([x,y])=>new T.Vector3(x,y,-1).unproject(cam))];
  if(hit(new T.Vector3(0,0,-1).unproject(cam).lerp(eye,-2.5),undefined,false))result.nearAnyArchitecture++;
  let current=Infinity, suspect;
  for(const [role,a] of Object.entries(actors)){
   const hd=world(a.bones.head),now=hd.clone().sub(eye),last=prev.get(role);
   let dist=now.length();
   if(last){
    const toward=now.clone().sub(last),k=Math.max(0,Math.min(1,-last.dot(toward)/(toward.lengthSq()||1)));
    dist=Math.min(dist,last.clone().addScaledVector(toward,k).length());
   }
   prev.set(role,now);
   if(dist>1.17)continue;
   for(const [mesh,idx] of pts.get(role))for(const index of idx) {
    mesh.getVertexPosition(index,xy);mesh.localToWorld(xy);result.triVertices++;
    for(const point of corners){
     const x=xy.distanceToSquared(point);
     if(x<current){current=x;suspect=role;}
    }
   }
  }
  current=Math.sqrt(current);
  if(current<result.minimum[0])result.minimum=[current,t,suspect];
  if(current<.23)result.denseNear++;
  if(t===4.066||t===5.091)result.reported[t]=[round(current),suspect];
 }
 result.minimum[0]=round(result.minimum[0]);results[n+(flip?'f':'')]=result;
 if(!before&&!process.env.P52_DIAGNOSTIC_ONLY)assert(result.minimum[0]>.24&&result.triVertices>10000,n+' '+JSON.stringify(result));
 console.log(n+(flip?'f':''),JSON.stringify(result));
}
