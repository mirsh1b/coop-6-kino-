// Test real deformed skin, not wrist-to-centre distance. Never accepts an A/V role.
import assert from 'node:assert/strict';import fs from 'node:fs';import path from 'node:path';import {execFileSync} from 'node:child_process';
const root=path.resolve(process.argv[2]||'.'),step=.05;
let props=null;
for(const camera of 'mrkv'){
 const file=path.join(root,'assets/visual/clips/e08_t01_'+camera+'_2.json'),clip=JSON.parse(fs.readFileSync(file));
 const held=clip.props.night_nina_page;assert.equal(held.courtEdge,true);
 if(props)assert.deepEqual(clip.props,props);props=clip.props;
 for(let i=1;i<held.transform.length;i++)assert(Math.abs(held.transform[i][6]-held.transform[i-1][6])<120,'full turn between sampled transform keys');
 const other=JSON.parse(fs.readFileSync(file.replace('_2.json','_2w.json')));assert.deepEqual(other.props,props,'one sheet path in the two histories');
 for(const variant of ['_1','_2l','_3'])assert.equal(JSON.parse(fs.readFileSync(file.replace('_2.json',variant+'.json'))).props.night_nina_page?.courtEdge,undefined,'scope cannot leak');
}
for(const branch of ['Nsafe_Tpre','Nwound_Tpre']){
const {rows}=JSON.parse(execFileSync(process.execPath,[path.join(root,'tools/art_units/report_e08_transfer_skin.mjs'),root,String(step),branch],{maxBuffer:12e6}));
let maxGap=0,deepest=0,maxFlex=0,count=0,minArea=Infinity;
for(const q of rows){
 const t=q.takeSec;for(const k of Object.keys(q.contacts))assert(/\/(?:thumb|index)_03_[lr]$/.test(k),'leaf crosses a palm, finger base, forearm, or clothes: '+t+' '+k);
 if(t>=55&&t<=63)minArea=Math.min(minArea,q.projectedPagePx2);
 for(const [role,a,b]of [['nina',51,57.57],['adultb',56.30,65]]){
  if(t<a||t>b)continue;const d=q.grips[role];count++;maxFlex=Math.max(maxFlex,d.wristFlexDeg);
  for(const name of ['thumb','index']){const p=d[name];assert(p.overlappingPadVertices>0);maxGap=Math.max(maxGap,p.gapToSolidMm);deepest=Math.min(deepest,p.signedSideClearMm);}
 }
}
assert(maxGap<=2.10&&deepest>=-2.20&&maxFlex<=46.0&&minArea>=3900,JSON.stringify({maxGap,deepest,maxFlex,minArea}));
console.log(JSON.stringify({branch,poses:rows.length,heldHandSamples:count,fullSurfaceWrongIntersections:0,maxGapMm:maxGap,deepestPadCompressionMm:-deepest,maxWristFlexDeg:maxFlex,minProjectedTransferAreaPx2:minArea}));
}
