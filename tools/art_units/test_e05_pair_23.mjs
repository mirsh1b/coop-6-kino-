import assert from 'node:assert/strict';import {makeDesk} from '../art_support/optics_desk.mjs';const rd=await makeDesk('e05_branch_23');
for(const tag of 'dv'){let clip=rd.clip('e05_pair_23_'+tag),m=0,hits=0;for(const t of [5,6.1,7.7,9.3,10.7,12.8,14.6,15.8,16.65,17.1,17.65,19,21.2,23]){
 rd.pose(clip,t);let n='pair23_empty_frame',gaps=[];
 if(t<=17.65)for(const [s,k] of [['l',-.082],['r',.082]])gaps.push(rd.gap('archivist',s,n,[k,-.103,.009]));
 if(t>=14.6)for(const [a,s,k]of [['denis','r',.18],['vera','l',-.18]])gaps.push(rd.gap(a,s,n,[k,.013,.012]));
 let d=Math.max(...gaps);m=Math.max(m,d);
 let rays=[[-.115,.103,.015],[0,-.103,.015],[.13,.103,.015],[.182,-.056,.015]].map(q=>rd.ray(n,q));let good=rays.filter(ray=>ray[0]&&Math.abs(ray[1])<.9&&Math.abs(ray[2])<.9);if(good.length>=2)hits++;let ray=good.length;
 if(process.env.P52_OPTICS)console.log(tag,t,d.toFixed(3),ray);
 }assert(m<.022,'one hand visibly missed a supported frame '+m);assert(hits>=8,'frame was occluded');}
