import assert from 'node:assert/strict';
import {setup,palm,world} from './e05_transfer_metric_helpers.mjs';
let h=await setup('E05.S08.P04'),a=h.actors;
for(let t of [3.8,5.1,5.83,6.12,9.0,9.73]){
 h.present(t);h.cam.updateMatrixWorld(true);
 let n=t<7?'hall_zoya':'hall_miron',target=world(a[n].bones.head),uv=target.clone().project(h.cam);
 assert(Math.abs(uv.x)<.98&&Math.abs(uv.y)<.98,`active actor outside shot @${t}`);
 assert(!h.hit(target,a[n].group,true),`foreground hides active actor @${t}`);
}
console.log('PASS: principal movement remains visible around the chair');
