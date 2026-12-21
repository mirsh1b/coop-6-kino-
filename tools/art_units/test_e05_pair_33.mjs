import assert from 'node:assert/strict';import {makeDesk} from '../art_support/optics_desk.mjs';const rd=await makeDesk('e05_branch_33');
for(const tag of 'dv'){let clip=rd.clip('e05_pair_33_'+tag),m=0,stamps=0,album=0;for(const t of [4.2,5.05,6.1,7.2,8.2,9.05,9.8,11.3,12.8,14.25,15.3,16.4,17.65,18.7,20.3,22.2,23]){
 rd.pose(clip,t);let n='pair33_corrugated',g=[];
 if(t<=9.8)g.push(rd.gap('archivist','l','pair33_receipt',[-.024,-.020,.006]));
 if(t>=11.3&&t<=17.65)g.push(rd.gap('archivist','r',n,[.072,-.088,.011]));
 if(t>=15.3)for(const [r,s,x] of [['denis','r',.185],['vera','l',-.185]])g.push(rd.gap(r,s,n,[x,.018,.010]));
 m=Math.max(m,...g);let ray=rd.ray(t<10?'pair33_receipt':'pair33_family_folder',t<10?[.018,.024,.004]:[-.047,.048,.016]);if(ray[0]&&Math.abs(ray[1])<.9&&Math.abs(ray[2])<.90){if(t<10)stamps++;else album++;}
 if(process.env.P52_OPTICS)console.log(tag,t,Math.max(...g).toFixed(3),ray);
 }assert(m<.022,'backing contact '+m);assert(stamps>=2&&album>=3,'receipt or protected folder was not visible');}
