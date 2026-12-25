import {test} from 'node:test';
import assert from 'node:assert/strict';
import {PollCadence} from '../../client/core/poll-cadence.mjs';
import {SPEECH_FRESH_MS} from '../../client/core/mixer.mjs';

const play = {phase:'playing', sceneRev:1, scene:{durationMs:6000}, elapsedMs:1000, self:{}, pauseReasons:[]};

test('a late successful poll does not pay another complete poll period', () => {
  const c = new PollCadence();
  assert.equal(c.next(play, 100, 110), 260);
  const latency = 925, delay = c.next(play, 1000, 1000 + latency);
  assert.ok(delay >= 32); // leave room for frames; no immediate retry or burst
  assert.ok(latency + delay < SPEECH_FRESH_MS);
  assert.ok(latency + 270 > SPEECH_FRESH_MS); // the old false shared pause
});

test('both ready / GO and the cut tail get short bounded handoffs, never permanent fast polls', () => {
  const c = new PollCadence(), next = (s,t) => c.next(s,t,t+3);
  assert.equal(next({...play,phase:'loading',self:{needsLoad:true}},0),267);
  const ready={...play,phase:'loading',paused:true,pauseReasons:['loading']};
  assert.equal(next(ready,1),87);
  assert.equal(next(ready,2000),267); // slow peer is allowed to stay unready
  assert.equal(next({...ready,startPlan:{stage:'offer'}},2200),87);
  assert.equal(next({...ready,startPlan:{stage:'go'}},2300),87);
  assert.equal(next(play,2400),267);
  const tail={...play,elapsedMs:5995,endBarrier:true};
  assert.equal(next(tail,8000),87); assert.equal(next(tail,10000),267);
  assert.equal(next({...tail,sceneRev:2},10100),87);
});

test('a true pause, disconnect, choice or lobby does not flood the host', () => {
  const c=new PollCadence();
  const tail={...play,elapsedMs:6000,endBarrier:true};
  assert.equal(c.next(tail,0,1000,true),270);
  for(const reason of ['manual','media','connection','background','drift','recovery'])
    assert.equal(c.next({...tail,paused:true,pauseReasons:[reason]},1000,1010),260);
  assert.equal(c.next({...tail,phase:'choice'},2000,2010),260);
  assert.equal(c.next(null,0,1000),530);
  assert.equal(c.next({phase:'lobby'},0,1000),530);
});
