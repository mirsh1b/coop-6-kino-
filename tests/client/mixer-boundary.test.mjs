import {test} from 'node:test';import assert from 'node:assert/strict';
import {SceneMixer} from '../../client/core/mixer.mjs';
import {TakeBed} from '../../client/core/take-bed.mjs';
function harness(){const starts=[],stops=[],src=[],ctx={state:'running',currentTime:3,destination:{},createGain(){return {gain:{value:0,setTargetAtTime(){}},connect(){},disconnect(){}};},createBufferSource(){let s={playbackRate:{value:1,setTargetAtTime(){}},connect(){},disconnect(){},start(...a){starts.push(a);},stop(...a){stops.push(a);}};src.push(s);return s;}};return {ctx,starts,stops,src};}
function mixed(h,cues){const m=new SceneMixer({context:h.ctx,base:'http://127.0.0.1/'});m.ready=true;m.initialized=true;m.key='rev:seat';m.sends={radio:{gain:{setTargetAtTime(){}}},speech:{gain:{setTargetAtTime(){}}},ambience:{gain:{setTargetAtTime(){}}}};m.cues=cues;for(const c of cues)m.cache.set(c.url,{buffer:{duration:6}});return m;}
const cues=[{id:'one',atMs:1000,durationMs:6000,url:'/e/role_only',bus:'radio'},{id:'next',atMs:1800,durationMs:500,url:'/e/another',bus:'speech'}];
test('recovering source is limited in AudioContext samples even if rAF/JS will not return in time',()=>{const h=harness(),m=mixed(h,cues);
 m.update(1250,true,1,{untilMs:1600});assert.equal(h.starts.length,1);assert.deepEqual(h.starts[0],[3,.25,.35]);
 h.ctx.currentTime=16;h.src[0].onended();m.update(1250,true,1,{untilMs:1600});assert.equal(h.starts.length,1);assert.equal(m.heard.get('one@1000'),.6);
 // A later extended grant plays the exact unheard suffix; a future private cue is never pre-armed outside the old grant.
 m.update(1600,true,1,{untilMs:2200});assert.deepEqual(h.starts[1],[16,.6,.6]);assert.deepEqual(h.starts[2],[16.2,0,.4]);
});
test('shrinking an unbounded interval cancels queued later cues without marking them heard',()=>{const h=harness(),m=mixed(h,cues);m.update(990,true);assert.equal(h.starts.length,2);
 h.ctx.currentTime=3.12;m.update(1110,true,1,{untilMs:1200});assert.equal(h.starts.length,3);assert.equal(m.heard.has('next@1800'),false);assert.equal(h.starts[2][2]+h.starts[2][1],.2);
 h.ctx.currentTime=14;h.src[2].onended();m.update(1100,false);m.update(1200,true);assert.equal(h.starts.length,5);assert.equal(h.starts[3][1],.2);
});
test('bounded recovery cuts even a long authorized loop, preserving its phase only through the stop sample',()=>{const h=harness(),m={context:h.ctx,ready:true,sends:{ambience:{}}},b=new TakeBed(m);
 b.grant({id:'B13',offsetMs:45000},{fxId:'FX.11'},'owner');b.charge({duration:135},135000);b.run(true,0,{key:'r9:1600',ms:350});
 assert.equal(h.stops[0][0],3.35);h.ctx.currentTime=15;assert.equal(Math.round(b.phase),45350);h.src[0].onended();
 b.run(true,0,{key:'r9:1600',ms:350});assert.equal(h.starts.length,1);b.run(true);assert.equal(h.starts.length,2);assert.ok(Math.abs(h.starts[1][1]-45.35)<1e-8);
});
