import assert from 'node:assert/strict';
import {setup,palm,round,world,bl} from './e05_transfer_metric_helpers.mjs';
let tests=0,poses=0,bad=[],grips={},clips=[],minTitle=Infinity;
function ck(c,detail){tests++;if(!c)bad.push(detail);}
function target(kind,m,s,t,dist,max){(grips[kind]??={max:0,n:0}).n++;grips[kind].max=Math.max(grips[kind].max,round(dist));ck(dist<max,[s,kind,t,round(dist)]);}
for(const [i,sid] of ['E05.S04.P01','E05.S04.P02'].entries()){
 const h=await setup(sid);clips.push(h.raw);const {actors:a,pt,obj,cam,read}=h;
 const ts=[...new Set(Array.from({length:77},(_,v)=>v*.25).concat([3.92,5.79,6.35,6.79,8.55,9.3,10.7,12.3,13.81,15.10,16.15,16.45,16.93]))].sort((a,b)=>a-b);
 for(const t of ts){h.present(t);poses++;
  for(const [role,actor]of Object.entries(a)){ck(cam.position.distanceTo(world(actor.bones.head))>.34,[sid,'near-head',role,t,round(cam.position.distanceTo(world(actor.bones.head)))]);}
  const hinge=pt('review_blue_case',0,.12,.108),li=pt('review_blue_lid');ck(hinge.distanceTo(li)<.001,[sid,'hinge',t]);
  for(const [side,dx]of [['l',.192],['r',-.192]]){
   if(t>=5.79&&t<=16.93)target('case '+side,h,sid,t,palm(a.denis,side).distanceTo(pt('review_blue_case',dx,0,.081)),.045);
  }
  if(t>=4.0)target('leader',h,sid,t,palm(a.vera,'r').distanceTo(pt('transfer_film',-.118,0,.006)),.041);
  if(t>=4.0)target('card',h,sid,t,palm(a.vera,'l').distanceTo(pt('transfer_card_blank',-.072,.038,-.003)),.043);
  if(t>=8.2&&t<=16.93){
   for(const [s,dx,dy]of [['l',-.12,.099],['r',-.134,-.072]])target('board '+s,h,sid,t,palm(a.archivist,s).distanceTo(pt('transfer_board',dx,dy,.009)),.047);
  }
  if(t>=16.45){ck(Math.abs(pt('review_blue_case').y-pt('transfer_board',0,0,.0078).y)<.0006,[sid,'support',t]);}
  if(!i&&t>=5.79&&t<=7.25){const q=read('review_blue_case',-.192,0,.081);ck(Math.abs(q[0])<.9&&Math.abs(q[1])<.80&&!q[2],[sid,'handle-sight',t,...q]);}
  if(i&&t>=4.75&&t<=5.75){const q=read('transfer_film',-.079,0,.006);ck(Math.abs(q[0])<.9&&Math.abs(q[1])<.80&&!q[2],[sid,'leader-sight',t,...q]);}
  if(i&&t>=16.75&&t<=18.0){const q=read('transfer_versions',0,0,.0018),l=pt('transfer_versions',-.091,0,.0018).project(cam),r=pt('transfer_versions',.091,0,.0018).project(cam),w=(l.distanceTo(r))*420;
    minTitle=Math.min(minTitle,round(w));ck(Math.abs(q[0])<.9&&Math.abs(q[1])<.80&&!q[2]&&w>58,[sid,'card-sight',t,...q,round(w)]);}
 }
}
assert.deepEqual(clips[0].actors,clips[1].actors);assert.notDeepEqual(clips[0].camera,clips[1].camera);
console.log(JSON.stringify({poses,tests,grips,minProjectedTitleSpanAt960:minTitle,badCount:bad.length,bad:bad.slice(0,55)}));
if(!process.env.M4_DEBUG)assert.equal(bad.length,0);

