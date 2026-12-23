// Test the shipped production IK, two role clips and real deformed garment,
// not just the authored skeleton hip marker. No server/game state changes.
import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';
const root=path.resolve(process.argv[2]||'.');
let src=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8').replace("j('art/units/E05.json').shots[sid]","j('art/units/E02.json').shots[sid]");
const H=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64')),T=H.T;
const v=new T.Vector3(),rounded=x=>+x.toFixed(5);
const seats=[[.203,.494,-1.013,.355,.401],[-.193,.505,-.967,.377,.409],[.157,-.487,-.948,.408,.411]];
function measure(h,role){
 const carrier=h.obj('street_cover'),sit=h.obj('city_transit_seats');assert.equal(sit.parent,carrier);assert.equal(h.obj('e02_public_bodywork').parent,carrier);
 const a=h.actors[role],hip=carrier.worldToLocal(H.world(a.bones.pelvis));
 let ii=0;for(let i=1;i<3;i++){const f=(i)=>Math.hypot(hip.x-seats[i][0],-hip.z-seats[i][1]);if(f(i)<f(ii))ii=i}
 const fit=[[-.015,.010,.15],[-.025,-.040,.15],[.015,.017,.19]][ii];
 const [x,y0,z0,dx,dy]=seats[ii],y=y0+fit[0],z=z0+fit[1],slope=fit[2];
 // Validate the actual top of this cushion and its inclined front with rays
 // against the authored glTF, not merely an expected plane through a marker.
 carrier.updateWorldMatrix(true,true);
 for(const offset of [-.088,.068]){const pt=carrier.localToWorld(new T.Vector3(x+offset,z+.23,-y));const ray=new T.Raycaster(pt,new T.Vector3(0,-1,0),0,.38);
  const a=ray.intersectObject(sit,true).find(h=>(h.object.material?.name||'').includes('coach_cushion'));assert(a,'pad surface missing');const yz=carrier.worldToLocal(a.point.clone()).y;assert(Math.abs(yz-z-slope*offset)<.00015,'fitted seat top differs from physical triangles');}
 let min=Infinity,below=0,n=0,shoeL=Infinity,shoeR=Infinity;
 // Ankle/calf/foot are naturally LOWER than a seat: exclude those regions.
 a.mesh.traverse(o=>{if(!o.isSkinnedMesh||!o.visible||!/suit|shoes/i.test(o.name))return;
   const cn=o.geometry.attributes.position.count;o.skeleton.update();
   const si=o.geometry.attributes.skinIndex,sw=o.geometry.attributes.skinWeight;
   for(let i=0;i<cn;i++){let seated=0,left=0;for(let k=0;k<4;k++){
    const name=o.skeleton.bones[si.getComponent(i,k)]?.name||'';
    if(name.endsWith('_l'))left+=sw.getComponent(i,k);if(/pelvis|thigh|spine_01/.test(name))seated+=sw.getComponent(i,k);
   }const shoe=/shoes/i.test(o.name);if(!shoe&&seated<.61)continue;
   o.getVertexPosition(i,v);o.localToWorld(v);carrier.worldToLocal(v);
   if(shoe){if(left>.5)shoeL=Math.min(shoeL,v.y+1.392-.00125);else shoeR=Math.min(shoeR,v.y+1.392-.00125);continue;}
   const absX=Math.abs(v.x-x),absY=Math.abs(-v.z-y);
   if(absX>dx*.5-.007||absY>dy*.5-.005||absX+absY>(dx+dy)*.5-.042)continue;
   const d=v.y-z-slope*(v.x-x);min=Math.min(min,d);if(d<-.022)below++;n++;
   }
 });
 assert(Number.isFinite(min),'no hip/thigh surface over cushion '+role+' / '+ii);
 return {role,seat:ii,gap:min,below,n,shoeL,shoeR};
}
let rows=[];
for(let i=1;i<=6;i++){
 const h=await H.setup('E02.S03.P0'+i),people=['portera','porterc','porterd'],dur=h.c.duration;
 const stats={};const times=Array.from(new Set([...(i<=2?[.9,1.313,18.9]:[0,.1,1.313]),7.5,dur,...Array.from({length:Math.floor(dur)},(_,j)=>j+1)])).sort((a,b)=>a-b);
 // At t=0 street passengers have just started sitting. Once the hips have
 // settled, these pads must be present in both locations / all six lenses.
 for(const t of times){h.present(t);for(const r of people){const a=measure(h,r),p=stats[r]??= {seat:a.seat,min:Infinity,max:-Infinity,embedded:0,shoeMin:1,shoeMax:-1,samples:0};assert.equal(a.seat,p.seat);p.min=Math.min(a.gap,p.min);p.max=Math.max(a.gap,p.max);p.embedded=Math.max(p.embedded,a.below);p.shoeMin=Math.min(p.shoeMin,a.shoeL,a.shoeR);p.shoeMax=Math.max(p.shoeMax,a.shoeL,a.shoeR);p.samples++;}}
 const q=Object.fromEntries(Object.entries(stats).map(([k,p])=>[k,{...p,min:rounded(p.min),max:rounded(p.max),shoeMin:rounded(p.shoeMin),shoeMax:rounded(p.shoeMax)}]));
 console.log(JSON.stringify({shot:h.row.clip.split('/').pop(),riders:q}));rows.push(q);
}
if(!process.argv.includes('--measure-only'))for(const row of rows){assert.equal(new Set(Object.values(row).map(a=>a.seat)).size,3);
 for(const p of Object.values(row)){assert(p.min>=-.022&&p.max<=.025,'bad settled pad contact '+JSON.stringify(p));assert.equal(p.embedded,0);assert(p.shoeMin>=-.006&&p.shoeMax<=.007,'unplanted shoe '+JSON.stringify(p));}}
