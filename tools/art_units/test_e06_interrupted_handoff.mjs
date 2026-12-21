/** CPU rerun of actual Three rig/IK/props/lenses. Counts samples only, not A/V acceptance. */
import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';
const root=path.resolve(process.argv[2]||'.'),src=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8').replace("j('art/units/E05.json')","j('art/units/E06.json')").replace("'everyday':'trainee'","'everyday':(['denis','vera'].includes(person.role)?'patrol':'trainee')");
const {setup,palm,world,B,bl,round}=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'));const worst={},look={},extra={};let sample=0,poses=0;
for(const n of [1,2,3,4]){
 const h=await setup('E06.S04.P0'+n),r1=n<3;
 assert.equal(h.raw.duration,23);assert.equal(h.raw.clock,'shot');assert(h.raw.baked);assert(h.actors.worker);const debug=!!process.env.PATROL_LOCAL_METRICS;
 const tags={},events={};let torso=[];
 for(let f=0;f<=92;f++){
  const t=f/4;h.present(t);poses++;
  for(const [role,side,xx,yy]of [['gleb','r',-.235,-.317],['marina','l',-.235,.317],['denis','l',.285,-.317],['vera','r',.285,.317]]){
   const take=(role==='gleb'&&t>=6.5)||(role==='marina'&&t>=7.75)||(role==='denis'&&t<=(r1?2.65:8.35))||(role==='vera'&&t<=(r1?8.35:2.65));
   if(take){let d=palm(h.actors[role],side).distanceTo(h.pt('handoff_dolly',xx,yy,1.056));worst[role]=Math.max(worst[role]||0,round(d));sample++;}
  }
  if(!r1&&t>=12.25&&t<=17){
   for(const [role,x,y,z,lo,hi]of [['worker',.033,.012,-.008,12.25,14.4],['vera',-.028,-.015,-.009,14.4,17]]){
    if(t>=lo&&t<=hi){const d=palm(h.actors[role],'r').distanceTo(h.pt('dock_cam_1',x,y,z));worst[role+'Cam']=Math.max(worst[role+'Cam']||0,round(d));sample++;}
   }
  }
  if([2,4,7,10.5,13.5,14.5,15,16.25].includes(t)){
   const vals={};
   if(debug&&t===7){const a=h.actors.vera;for(const k of Object.keys(a.bones).filter(k=>/clav|shoulder|upperarm|thigh|pelvis|hip|spine0/.test(k))) vals[k]=bl(world(a.bones[k]));vals.foot=bl(world(a.bones.foot_l));}
   if(debug&&r1&&t===10.5){for(const k of Object.keys(h.actors.denis.bones).filter(k=>/pelvis|hip|spine0/.test(k)))vals[k]=bl(world(h.actors.denis.bones[k]));}
   const tests=r1?{wrist:['relief_cloth_cuff',0,-.01,.04],rail:['handoff_dolly',.28,-.317,1.056],seat:['relief_safe_bench',-2.37,3.8,.511]}:{device:['dock_cam_1',0,-.029,.025],rail:['handoff_dolly',-.235,-.317,1.057],jamb:['shelter_civic',-2.687,6.253,1.34]};
   for(const [name,[id,x,y,z]] of Object.entries(tests)){const p=h.read(id,x,y,z,true);vals[name]=p;if(!p[2]&&Math.max(Math.abs(p[0]),Math.abs(p[1]))<.93)tags[name]=(tags[name]||0)+1;}
   events[t]=vals;
  }
 }
 h.present(0);assert(!h.obj('relief_cloth_cuff').visible);assert(!h.obj('relief_sleeve_wrap').visible);
 h.present(22);assert.equal(h.obj('relief_cloth_cuff').visible,r1);assert.equal(h.obj('relief_sleeve_wrap').visible,!r1);
 h.present(23);assert(h.pt('handoff_dolly').distanceTo(B(.61,5.09,0))<.0005);
 assert(h.pt('dock_cam_1').distanceTo(B(1.01,5.69,.881))<.0005);
 if(r1){h.present(10.5);const v=bl(world(h.actors.denis.bones.pelvis));assert(v[2]>.508&&v[2]<.58);assert(Math.abs(v[1]-3.82)<.15);}
 else {h.present(7);const v=bl(world(h.actors.vera.bones.upperarm_l));assert(v[0]>-2.65&&v[0]<-2.60&&Math.abs(v[1]-6.37)<.10);}
 look[n]=tags;extra[n]=events;
}
console.log(JSON.stringify({poses,sample,worst,look,detail:process.env.PATROL_LOCAL_METRICS?extra:undefined}));
assert.equal(poses,372);assert(sample>400);

assert(Object.values(worst).every(v=>v<.005));assert(look[1].wrist>=1&&look[2].seat>=1&&look[3].jamb>=1&&look[4].device>=2);
