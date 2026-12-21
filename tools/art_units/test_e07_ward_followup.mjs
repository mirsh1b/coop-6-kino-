// Real rig, cameras, visible cloth and exact carry contacts. Numerical continuity,
// not a substitute for role-local playback and listening at normal speed.
import assert from 'node:assert/strict';import fs from 'node:fs';import path from 'node:path';
const root=path.resolve(process.argv[2]||'.');
const src=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8').replace("j('art/units/E05.json')","j('art/units/E07.json')").replace("?'everyday':'trainee'","?'everyday':'patrol'");
const {T,B,setup,world,palm,sample,round}=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'));
const strict=!process.env.WARD_DIAGNOSTIC;
const grab=(obj,k,s)=>obj.bones[k+'_'+s];
const key=n=>'E07.S05.P'+String(n).padStart(2,'0'),tableTop=.913,box='ward_camera_case';
let prints=[],shared=[];
for(const n of [3,4,5,6]){
 const h=await setup(key(n)),after=await setup(key(n%2?9:10)),h1=n<5,patient=h1?'denis':'vera',cour=h1?'vera':'denis',cloth=h1?'ward_repaired_cuff':'ward_released_webbing',side=h1?'r':'l';
 const props=h.raw.props,act=h.actors[patient],carrier=h.actors[cour],own=(n===3||n===6);
 assert(!props.ward_cart&&!props.freed_ward_camera&&!h.sc.getObjectByName(h1?'ward_released_webbing':'ward_repaired_cuff'));
 assert.equal(h.raw.duration,14);assert.deepEqual(h.raw.camera.at(-1).slice(1),after.raw.camera[0].slice(1));
 for(const k of ['rolling_lamp','far_airliner'])assert.deepEqual(props[k].transform.at(-1).slice(1),after.raw.props[k].transform[0].slice(1));
 const other=h1?4:6;
 if(n===other){assert.deepEqual(h.raw.actors,shared[0]);assert.deepEqual(h.raw.props,shared[1]);}else shared=[h.raw.actors,h.raw.props];
 let maxGrip=0,contacts=0,visibleCase=[],visibleWear=[],minTable=9,maxTable=0,poses=0,posCloth=[],nearMiss=9,limbMotion=[],attendantSeam=0;
 for(let f=0;f<=112;f+=process.env.WARD_QUICK?8:1){
  const t=f/8;h.present(t);poses++;
  const band=world(h.obj(cloth)),b=h.raw.props[cloth].worn;const bone=act.bones[b.bone];const expected=bone.getWorldPosition(new T.Vector3()).add(new T.Vector3(...b.offset).applyQuaternion(bone.getWorldQuaternion(new T.Quaternion())));assert(band.distanceTo(expected)<1e-5);
  const k=h1?world(grab(act,'hand',side)):world(grab(act,'lowerarm',side));if(t<=9.3)limbMotion.push(k.y);posCloth.push(band.y);
  if(f%4===0&&t<10){const target=h.pt(box,0,0,.203),camera=h.cam.position,uv=target.clone().project(h.cam);
  if(t<10&&Math.abs(uv.x)<.95&&Math.abs(uv.y)<.9&&!h.hit(target,h.obj(box),true))visibleCase.push(t);
  // One of four silhouette points must actually be on screen and externally visible;
  // an occluded shoulder centre cannot pass this optical test.
  for(const [x,y,z] of [[.055,0,0],[-.055,0,0],[0,.050,.009],[0,-.055,.011]].map(p=>p.map(a=>a*(h1?1:1.55)))){
   const r=h.read(cloth,x,y,z,true);
   if(t<10&&Math.abs(r[0])<.90&&Math.abs(r[1])<.86&&!r[2]){visibleWear.push(t);break;}
  }
  }
  for(const [s,k] of [['l',1],['r',-1]]){
   const wt=sample(h.c.actors.get(cour).hands[s].keys,t)[3];if(wt>=.995){
    const d=palm(carrier,s).distanceTo(h.pt(box,k*.195,0,.133));maxGrip=Math.max(maxGrip,d);contacts++;}
  }
  const pos=world(h.obj(box));
  if((h1?t>=6.9:t<=3.8)){minTable=Math.min(minTable,pos.y-tableTop);maxTable=Math.max(maxTable,pos.y-tableTop);}
  if(h1?t>=7.3:t<=2.7){assert(Math.abs(pos.x-.18)<1e-5&&Math.abs(pos.z-7.055)<1e-5);}
  if(t<=9.3)nearMiss=Math.min(nearMiss,Math.hypot(act.group.position.x-carrier.group.position.x,act.group.position.z-carrier.group.position.z));
 }
 const m={n,poses,contacts,maxGrip:round(maxGrip),minTable:round(minTable),maxTable:round(maxTable),limbVerticalRange:round(Math.max(...limbMotion)-Math.min(...limbMotion)),minBodySpacing:round(nearMiss),caseFrames:visibleCase.length,wearFrames:visibleWear.length};prints.push(m);console.log(JSON.stringify(m));
 if(strict){
  assert(contacts>85&&maxGrip<.024,'real palm-to-loop error');assert(minTable>=0&&maxTable<.003,'stable contact, no hovering');
  assert(nearMiss>.65);assert(m.limbVerticalRange>(h1?.15:.12));
  assert(visibleCase.length>=(own?2:5)&&visibleWear.length>=(own?4:2),'visible hardware and distinct worn detail');
 }
}
console.log(JSON.stringify(prints));
