import test from 'node:test';
import assert from 'node:assert/strict';
import {presentation} from '../../client/core/inserts.mjs';

const rows = statistics => presentation({frame: 'credits', insert: {
  kind: 'credits', page: 'after', lines: [], statistics
}})?.grid?.rows;

test('earned service merits remain visible after a role transfer', () => {
  for (const [kind,label] of [['humane','Человечность'],['command','Командование']]) {
    const stats = {afterTransferDecisions:4, afterTransfer:{[kind]:1}};
    assert.deepEqual(rows(stats), [['Принято решений','4'],[label,'1']]);
  }
});

test('only earned, allowed after-transfer counts reach that page', () => {
  const stats = {afterTransferDecisions:4,
    afterTransfer:{cover:1,humane:0,command:2,privateMark:5},
    self:{humane:91},both:{command:12}};
  assert.deepEqual(rows(stats), [
    ['Принято решений','4'],['Взаимные прикрытия','1'],['Командование','2']
  ]);
  assert.equal(rows({...stats,afterTransferDecisions:0}), undefined);
});
