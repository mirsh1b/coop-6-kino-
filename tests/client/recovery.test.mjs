import {test} from 'node:test';import assert from 'node:assert/strict';import {CatchUp} from '../../client/core/recovery.mjs';import {isNewer} from '../../client/core/net.mjs';
const rec={sceneRev:4,fromMs:8220,toMs:9600};
test('lost frames play from the last local displayed mark at 1x, never replay the partner',()=>{const c=new CatchUp();c.sync(rec,4,{rev:4,ms:8520},100);assert.equal(c.play(true,100),8520);assert.equal(c.play(true,400),8820);c.sync(rec,4,{rev:4,ms:8820},400);assert.equal(c.play(false,400),8820);assert.equal(c.play(false,8000),8820);c.play(true,8010);assert.equal(c.play(true,8450),9260);assert.equal(c.play(true,8900),9600);assert.equal(c.play(true,10000),9600);c.sync(null,4,null,10010);assert.ok(!c.active);});
test('malformed, former-seat and old-revision marks do not skip required frames',()=>{const c=new CatchUp();assert.ok(!c.sync({...rec,fromMs:10000},4,null,0));c.sync(rec,4,{rev:3,ms:50000},5);assert.equal(c.play(false,5),8220);c.sync(rec,7,{rev:7,ms:50000},6);assert.ok(!c.active);});
test('poll ordering uses local sends plus authoritative revisions, not a backwards wall clock',()=>{const old={protocol:1,self:{},sceneRev:4,rev:20,serverTimeMs:10000};assert.ok(isNewer(old,{...old,serverTimeMs:3000},200,100));assert.ok(!isNewer(old,{...old,serverTimeMs:11000},90,100));assert.ok(isNewer(old,{...old,rev:21,serverTimeMs:100},90,100));assert.ok(!isNewer(old,{...old,rev:19},1000,100));});

test('only a late actually witnessed frame of the same role-scoped projection floors replay; it never goes beyond the owed interval',()=>{
 const c=new CatchUp();c.sync(rec,4,null,0,'d');c.play(true,0);
 for(const mark of [null,{rev:3,scope:'d',ms:9000},{rev:4,scope:'v',ms:9000},{rev:4,scope:'d',ms:NaN}])c.witnessed(mark,'d',20);
 assert.equal(c.position(20),8240);c.witnessed({rev:4,scope:'d',ms:9000},'d',20);assert.equal(c.position(20),9000);
 assert.equal(c.position(100),9080);c.witnessed({rev:4,scope:'d',ms:8300},'d',100);assert.equal(c.position(100),9080);
 c.witnessed({rev:4,scope:'d',ms:9900},'d',101);assert.equal(c.position(101),9600);
});

test('a revoked catch-up freezes when the state arrives, not at a delayed frame, then replays the rest at 1x',()=>{
 const c=new CatchUp(),r={sceneRev:4,fromMs:9494,toMs:11881,ready:true},ack={rev:4,ms:9494};
 c.sync(r,4,ack,100);assert.equal(c.play(true,100),9494);assert.equal(c.play(true,225),9619);
 c.sync({...r,ready:false},4,ack,250); // arrives between compositor callbacks
 assert.equal(c.play(false,1950),9644,'1.7s of forbidden wall time is not film');
 c.sync(r,4,ack,2275);assert.equal(c.play(true,2300),9644);assert.equal(c.play(true,2500),9844);
 assert.equal(ack.ms,9494,'scheduling is never a presentation receipt');
});
test('revoke and regrant before a single compositor beat cannot silently finish the whole missing interval',()=>{
 const c=new CatchUp(),r={sceneRev:4,fromMs:7100,toMs:9481,ready:true};
 c.sync(r,4,null,0);c.play(true,0);c.sync({...r,ready:false},4,null,125);
 c.sync(r,4,null,2700);assert.equal(c.play(true,2800),7225);assert.equal(c.play(true,2900),7325);
 assert.equal(c.play(true,5156),9481);assert.equal(c.position(6000),9481);
});
