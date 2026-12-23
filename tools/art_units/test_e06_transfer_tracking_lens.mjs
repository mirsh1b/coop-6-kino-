/** Near-field regression for two role cameras after real captured E06.S02 16.405s entered an actor’s mouth.
 *  Native Three skin and camera. Body space is sampled at 8 Hz and the
 *  clearance also covers displacement across consecutive projected head marks.
 *  Distances are geometry checks, not a human visual/audio acceptance. */
import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';
const root=path.resolve(process.argv[2]||'.'),src=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8').replace("j('art/units/E05.json')","j('art/units/E06.json')").replace("'everyday':'trainee'","'everyday':(['denis','vera'].includes(person.role)?'patrol':'trainee')");
const withConditional=src.replace('const raw=j(row.clip);','const raw=j(row.clip || Object.values(row.performances)[0].clip);');
const {setup,T,world,round}=await import('data:text/javascript;base64,'+Buffer.from(withConditional).toString('base64'));
let times=0,skinnedPoints=0,frusta=0;const stat={};
for(const n of [1,2,3,4]){
 const h=await setup('E06.S02.P0'+n),prev=new Map(),tmp=new T.Vector3(),min={head:Infinity,skin:Infinity},ranges={},by={};
 for(const [role,a]of Object.entries(h.actors)){
  const meshes=[];a.mesh.traverse(m=>{if(!m.isSkinnedMesh||!m.visible)return;const i=m.geometry.getAttribute('skinIndex'),w=m.geometry.getAttribute('skinWeight');if(!i||!w)return;
   const bones=m.skeleton.bones,k=new Set(bones.flatMap((b,j)=>/^(head|neck_01)$/.test(b.name)?[j]:[])),ix=[];
   for(let j=0;j<w.count;j+=2){let v=0;for(let s=0;s<4;s++)if(k.has(i.getComponent(j,s)))v+=w.getComponent(j,s);if(v>.50)ix.push(j);}
   if(ix.length)meshes.push([m,ix]);});assert(meshes.length>0,role);ranges[role]=meshes;
 }
 // The inherited close opening (0–1.8s) is separately tested by real deformed mesh ray intersections: backs of heads behind a lens are not obstructions.
 const timeset=new Set([1.8,16.405,18]);for(let i=15;i<=144;i++)timeset.add(i/8);
 for(const t of [...timeset].sort((a,b)=>a-b)){
  times++;h.present(t);
  const c=h.cam,nc=new T.Vector3(0,0,-1).unproject(c);
  const corners=[c.position.clone(),nc,...[[-1,-1],[-1,1],[1,-1],[1,1]].map(([x,y])=>new T.Vector3(x,y,-1).unproject(c))];frusta++;
  for(const [role,a]of Object.entries(h.actors)){
   const hd=world(a.bones.head),relative=hd.clone().sub(c.position);
   const p=prev.get(role);let dist; if(p){const dp=relative.clone().sub(p);const u=Math.max(0,Math.min(1,-p.dot(dp)/(dp.lengthSq()||1)));dist=p.clone().addScaledVector(dp,u).length();}else dist=relative.length();
   min.head=Math.min(min.head,dist);if(!by[role]||dist<by[role][0])by[role]=[round(dist),t];prev.set(role,relative);
   // Exact CPU deformed cranium/neck/teeth/hair vertices when close enough to
   // enter the clearance tube; far heads use a conservative broad sphere.
   if(dist>.95)continue;
   for(const [mesh,idx]of ranges[role]){for(const j of idx){mesh.getVertexPosition(j,tmp);mesh.localToWorld(tmp);let d=Infinity;for(const p of corners)d=Math.min(d,tmp.distanceToSquared(p));min.skin=Math.min(min.skin,Math.sqrt(d));skinnedPoints++;}}
  }
 }
 stat[n]={head:round(min.head),skin:round(min.skin),by};
}
console.log(JSON.stringify({times,frusta,skinnedPoints,stat}));
assert(skinnedPoints>10000);for(const q of Object.values(stat)){assert(q.head>.45,'head swept '+JSON.stringify(q));assert(q.skin>.22,'near lens surface '+JSON.stringify(q));}
