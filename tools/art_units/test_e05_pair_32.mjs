import assert from 'node:assert/strict';import {makeDesk} from '../art_support/optics_desk.mjs';const rd=await makeDesk('e05_branch_32');
for(const tag of 'dv'){let clip=rd.clip('e05_pair_32_'+tag),m=0,hits={fold:0,towel:0,ledger:0};for(const t of [3.8,4.5,5.15,5.85,6.5,7.2,7.8,12.85,13.8,15.1,16.4,17.65,18.5,19.9,21.2,22.1]){
 rd.pose(clip,t);let fold=t<8,towel=!fold&&t<18,id=fold?'pair32_fold':towel?'pair32_clean_towel':'pair32_ledger',s=towel?'r':'l';
 let off=fold?[.025,.020,.002]:towel?[.04,-.026,.018]:[-.067,-.048,.022],d=rd.gap('archivist',s,id,off);m=Math.max(m,d);
 let ray=rd.ray(id,fold?[-.023,.014,.001]:towel?[-.040,.041,.018]:[.022,.028,.022]);
 if(ray[0]&&Math.abs(ray[1])<.9&&Math.abs(ray[2])<.9)hits[fold?'fold':towel?'towel':'ledger']++;
 if(process.env.P52_OPTICS)console.log(tag,t,d.toFixed(3),ray);
 }assert(m<.022,'missed paper/cloth '+m);for(const n of Object.values(hits))assert(n>=1,'one of the three props was never seen');}
