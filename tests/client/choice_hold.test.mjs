import {test} from 'node:test';
import assert from 'node:assert/strict';
import {ballotDisplay} from '../../client/core/choices.mjs';
const world=()=>({phase:'choice',paused:false,sceneTag:'t',sceneRev:4,self:{role:'vera',character:'vera'},decision:{key:'K',options:[{id:'one',label:'One'}]}}),base={prepared:true,offline:false,problem:false,relaying:false,shownKey:''};
test('only an already visible, unchanged role-permitted ballot can remain as an unconfirmed local draft during a short transport hold',()=>{
 const s=world(),b=ballotDisplay(s,base);assert.equal(b.locked,false);const same={...base,shownKey:b.sig};
 for(const reason of ['connection','loading','drift','recovery']){const h={...s,paused:true,pauseReasons:[reason]};assert.equal(ballotDisplay(h,base),null);assert.deepEqual(ballotDisplay(h,same),{sig:b.sig,locked:true});assert.equal(ballotDisplay({...h,sceneTag:'new'},same),null);assert.equal(ballotDisplay({...h,sceneRev:5},same),null);assert.equal(ballotDisplay({...h,self:{role:'denis'}},same),null);assert.equal(ballotDisplay({...h,self:{...s.self,character:'other'}},same),null);assert.equal(ballotDisplay({...h,decision:{...s.decision,options:[{id:'two',label:'New'}]}},same),null);}
 for(const reason of ['manual','media','background','unknown'])assert.equal(ballotDisplay({...s,paused:true,pauseReasons:['connection',reason]},same),null);
 assert.equal(ballotDisplay({...s,paused:true,pauseReasons:[]},same),null);
 for(const rows of [{decision:null},{self:{submitted:true}},{phase:'playing'},{decision:{...s.decision,waitPeerAudio:true}}])assert.equal(ballotDisplay({...s,...rows},same),null);
 for(const flags of [{offline:true},{problem:true},{relaying:true},{prepared:false}])assert.equal(ballotDisplay(s,{...same,...flags}),null);
});
