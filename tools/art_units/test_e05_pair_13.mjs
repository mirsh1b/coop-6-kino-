import assert from 'node:assert/strict';import {makeDesk} from '../art_support/optics_desk.mjs';
let rd=await makeDesk('e05_branch_13');
for(const tag of 'dv'){
 let c=rd.clip('e05_pair_13_'+tag),m=0,visible=0;
 for(const t of [4.5,5.3,6.1,7.1,7.7,8.35,9.05,10,11.3,12,13.1,14,14.6,15.5,16.9,18.2,19.5]){
  rd.pose(c,t);let n,off,side;
  if(t<=10){n='pair13_tray';off=[-.058,-.079,.077];side='l';}
  else if(t<=15.5){n='pair13_glass';off=[-.103,.006,.07];side='l';}
  else{n='pair13_public_card';off=[.032,-.023,.008];side='r';}
  let delta=rd.gap('archivist',side,n,off);m=Math.max(m,delta);let ray=rd.ray(n,t<=10?[.10,.080,.072]:t<=15.5?[.146,0,.097]:[.073,.043,.005]);
  if(ray[0]&&Math.abs(ray[1])<.9&&Math.abs(ray[2])<.9)visible++;
  if(process.env.P52_OPTICS)console.log(tag,t,delta.toFixed(3),ray);
 }assert(m<.020,'unreachable staged hand '+m);assert(visible>=4,'the actual property was never framed');
}
