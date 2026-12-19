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
