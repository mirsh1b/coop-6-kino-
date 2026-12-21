import assert from 'node:assert/strict';import {makeDesk} from '../art_support/optics_desk.mjs';const rd=await makeDesk('e05_branch_21');
for(const tag of 'dv'){let clip=rd.clip('e05_pair_21_'+tag),m=0,photos=0;for(const t of [9.05,10.2,11.3,12.3,13.4,14.6,15.4,16.4,17.4,18.6,20.2]){
 rd.pose(clip,t);let gap=rd.gap('archivist','r','pair21_photo_easel',[.039,-.058,.151]);
 if(t<=17.4)m=Math.max(m,gap);
 let pick=[-.069,.016,.23];let ray=rd.ray('pair21_photo_easel',pick);if(ray[0]&&Math.abs(ray[1])<.85&&Math.abs(ray[2])<.85)photos++;
 if(process.env.P52_OPTICS)console.log(tag,t,gap.toFixed(3),ray);
 }assert(m<.022,'missed easel handle '+m);assert(photos>=9,'photographs occluded');}
