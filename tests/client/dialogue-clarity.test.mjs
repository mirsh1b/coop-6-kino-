import test from 'node:test';
import assert from 'node:assert/strict';
import {connectDialogueBus, dialogueInput} from '../../client/core/dialogue-clarity.mjs';
function kit(){const gain=()=>({gain:{value:1},out:null,connect(other){this.out=other;}});return {context:{createGain:gain,createBiquadFilter:()=>({...gain(),frequency:{},Q:{}})},sends:{speech:gain(),radio:gain(),ambience:gain()}};}
test('presence is on dialogue channels only, ahead of the common master, and not a look-ahead processor',()=>{
 const m=kit(),master={};for(const [bus,node] of Object.entries(m.sends))connectDialogueBus(m.context,node,master,bus);
 assert.equal(m.sends.ambience.out,master);for(const bus of ['speech','radio']){
 const a=m.sends[bus].out,b=a.out;assert.equal(a.type,'peaking');assert.ok(a.frequency.value<500&&a.gain.value<0);
 assert.equal(b.type,'peaking');assert.ok(b.frequency.value>1900&&b.gain.value>0);assert.equal(b.out,master);}
 assert.ok(m.sends.radio.out.out.gain.value<m.sends.speech.out.out.gain.value);
});
test('bounded, per-recording gain is reused across restarts without sharing any audio; silence and FX bypass it',()=>{
 const m=kit(),original=m.sends.speech,c={dialogueTrimDb:1.6};
 const g=dialogueInput(m,c,'speech');assert.equal(g.out,original);assert.equal(g.gain.value,10**(.08));
 assert.equal(dialogueInput(m,c,'speech'),g);assert.notEqual(dialogueInput(m,c,'radio'),g);
 for(const val of [undefined,0,Infinity,NaN,'1'])assert.equal(dialogueInput(m,{dialogueTrimDb:val},'speech'),original);
 assert.equal(dialogueInput(m,c,'ambience'),m.sends.ambience);
 assert.equal(dialogueInput(m,{dialogueTrimDb:1000},'radio').gain.value,10**(.125));assert.equal(m.dialogueTrims.size,3);
});
