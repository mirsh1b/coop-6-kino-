import test from 'node:test';import assert from 'node:assert/strict';import {Picture} from '../../client/core/picture.mjs';
function make(role,order,lock=false){
 const stub=()=>({hidden:true});const p=new Picture({canvas:stub(),film:stub(),still:stub()});
 p.pose={role};p.scene={durationMs:53000,cameraLock:lock,shots:order};return p;}
const row=(id,cameraId,atMs=0,durationMs=39000)=>({id,frame:'bodycam',cameraId,atMs,durationMs,kind:'stage'});
for(const [role,id] of [['denis','hq-timur'],['vera','hq-asya']]){
 test(role+': assigned remote bodycam wins regardless of catalog order, without forbidding voluntary switch',()=>{
  const foreign=row('E07.S04.P90','cam-asya'),own=row('E07.S04.P01.HQ',id,0,24000),later=row('E07.S04.P05.HQ',id,24000,15000),end=row('E07.S04.P07.HQ',id,39000,14000);
  for(const order of [[foreign,own,later,end],[end,later,own,foreign]]){
   const p=make(role,order);assert.equal(p.pick(0),own);assert.equal(p.pick(24500),later);
   p.nextCamera(0);assert.equal(p.pick(18000),foreign);assert.equal(p.pick(24500),foreign);assert.equal(p.pick(42000),end);
   p.nextCamera(25000);assert.equal(p.pick(25000),later);
   const locked=make(role,order,true);locked.nextCamera(500);assert.equal(locked.pick(500),own);
  }
  const ordinary=row('E07.S04.P01',role);assert.equal(make(role,[foreign,ordinary]).pick(200),ordinary);
  const decoy=row('camera.HQ','cam-extra');assert.equal(make(role,[foreign,decoy]).pick(200),foreign);
  assert.equal(make(role,[foreign]).pick(200),foreign);
 });
}
