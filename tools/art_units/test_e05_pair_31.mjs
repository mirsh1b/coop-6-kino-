import assert from 'node:assert/strict';import {makeDesk} from '../art_support/optics_desk.mjs';const rd=await makeDesk('e05_branch_31');
for(const tag of 'dv'){let clip=rd.clip('e05_pair_31_'+tag),m=0,frames={folder:0,phone:0};
 for(const t of [3.8,4.5,5.4,6.45,7.7,8.2,9.05,9.8,10.7,11.6,12.8,13.4,14.4,15.4,16.4,17.4,18.4,19.4,20.35,21.15,22.35,23]){
  rd.pose(clip,t);let folder=t<9.0,id=folder?'pair31_folder':'pair31_handset',off=folder?[-.071,-.059,.019]:[.018,-.003,-.012];let gap=rd.gap('archivist',folder?'l':'r',id,off);m=Math.max(m,gap);
  let ray=rd.ray(id,folder?[.02,.049,.020]:[.023,.01,.054]);if(ray[0]&&Math.abs(ray[1])<.93&&Math.abs(ray[2])<.88)frames[folder?'folder':'phone']++;
  if(process.env.P52_OPTICS)console.log(tag,t,gap.toFixed(3),ray);
 }assert(m<.022,'missed clerk contact '+m);assert(frames.folder>=2&&frames.phone>=2,'unseen action');}
