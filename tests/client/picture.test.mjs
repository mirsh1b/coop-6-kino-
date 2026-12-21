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

test('both player views use the present or historical uniform projected for each visible actor, independent of geometry cache',async()=>{for(const role of ['denis','vera']){const submitted=[];const p=new Picture({canvas:stub(),still:stub(),film:stub(),loader:async()=>({createStage:async()=>({preload:async()=>{},prepare:async d=>submitted.push(d.cast.map(a=>[a.role,a.uniformTier])),draw:()=>true})})});for(const [i,tier] of ['trainee','patrol','elite','trainee'].entries()){const cast=['denis','vera'].map(role=>({role,modelKey:'persistent-'+role,uniformTier:tier}));await p.prepare({id:'rank-'+i,durationMs:1000,shots:[{id:'p',atMs:0,durationMs:1000,kind:'stage',frame:i===3?'archive':'live',cameraId:role,visual:{modelKey:'same-room',cast}}]},{role,character:role});assert.deepEqual(submitted.at(-1),[['denis',tier],['vera',tier]]);}assert.equal(submitted.length,4);}});

test('an acknowledged frozen High pose is retained without another submit or fabricated receipt; changed shot, sample, expression, viewport and idle still render',async()=>{
 const canvas={hidden:false,width:480,height:270,clientWidth:480,clientHeight:270,dataset:{}};let sends=0,valid=true;
 const p=new Picture({canvas,film:stub(),still:stub(),loader:async()=>({createStage:async()=>({preload:async()=>{},prepare:async()=>{},draw:()=>{sends++;return true},canRetainFrame:()=>valid})})});
 const base={durationMs:1000,shots:[{id:'one',kind:'stage',atMs:0,durationMs:1000}]};
 await p.prepare(base,{role:'denis'});p.draw(0,{forceFinalFrame:true});assert.equal(p.presentation.ms,0);
 for(let i=0;i<80;i++)p.draw(0,{retainShown:true});assert.equal(p.presentation,null);assert.equal(sends,1);
 p.draw(0,{retainShown:false,forceFinalFrame:true});assert.equal(sends,2);
 p.draw(998,{retainShown:true,playing:true});assert.equal(sends,3);p.draw(1000,{retainShown:true,playing:true});assert.equal(sends,4);
 p.draw(1000,{retainShown:true,playing:true});assert.equal(p.presentation,null);assert.equal(sends,4);
 p.draw(1000,{retainShown:true,waiting:true,idleMs:40});assert.equal(sends,5);p.draw(1000,{retainShown:true,playing:true});assert.equal(sends,6);
 p.draw(1000,{retainShown:true,speaker:'vera',mouth:.65});assert.equal(sends,7);
 canvas.clientWidth=720;p.draw(1000,{retainShown:true,speaker:'vera',mouth:.65});assert.equal(sends,8);
 valid=false;p.draw(1000,{retainShown:true,speaker:'vera',mouth:.65});assert.equal(sends,9);
 valid=true;await p.prepare({...base,shots:[{...base.shots[0],id:'two'}]},{role:'vera'});p.draw(1000,{retainShown:true});assert.equal(sends,10);
 canvas.width=0;p.draw(900,{playing:true});assert.equal(p.presentation,null);
});

test('an ineligible, unchanged physical pause does not resubmit or stamp; resume and terminal recovery still require a real draw',async()=>{
 let submits=0;const canvas=stub();canvas.width=1280;canvas.height=720;canvas.clientWidth=1280;canvas.clientHeight=720;const p=new Picture({canvas,still:stub(),film:stub(),loader:async()=>({createStage:async()=>({preload:async()=>{},prepare:async()=>{},draw:()=>{submits++;return true;},canRetainFrame:()=>true})})});
 const scene={id:'pause',durationMs:1000,shots:[{id:'one',atMs:0,durationMs:1000,kind:'stage',visual:{modelUrl:'./set',cast:[]}}]};await p.prepare(scene,{role:'denis'});p.draw(175,{});const seq=p.sequence;for(let i=0;i<80;i++)p.draw(175,{inactiveFreeze:true});assert.equal(submits,1);assert.equal(p.sequence,seq);assert.equal(p.presentation,null);
 p.draw(175,{playing:true});assert.equal(submits,2);assert.ok(p.presentation);p.draw(175,{inactiveFreeze:true,forceFinalFrame:true});assert.equal(submits,3);p.draw(200,{inactiveFreeze:true});assert.equal(submits,4);canvas.width=960;p.draw(200,{inactiveFreeze:true});assert.equal(submits,5);p.draw(200,{inactiveFreeze:true,speaker:'vera',mouth:.2});assert.equal(submits,6);
});

test('a preflight at the catch-up endpoint is not an in-play receipt: submit it again, witness it, and only then retain',async()=>{
 const {mayRetainPose,promotePresentation}=await import('../../client/core/display-gate.mjs');
 let submits=0;const canvas={hidden:false,width:800,height:450,clientWidth:800,clientHeight:450,dataset:{}};
 const p=new Picture({canvas,film:stub(),still:stub(),loader:async()=>({createStage:async()=>({preload:async()=>{},prepare:async()=>{},draw:()=>{submits++;return true},canRetainFrame:()=>true})})});
 await p.prepare({durationMs:6000,shots:[{id:'one',kind:'stage',atMs:0,durationMs:6000}]},{role:'denis'});
 const rev=19,scope='same-seat',target=1926;let ack={rev,scope,ms:15};
 p.draw(target,{forceFinalFrame:true});const first={rev,scope,ms:p.presentation.ms};
 assert.equal(mayRetainPose(ack,first,rev,scope,target),true); // ordinary stationary preflight remains cheap
 const recover=()=>p.draw(target,{retainShown:mayRetainPose(ack,first,rev,scope,target,true),forceFinalFrame:true});
 recover();assert.equal(submits,2);const pending={rev,scope,ms:p.presentation.ms};
 assert.equal(promotePresentation(pending,rev,{covered:true}),null);assert.equal(ack.ms,15);
 ack=promotePresentation(pending,rev);assert.equal(ack.ms,target);
 recover();assert.equal(p.presentation,null);assert.equal(submits,2);
});
