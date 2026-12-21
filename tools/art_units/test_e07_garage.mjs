import assert from 'node:assert/strict';import fs from 'node:fs';import path from 'node:path';import {pathToFileURL} from 'node:url';
const root=path.resolve(process.argv[2]||'.'),src=path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs');
const source=fs.readFileSync(src,'utf8').replace("j('art/units/E05.json')","j('art/units/E07.json')").replace("raw.actors[person.role]?.costume==='everyday'?'everyday':'trainee'","raw.actors[person.role]?.costume==='everyday'?'everyday':(['denis','vera'].includes(person.role)?'patrol':'trainee')");
const {setup,palm,round,world,B}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
let poses=0,tests=0,gap=Infinity,near=Infinity,heads=[],palmGap=0,clues=[],bad=[],stop=Infinity;
const ck=(c,why)=>{tests++;if(!c)bad.push(why);};
for(const n of [17,18]){
 const h=await setup('E07.S01.P'+n),raw=h.raw;
 ck(!h.sc.getObjectByName(n===17?'garage_ref_v':'garage_ref_d'),[n,'other seat data present']);
 const own=n===17?'garage_ref_d':'garage_ref_v';
 const leftDoor=h.obj('garage_vehicle_leftdoor'),rightDoor=h.obj('garage_vehicle_rightdoor'),trunk=h.obj('garage_vehicle_hatch'),door0=[leftDoor,rightDoor,trunk].map(a=>a.quaternion.clone());
 let last=-Infinity;let p0;
 for(let j=0;j<=80;j++){
  const t=j/5;poses++;h.present(t);
  const x=h.pt('garage_car'),y=-x.z;if(!p0)p0=y;
  ck(y>=last-.001,[n,'backwards jump',t,y,last]);last=y;
  for(const [i,door]of [leftDoor,rightDoor,trunk].entries())ck(door.quaternion.angleTo(door0[i])<.0005,[n,'opened door or hatch',i,t]);
  if(t>7.5){const d=Math.abs(y-.58);stop=Math.min(stop,d);ck(d<.001,[n,'not stopped',t,y]);}
  for(let f=0;f<4;f++){
   const k=h.obj('garage_wheel'+f);
   ck(k.parent.name==='garage_car'&&k.children.length===3&&k.position.y>.328&&k.position.y<.332,[n,'floating wheel',f,t,round(k.position.y)]);
   ck(B(0,0,1).applyQuaternion(k.quaternion).distanceTo(B(0,0,1).applyAxisAngle(B(1,0,0),-(y-p0)/.33))<.001,[n,'wheel not registered to travel',f,t]);
  }
  ck(h.pt('garage_seal').distanceTo(h.pt('garage_car',.36,1.835,.946))<.001,[n,'moved seal',t]);
  for(const [r,a] of Object.entries(h.actors)){
   const hd=world(a.bones.head),nc=hd.distanceTo(h.cam.position);near=Math.min(near,round(nc));ck(nc>.39,[n,r,'camera',t,round(nc)]);
   if(r==='driver'){
    const steering=h.pt('garage_car',-.405,-.373,.906);
    for(const [s,k] of [['l',-.133],['r',.133]]){const target=steering.clone().add(B(k,0,0));const err=palm(a,s).distanceTo(target);palmGap=Math.max(palmGap,round(err));ck(err<.079,[n,'driver grip',s,t,round(err)]);}
    if(t===0||t===8||t===16)heads.push([n,t,round(h.obj('garage_car').worldToLocal(hd).y)]);
   }else{
    const body=h.obj('garage_car').worldToLocal(world(a.group));const d=Math.hypot(Math.max(0,Math.abs(body.x)-1.04),Math.max(0,Math.abs(body.z)-2.01));gap=Math.min(gap,round(d));ck(d>.21,[n,'body not outside',r,t,round(d)]);
   }
  }
  if(n===17&&t>=9.6&&t<=10.8){const q=h.read('garage_seal',0,0,.003,true);clues.push([n,t,...q]);ck(Math.abs(q[0])<.75&&Math.abs(q[1])<.7&&!q[2],[n,'seal obscured',t,q]);}
  if(n===18&&t>=12&&t<=14.8){const q=h.read(own,2.30,.704,1.195,true);clues.push([n,t,...q]);ck(Math.abs(q[0])<.84&&Math.abs(q[1])<.8&&!q[2],[n,'ledger obscured',t,q]);}
 }
}
console.log(JSON.stringify({poses,tests,gap,near,stop,heads,palmGap,badCount:bad.length,bad:bad.slice(0,30),clues}));if(!process.env.M4_DEBUG)assert.equal(bad.length,0);
