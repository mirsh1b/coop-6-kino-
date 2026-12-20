import {test} from 'node:test';
import assert from 'node:assert/strict';
import {Screen} from '../../client/core/screen.mjs';
import {ChoiceDelivery} from '../../client/core/choices.mjs';
test('observe but never retry, unlock or override a real confirmation',async()=>{
 for(const mode of ['held','paused','connection','declined','accepted']){
  const m=new ChoiceDelivery();let calls=0;
  const screen={s:{sceneRev:4,decision:{key:'private key',options:[{id:'secret answer'}]}},key:'sig',selected:'secret answer',busy:false,voteMetrics:m,
   ballot:()=>({sig:'sig',locked:mode==='held'}),renderChoices(){},notice(){},action:async()=>{calls++;if(mode!=='accepted')throw Object.assign(Error('private'),{code:mode});}};
  await Screen.prototype.choose.call(screen);const d=m.snapshot();assert.equal(calls,mode==='held'?0:1);assert.equal(d.voteHandlers,1);
  assert.equal(d.voteStarted,calls);assert.equal(d[{held:'voteGuarded',paused:'votePaused',connection:'voteTransport',declined:'voteRejected',accepted:'voteAcked'}[mode]],1);
  assert.equal(screen.busy,false);assert.equal(Object.values(d).reduce((a,b)=>a+b),mode==='held'?2:3);assert.ok(!JSON.stringify(d).includes('secret'));
 }
});
