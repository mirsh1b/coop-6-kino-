import assert from 'node:assert/strict';import {setup,palm,round,world} from './e05_transfer_metric_helpers.mjs';
let tests=0,poses=0,bad=[],grips={},gaps={},labels=[],closestHeads={},lenses={},shelfGaps=[];
const ck=(c,why)=>{tests++;if(!c)bad.push(why);};
for(const [i,sid] of ['E05.S04.P03','E05.S04.P04'].entries()){
 const h=await setup(sid);const {actors:a,pt,obj,cam,read}=h;const ts=[...new Set(Array.from({length:65},(_,j)=>j*.25).concat([2.91,3.33,4.18,4.88,5.94,8.54,8.65,9.25,9.49,10.5,11.53,15.92]))].sort((a,b)=>a-b);
 function target(n,t,dist,max){(grips[n]??={max:0,n:0}).n++;grips[n].max=Math.max(grips[n].max,round(dist));ck(dist<max,[sid,n,t,round(dist)]);}
 function see(n,t,q,b){(lenses[n]??=[]).push([t,...q]);ck(b,[sid,n,t,...q]);}
 for(const t of ts){h.present(t);poses++;
  for(const [role,z]of Object.entries(a)){const ds=round(cam.position.distanceTo(world(z.bones.head)));closestHeads[role]=Math.min(closestHeads[role]||99,ds);ck(ds>.335,[sid,'near',role,t,ds]);}
  for(const [r,s]of [['denis','vera'],['vera','archivist'],['archivist','denis']]){const one=world(a[r].group),two=world(a[s].group),dist=round(Math.hypot(one.x-two.x,one.z-two.z));gaps[r+'/'+s]=Math.min(gaps[r+'/'+s]||99,dist);ck(dist>.349,[sid,'body path',r,s,t,dist]);}
  for(const n of ['original','extract']){
   const floor=pt('transfer_tray_'+n),reel=pt('transfer_reel_'+n);
   ck(Math.hypot(floor.x-reel.x,floor.z-reel.z)<.0002&&Math.abs(reel.y-floor.y-.011)<.0002,[sid,'spindle vs tray',n,t]);
   // Once the tray crosses upward through cart top, its whole footprint must be already outside the shelf.
   const cart=pt('review_trolley');if(floor.y>.816&&floor.y<.875){const clear= Math.abs(floor.z-cart.z)-.0915-.27;shelfGaps.push(round(clear));ck(clear>=-.004,[sid,'shelf',n,t,round(clear)]);}
  }
  for(const [s,sgn]of [['l',1],['r',-1]]){
   if(t>=4.88&&t<=9.49)target('D-'+s,t,palm(a.denis,s).distanceTo(pt('transfer_tray_original',sgn*.115,.051,.021)),.051);
   if(t>=10.50&&t<=15.92)target('V-'+s,t,palm(a.vera,s).distanceTo(pt('transfer_tray_extract',-sgn*.113,-.055,.021)),.052);
  }
  if(!i&&t>=5.5&&t<=6.0){let q=read('transfer_wetlip',.055,.085,.026,true);see('wet lip',t,q,Math.abs(q[0])<.9&&Math.abs(q[1])<.89&&!q[2]);}
  if(i&&t>=14.75&&t<=16){let q=read('transfer_origin_1',.015,0,.001,true);see('separate label',t,q,Math.abs(q[0])<.91&&Math.abs(q[1])<.89&&!q[2]);}
 }
}
console.log(JSON.stringify({poses,tests,grips,gaps,closestHeads,minClearanceOverIntermediateTraverse:shelfGaps.length?Math.min(...shelfGaps):null,badCount:bad.length,bad:bad.slice(0,55),lenses}));
if(!process.env.M4_DEBUG)assert.equal(bad.length,0);

