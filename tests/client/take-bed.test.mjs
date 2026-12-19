import {test} from 'node:test';import assert from 'node:assert/strict';import {TakeBed,scopedBed} from '../../client/core/take-bed.mjs';
const take={id:'Q.T01',offsetMs:0,totalMs:135000}, cue={id:'x',fxId:'FX.11',holdBed:true,loop:true,bus:'ambience',url:'/media/a'};
function kit(){const starts=[];const m={ready:true,sends:{ambience:{}},context:{state:'running',currentTime:12,createBufferSource:()=>({connect(){},disconnect(){},stop(){},start(t,off){starts.push(off);}})}};return {m,h:new TakeBed(m),starts};}
test('only one currently permitted non-verbal bed on a timed take can persist',()=>{assert.equal(scopedBed(take,[cue]),cue);for(const cues of [[{...cue,lineId:'private'}],[{...cue,bus:'radio'}],[{...cue,holdBed:false}],[cue,cue]])assert.equal(scopedBed(take,cues),null);assert.equal(scopedBed(null,[cue]),null);});
test('135s take does not restart at either vote or edit; 40s extra discussion advances real bed only',()=>{
 const {m,h,starts}=kit();h.grant(take,cue,'seat-A');h.charge({duration:135},take.totalMs);h.align({id:take.id,activeMs:0});h.run(true);m.context.currentTime+=45;h.run(true);m.context.currentTime+=40;h.run(true);h.grant({...take,offsetMs:45000},{...cue,url:'/media/renewed'},'seat-A');assert.equal(h.phase,85000);h.run(true);m.context.currentTime+=45;h.run(true);h.grant({...take,offsetMs:90000},cue,'seat-A');h.run(true);assert.deepEqual(starts,[0]);assert.equal(h.phase,130000);
 h.run(false);m.context.currentTime+=10;assert.equal(h.phase,130000);h.align({id:take.id,activeMs:130001});h.run(true);assert.equal(starts.length,2);assert.ok(Math.abs(starts[1]-130.001)<.000001);h.grant(null,null,'seat-A');assert.equal(h.buffer,null);assert.equal(h.id,null);
});
test('rejoin at common active time and a different permitted bed preserve phase, never the old perspective',()=>{
 const {m,h,starts}=kit();h.grant({...take,offsetMs:90000},cue,'A');h.charge({duration:135},135000);h.align({id:take.id,activeMs:155000});h.run(true);assert.deepEqual(starts,[20]);m.context.currentTime+=.3;h.grant(take,{...cue,fxId:'FX.10'},'A');assert.equal(h.source,null);assert.equal(h.buffer,null);h.charge({duration:135},135000);h.run(true);assert.ok(Math.abs(starts[1]-20.3)<1e-5);
 h.grant({...take,offsetMs:45000},cue,'B');assert.equal(h.phase,45000);assert.equal(h.buffer,null);assert.throws(()=>h.charge({duration:120},135000),/Длина/);
});
