import {opposingPadGap} from './e08_paper_pads.mjs';
import fs from 'node:fs'; import path from 'node:path'; import assert from 'node:assert/strict';
import {armPair} from './rig_pose_metrics.mjs';
const root=path.resolve(process.argv[2]||'.'),baseline=process.argv[3]||null;
const src=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8');
let results=[];
for(const mode of ['Nsafe_Tpre','Nwound_Tpre','Nloss_Tpre']){
 const source=src.replace("const row=j('art/units/E05.json').shots[sid],sc=",
  `const base=j('art/catalog.json').shots[sid];const row={...base,...base.performances[${JSON.stringify(mode)}]},sc=`)
  .replace("'everyday':'trainee'","'everyday':(['denis','vera'].includes(person.role)?'patrol':'trainee')");
 const {setup,T}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
 let reference=null;
 for(const camera of 'MRKV'){
  const h=await setup('E08.T01.'+camera);
  if(!reference)reference=h.raw;
  else{assert.deepEqual(h.raw.actors,reference.actors);assert.deepEqual(h.raw.props,reference.props);}
  if(baseline){
   const f=path.join(baseline,path.basename(h.row.clip)),before=JSON.parse(fs.readFileSync(f));
   const a=structuredClone(h.raw);a.actors.adultb.hands.l=before.actors.adultb.hands.l;
   // The independently tested foreground release is not part of this test's
   // adultb/paper A/B control. Keep every other pose and all props exact.
   if(a.actors.asya.hands.l&&!before.actors.asya.hands.l)delete a.actors.asya.hands.l;
   if(mode!=='Nloss_Tpre')a.actors.nina.hands.l=before.actors.nina.hands.l;
   if(mode==='Nsafe_Tpre'&&a.actors.nina.hands.r&&!before.actors.nina.hands.r)delete a.actors.nina.hands.r;
   const tr=a.props.night_nina_page.transform,prior=before.props.night_nina_page.transform;
   assert.equal(tr.length,prior.length);
   for(let i=0;i<tr.length;i++){
    const turns=(tr[i][6]-prior[i][6])/360;
    assert.ok(Math.abs(turns-Math.round(turns))<1e-7,'same physical orientation at all keyed poses');
    if(i)assert.ok(Math.abs(tr[i][6]-tr[i-1][6])<27,'the leaf may not spin between adjacent keys');
   }
   for(let i=0;i<tr.length;i++)tr[i][6]=prior[i][6];
   assert.deepEqual(a,before,'only the free hand and whole-turn representations may change');
  }
  let min=180,minGap=10,maxGrip=0,frames=0;
  let bmax=0;
  for(let i=0;i<=70;i++){
   const t=54.5+i*.125;h.present(t);
   const p=armPair(h.actors.adultb);
   min=Math.min(min,p.left.elbowOpen);minGap=Math.min(minGap,p.palmSeparation);
   bmax=Math.max(bmax,p.left.wristFlex);
   if(mode!=='Nloss_Tpre'&&t>=56.6){
    const target=h.pt('night_nina_page',.061,-.028,-.004);
    maxGrip=Math.max(maxGrip,h.c.props.get('night_nina_page')?.courtEdge?opposingPadGap(h,'adultb',{T}):p.right.palm.distanceTo(target));
   }
   frames++;
  }
  assert.ok(min>=83&&minGap>=.245&&bmax<29,JSON.stringify({mode,camera,min,minGap,bmax}));
  assert.ok(maxGrip<.024,JSON.stringify({mode,camera,maxGrip}));
  h.present(57.87);const marked=armPair(h.actors.adultb);
  results.push({mode,camera,frames,min,minGap,bmax,maxGrip,elbowAtMarker:marked.left.elbowOpen});
 }
}
console.log(JSON.stringify(results));
