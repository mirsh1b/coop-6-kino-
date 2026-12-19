import {test} from 'node:test';import assert from 'node:assert/strict';import {invitationFor} from '../../client/core/lobby.mjs';
test('manual host invitation uses only an IPv4 and the bound actual port, never the default or loopback',()=>{
 assert.equal(invitationFor('26.12.45.90',49300),'http://26.12.45.90:49300/');assert.equal(invitationFor(' 192.168.10.2 ',3852),'http://192.168.10.2:3852/');
 for(const input of ['127.0.0.1','0.0.0.0','224.1.1.1','26.2.2.300','026.1.1.1','foo/bar','http://26.1.1.1','26.4.5.6:80'])assert.equal(invitationFor(input,3852),'');for(const port of [0,65536,null,'80'])assert.equal(invitationFor('26.1.1.1',port),'');
});
