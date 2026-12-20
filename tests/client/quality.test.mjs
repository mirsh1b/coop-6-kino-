import {test} from 'node:test';
import assert from 'node:assert/strict';
import {GRAPHICS_PROFILE,highQualityError} from '../../client/core/quality.mjs';
import {Picture} from '../../client/core/picture.mjs';

test('room controls and old preferences cannot lower the retail stage; one stage survives a continuous take',async()=>{
 const node=()=>({dataset:{graphicsQuality:'compat'},hidden:false});
 const canvas=node(),created=[];
 const picture=new Picture({canvas,still:node(),film:node(),quality:()=> 'compat',loader:async()=>({createStage:async c=>{created.push(c.dataset.graphicsQuality);return {preload:async()=>{},prepare:async()=>{},draw:()=>true};}})});
 const scene=(id,offsetMs)=>({id,durationMs:1000,take:{id:'K',offsetMs,totalMs:2000},shots:[{id:id+'.P',atMs:0,durationMs:1000,kind:'stage'}]});
 await picture.prepare(scene('first',0),{role:'denis'});await picture.prepare(scene('second',1000),{role:'vera'});
 assert.equal(GRAPHICS_PROFILE,'high');assert.deepEqual(created,['high']);
});
test('renderer creation errors must give a WebGL 2 remedy, never conflate a missing asset with that error',()=>{
 assert.match(highQualityError({code:'high-context'}),/WebGL 2/);assert.equal(highQualityError(Error('private asset not loaded')),null);
});
