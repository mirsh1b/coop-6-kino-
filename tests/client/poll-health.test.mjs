import {test} from 'node:test';import assert from 'node:assert/strict';import {PollHealth,PreflightTelemetry} from '../../client/core/poll-health.mjs';
test('local W001 probe distinguishes omitted cursor, failed request and late display without private URL data',()=>{let t=100;const h=new PollHealth(()=>t);const first=h.open('fresh=1&relay=1');t=150;h.finish(first,'ok');const p=h.open('rev=3&playedMs=912&seen=SECRET&recover=1');t=181;const open=h.read({lastBeatAt:178,lastShownAt:170,renderAck:{rev:3,ms:912}});assert.equal(open.pending.ms,31);assert.equal(open.display.rafAgeMs,3);assert.equal(open.display.ack,912);h.finish(p,'timeout');const q=h.read({});assert.equal(q.recent[0].fresh,true);assert.equal(q.recent[1].outcome,'timeout');assert.equal(q.pending,null);assert.ok(!JSON.stringify(q).includes('SECRET'));for(let i=0;i<50;i++)h.finish(h.open('relay=1'),'ok');assert.equal(h.read({}).recent.length,16);});
test('cold and repeat preflight costs/reset reasons remain distinct; a stale/hidden/no-audio ticket is never counted as accepted',()=>{
 const m=new PreflightTelemetry();m.draw(true,12.7);m.considered({rev:1,afterBeat:false},1,true,true,true);m.considered({rev:1,afterBeat:true},1,true,true,true);
 m.reset('lost',true);m.reset('load',false);m.draw(true,49);m.draw(false,17);
 m.considered(null,1,true,true,true);m.considered({rev:1,afterBeat:true},2,true,true,true);m.considered({rev:1,afterBeat:true},1,true,false,true);m.considered({rev:1,afterBeat:true},1,true,true,false);
 const s=new PollHealth(()=>9).read({preflightMetrics:m}).display;
 for(const [k,v] of Object.entries({pfFirstCalls:1,pfRepeatCalls:2,pfFirstNew:1,pfRepeatNew:1,pfFirstMaxMs:13,pfRepeatMaxMs:49,pfLostResets:1,pfLoadResets:1,pfLostHadZero:1,pfLoadHadZero:0,pfAccepted:1,pfWaitBeat:1,pfCovered:1,pfStale:1,pfMuted:1,pfNoTicket:1}))assert.equal(s[k],v,k);
 assert.equal(new PreflightTelemetry().snapshot().pfAccepted,0);
});

test('actual catch-up clock is kept separate from preflight, physical submit and confirmed receipts',()=>{
 const h=new PollHealth(()=>77),p={catchUp:{active:true,position:t=>t+100,hi:1926},picture:{lastSubmitted:{time:127,shot:'private'}},firstPresented:{ms:77,scope:'hidden'},renderAck:{ms:15}};
 const d=h.read(p).display;assert.deepEqual([d.catchUpMs,d.catchUpEndMs,d.stageSubmitMs,d.preflightWitnessMs,d.ack],[177,1926,127,77,15]);
 p.catchUp.active=false;assert.equal(h.read(p).display.catchUpMs,null);assert.equal(h.read({}).display.stageSubmitMs,null);assert.ok(!JSON.stringify(d).includes('private'));
});

test('short state deadlines and retry flags are numeric, bounded and do not include private input',()=>{
 const h=new PollHealth(()=>0),entry=h.open('seen=do-not-log',{deadlineMs:287,retry:false});
 assert.equal(entry.deadlineMs,287);assert.equal(entry.retry,false);h.finish(entry,'timeout');
 const retried=h.open('ackTag=do-not-log',{deadlineMs:400,retry:true});
 assert.equal(retried.retry,true);assert.equal(h.read({}).pending.deadlineMs,400);
 assert.equal(h.read({}).recent[0].deadlineMs,287);assert.ok(!JSON.stringify(h.read({})).includes('do-not-log'));
});

test('native pair observers can distinguish an actual host pause from a quiet moving frame',()=>{
 const h=new PollHealth(()=>0);
 assert.equal(h.read({s:{phase:'playing',paused:false}}).display.paused,false);
 assert.equal(h.read({s:{phase:'playing',paused:true}}).display.paused,true);
});
