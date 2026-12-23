import {test} from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';
const dir=new URL('../../assets/visual/clips/',import.meta.url),read=n=>JSON.parse(fs.readFileSync(new URL(n+'.json',dir)));
test('all three already seated riders keep their exact grounded foot targets through the held receiving-room roles and alternatives',()=>{
 const outgoing=read('ce02s03p06');const clips=[...Array.from({length:6},(_,i)=>'ce02s04p0'+(i+1)),...['k','r'].flatMap(b=>[1,2].map(n=>'ce02s04'+b+'p0'+n)),...Array.from({length:4},(_,i)=>'ce02s05p0'+(i+1))];
 for(const name of clips){const c=read(name);for(const r of ['portera','porterc','porterd'])for(const side of ['l','r']){const foot=c.actors[r].feet[side],target=outgoing.actors[r].feet[side].at(-1).slice(1);assert.equal(foot[0][0],0);assert.equal(foot.at(-1)[0],c.duration);for(const row of foot)assert.deepEqual(row.slice(1),target,name+' '+r+side+' moved on a stationary bed');}}
});
