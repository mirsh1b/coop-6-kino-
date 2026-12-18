import {test} from 'node:test';import assert from 'node:assert/strict';import {presentation} from '../../client/core/inserts.mjs';
test('only explicitly projected inert strings become a cinematic insert',()=>{assert.equal(presentation({frame:'phone'}),null);assert.equal(presentation({insert:{kind:'alternate-menu',lines:['a']}}),null);
 assert.deepEqual(presentation({id:'s',insert:{kind:'credits',title:'Результат смены',lines:['Текущая запись',null,{hidden:true},''],future:['другой исход']}}),{kind:'credits',title:'Результат смены',lines:['Текущая запись']});});
