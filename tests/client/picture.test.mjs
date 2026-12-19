import {test} from 'node:test';import assert from 'node:assert/strict';import {Picture,shotsAt} from '../../client/core/picture.mjs';
const stub=()=>({hidden:true});const data=()=>[{id:'a',atMs:0,durationMs:1000,kind:'stage',cameraId:'denis'},{id:'a2',atMs:0,durationMs:1000,kind:'stage',cameraId:'vera'},{id:'b',atMs:1000,durationMs:2000,kind:'stage',cameraId:'denis'}];
test('cut selection is half-open and decision holds the last physical shot',()=>{let s=data();assert.equal(shotsAt(s,1000,3000)[0].id,'b');assert.equal(shotsAt(s,3000,3000)[0].id,'b');assert.equal(shotsAt(s,-2,3000)[0].id,'a');});
test('independent selected camera samples the same physical time and only warmloads allowed descriptors',async()=>{const frames=[],pre=[],act=[];const p=new Picture({canvas:stub(),still:stub(),film:stub(),loader:async()=>({createStage:async()=>({preload:async d=>pre.push(d.shotId),prepare:async d=>act.push(d.shotId),draw:(t,x)=>{frames.push([t,x]);return true;}})})});
 await p.prepare({id:'s',durationMs:3000,shots:data()}, {role:'denis'});assert.deepEqual(pre,['a','a2','b']);p.draw(512,{playing:true});assert.equal(frames.at(-1)[0],512);assert.equal(p.cameras(512).length,2);p.nextCamera(512);p.draw(512,{playing:true});await Promise.resolve();await Promise.resolve();p.draw(525,{playing:true});assert.equal(frames.at(-1)[0],525);assert.equal(act.at(-1),'a2');
 await p.prepare({id:'s2',durationMs:3000,shots:data(),take:{id:'take',offsetMs:45000,totalMs:135000},cameraLock:true},{role:'vera'});p.draw(100,{waiting:true,idleMs:420});assert.equal(frames.at(-1)[1].takeTimeMs,45100);assert.equal(frames.at(-1)[1].idleMs,420);assert.deepEqual(p.cameras(100),[]);
});
test('invalid empty or unmapped production plans cannot claim loaded',async()=>{const p=new Picture({canvas:stub(),still:stub(),film:stub()});await assert.rejects(p.prepare({durationMs:3000,shots:[]},{role:'vera'}),/нет/);await assert.rejects(p.prepare({durationMs:1,shots:[{kind:'unknown',atMs:0,durationMs:1}]},{role:'vera'}),/тип/);});

test('a skipped stage frame cannot be acknowledged or counted as submitted',async()=>{let rendered=false;
 const canvas={hidden:false,width:800,height:450,dataset:{backend:'software'}};const p=new Picture({canvas,film:stub(),still:stub(),loader:async()=>({createStage:async()=>({preload:async()=>{},prepare:async()=>{},draw:()=>rendered})})});
 await p.prepare({id:'s',durationMs:3000,shots:data()},{role:'denis'});p.draw(554,{playing:true});assert.equal(p.presentation,null);rendered=true;p.draw(571,{playing:true});assert.deepEqual(p.presentation,{seq:1,ms:571,kind:'stage',width:800,height:450,backend:'software',dropped:0});rendered=false;p.draw(588,{playing:true});assert.equal(p.presentation,null);
});
test('archival offset is local to the authorized shot; it cannot overwrite present-world clocks',async()=>{
 const {visualTimeline}=await import('../../client/core/picture.mjs');const scene={id:'present'};
 const archive={frame:'archive',atMs:12000,durationMs:18000,sourceTakeId:'Q.T01',sourceOffsetMs:109000};
 assert.deepEqual(visualTimeline(scene,archive,13000,1000),{takeId:'Q.T01',takeTimeMs:110000,archive:true});assert.equal(visualTimeline(scene,archive,29999,17999).takeTimeMs,126999);
 assert.deepEqual(visualTimeline(scene,{...archive,frame:'live'},30000,0),{takeId:null,takeTimeMs:30000,archive:false});assert.equal(visualTimeline({take:{id:'K',offsetMs:45000}}, {frame:'bodycam'},1234,100).takeTimeMs,46234);
});
