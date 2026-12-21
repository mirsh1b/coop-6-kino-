import assert from 'node:assert/strict';import {makeDesk} from '../art_support/optics_desk.mjs';const rd=await makeDesk('e05_branch_22');
for(const tag of 'dv'){let clip=rd.clip('e05_pair_22_'+tag),m=0,frames={a:0,b:0};for(const t of [3.8,4.5,5.4,6.25,7.15,8.05,8.95,9.9,10.45,11,11.9,13,14.6,15.1,15.8,16.65,17.65,18.7,19.55]){
 rd.pose(clip,t);let a=t<10.7,b=t<15.5,k=a?'pair22_towel':b?'pair22_card_a':'pair22_card_b',side=a||!b?'l':'r',off=a?[-.024,-.011,.020]:b?[.039,-.012,.008]:[-.036,-.018,.008];let gap=rd.gap('archivist',side,k,off);m=Math.max(m,gap);
 let ray=rd.ray(k,a?[.025,.012,.014]:[.022,.025,.007]);if(!a&&ray[0]&&Math.abs(ray[1])<.88&&Math.abs(ray[2])<.88)frames[b?'a':'b']++;
 if(process.env.P52_OPTICS)console.log(tag,t,gap.toFixed(3),ray);
 }assert(m<.022,'staged contact out of reach '+m);for(const n of Object.values(frames))assert(n>=2,'card not visible');}
