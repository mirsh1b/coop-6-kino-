import test from 'node:test';import assert from 'node:assert/strict';
import {SceneMixer} from '../../client/core/mixer.mjs';
const roleA='/media/own-a',base='http://127.0.0.1:5200/';
const apr=n=>assert.ok(Math.abs(n)<.00001);
test('radio returning from a held frame resumes only its granted suffix, lips use the same subrange',async()=>{
 const started=[],ctx={state:'running',currentTime:3,destination:{},createGain(){return {gain:{value:0,setTargetAtTime(){}},connect(){},disconnect(){}};},createBufferSource(){return {playbackRate:{value:1},connect(){},disconnect(){},stop(){},start(...a){started.push(a)}};}};
 const m=new SceneMixer({context:ctx,base});m.ready=true;m.key='E07';m.sends.radio={};
 const cue={id:'return',atMs:28095,bus:'radio',url:roleA,sampleOffsetMs:5600,durationMs:5099,speaker:'g05'};
 m.cues=[cue];const bins=new Float32Array(400);bins.fill(.81,210);m.cache.set(roleA,{buffer:{duration:10.69858},stepMs:25,bins});
 m.update(28095,true);apr(started[0][1]-5.6);apr(started[0][2]-5.09858);apr(m.expression().mouth-.81);
 ctx.currentTime=3.60;m.stop();apr(m.heard.get('return@28095')-.6);
 ctx.currentTime=4;m.update(28495,true);apr(started[1][1]-6.2);apr(started[1][0]-4.2);apr(started[1][2]-4.49858);
 m.stop();m.heard.clear();m.update(28095,true,1,{untilMs:28295});apr(started.at(-1)[1]-5.6);apr(started.at(-1)[2]-.2);
});
