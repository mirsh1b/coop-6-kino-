import {test} from 'node:test';import assert from 'node:assert/strict';import {ChoiceInputPriority} from '../../client/core/input-priority.mjs';import {Picture} from '../../client/core/picture.mjs';
test('a normally responsive software client stays at ordinary cadence; a genuinely slow decision yields a bounded interval without leading to a click',()=>{
 const x=new ChoiceInputPriority();x.beat(100);x.submitted(100,111);x.beat(116);x.gesture(120);assert.equal(x.defer(123),false);
 x.beat(480);assert.equal(x.defer(481),true);assert.equal(x.defer(841),false);
 x.submitted(850,1030);x.gesture(1070);assert.equal(x.defer(1900),true);assert.equal(x.defer(1971),false);
 x.clear();assert.equal(x.defer(1110),false);
});
test('only an unchanged native-bounds software choice pose can yield; gameplay, hardware, a resized or lost surface always render',async()=>{
 const c={width:800,height:450,clientWidth:800,clientHeight:450,hidden:false,dataset:{stageBackend:'software'}},el={hidden:true};let runs=0,live=true;
 const p=new Picture({canvas:c,film:el,still:el,loader:async()=>({createStage:async()=>({preload:async()=>{},prepare:async()=>{},canRetainFrame:()=>live,draw:()=>{runs++;return true;}})})});
 await p.prepare({durationMs:1000,shots:[{id:'one',kind:'stage',atMs:0,durationMs:1000}]},{role:'vera'});
 const show=()=>p.draw(1000,{waiting:true,interactiveChoice:true,idleMs:runs*1000});show();
 const t=performance.now();p.inputPriority.submitted(t-420,t);show();assert.equal(runs,1);assert.equal(p.presentation,null);
 p.draw(900,{playing:true});assert.equal(runs,2);assert.equal(p.presentation.ms,900);
 show();p.inputPriority.submitted(t-420,performance.now());c.clientWidth=780;show();assert.equal(runs,4);
 live=false;show();assert.equal(runs,5);live=true;c.dataset.stageBackend='hardware';show();assert.equal(runs,6);
 c.dataset.stageBackend='software';show();p.inputPriority.submitted(t-420,performance.now());p.draw(1000,{waiting:true,interactiveChoice:false});assert.equal(runs,8);
});
