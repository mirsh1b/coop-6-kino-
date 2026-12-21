import {test} from 'node:test';import assert from 'node:assert/strict';import {presentation} from '../../client/core/inserts.mjs';
test('only explicitly projected inert strings become a cinematic insert',()=>{assert.equal(presentation({frame:'phone'}),null);assert.equal(presentation({insert:{kind:'alternate-menu',lines:['a']}}),null);
 assert.deepEqual(presentation({id:'s',insert:{kind:'credits',title:'Результат смены',lines:['Текущая запись',null,{hidden:true},''],future:['другой исход']}}),{kind:'credits',title:'Результат смены',lines:['Текущая запись']});});
test('current credit page distinguishes personal, joint and total events and never prints another ledger',()=>{
 const s={self:{rescue:2,loss:1,lie:2},both:{rescue:1,loss:0,cover:3},total:{rescue:18,loss:9},afterTransferDecisions:6,afterTransfer:{breach:2},commendations:{humane:'both',command:'vera'},other:{unreleasedSecret:9}};
 const get=(page,stats=s,frame='credits')=>presentation({frame,insert:{kind:'credits',page,lines:[],statistics:stats,pseudonym:'Надёжный'}});
 const a=get('personal');assert.deepEqual(a.grid.rows[0],['Спасено людей','2','1']);assert.equal(a.grid.note,'Ваш позывной: Надёжный');assert.equal(a.grid.rows[4][1],'2');assert.ok(!JSON.stringify(a).includes('18'));
 assert.equal(get('team').grid.rows.length,2);assert.deepEqual(get('team').grid.rows[0],['Спасено людей','18','1']);assert.deepEqual(get('merit').grid.rows,[['Человечность','Оба напарника'],['Командование','Вера']]);
 assert.deepEqual(get('after').grid.rows,[['Принято решений','6'],['Нарушено приказов','2']]);assert.ok(!get('after',{afterTransferDecisions:0}).grid);assert.ok(!get('merit',s,'phone').grid);assert.ok(!get('unplayed').grid);assert.ok(!JSON.stringify(get('personal')).includes('unreleasedSecret'));
});

test('phone receives only four bounded lens-local coordinates; other views and malformed boxes have no permission',async()=>{
 const {safeZone}=await import('../../client/core/inserts.mjs');const z=[.04,.17,.22,.38];assert.deepEqual(safeZone(z),z);
 for(const s of [null,[],[0,.1,.2,9],[.9,.2,.3,.2],[0,0,.4,.4],['.04',.17,.2,.3],[0,.1,NaN,.2],[0,.1,.2,.3,1]])assert.equal(safeZone(s),null);
 assert.deepEqual(presentation({frame:'phone',insert:{kind:'phone',lines:[],safeZone:z}}).safeZone,z);
 assert.equal(presentation({frame:'credits',insert:{kind:'credits',lines:[],safeZone:z}}).safeZone,undefined);
});


test('hold may retain only the same witnessed, already authorized credit card',async()=>{
 const {retainCredit,Inserts}=await import('../../client/core/inserts.mjs');const shot={frame:'credits',insert:{kind:'credits'},atMs:14000,durationMs:7000},cursor={ms:16372,rev:63,scope:'this-role'};
 const check=(s,p,c,r=63,t='this-role')=>retainCredit(s,p,c,r,t);
 assert.equal(check(shot,shot,cursor),true);
 for(const row of [[{...shot},shot,cursor],[shot,shot,{...cursor,ms:13999}],[shot,shot,{...cursor,ms:21000}],[shot,shot,cursor,64],[shot,shot,cursor,63,'other-role'],[shot,shot,null],[{},null,cursor]])assert.equal(check(...row),false);
 const node={key:'prior',lastShot:shot,el:{hidden:false},clear(){this.key='';}};
 // A hold never constructs new content. The exact already-displayed DOM stays;
 // an advanced shot (even an equal-looking card) is cleared instead.
 Inserts.prototype.draw.call(node,shot,true,{cursor,rev:63,scope:'this-role'});assert.equal(node.key,'prior');
 Inserts.prototype.draw.call(node,{...shot},true,{cursor,rev:63,scope:'this-role'});assert.equal(node.key,'');
});
