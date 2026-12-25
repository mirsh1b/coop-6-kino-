import test from 'node:test';
import assert from 'node:assert/strict';
import {stageCadence,stageRaster} from '../../assets/visual/stage_space.mjs';
import {stageTransfers} from '../../assets/visual/stage_retirement.mjs';
import {ChoiceInputPriority} from '../../client/core/input-priority.mjs';
import {Picture} from '../../client/core/picture.mjs';
import {bindRasterMode} from '../../client/core/quality.mjs';

test('sample the film and choice idles at authored cadence independent of display refresh',()=>{
 for(const hz of [50,60,75,120,144]){
  for(const waiting of [false,true]){
   const due=stageCadence(),clip={};let draws=0;
   for(let i=0;i<2*hz;i++){const t=1000*i/hz;
    if(due(clip,waiting?24000:t,{waiting,idleMs:waiting?t:0,finalFrame:waiting},t))draws++;
   }
   assert.ok(Math.abs(draws-60)<=1,`${hz} Hz, waiting=${waiting}: ${draws} actual draws in 2s`);
  }
 }
});

test('first idle, seek, new shot and exact non-idle receipt never wait for the cadence budget',()=>{
 const due=stageCadence(),a={},b={};
 assert.equal(due(a,990,{},0),true);
 assert.equal(due(a,993,{},3),false);
 assert.equal(due(a,1000,{finalFrame:true},10),true);
 assert.equal(due(a,1000,{waiting:true,finalFrame:true},11),true);
 assert.equal(due(a,1000,{waiting:true,finalFrame:true,idleMs:5},16),false);
 assert.equal(due(a,1000,{finalFrame:true},17),true);
 assert.equal(due(a,400,{},20),true);
 assert.equal(due(b,400,{},21),true);
});

test('slow compositor beats and frequent gestures cannot starve the same choice pose forever',()=>{
 const x=new ChoiceInputPriority();x.beat(0);x.submitted(0,200);
 for(const t of [210,410,610,810,1010,1199]){x.beat(t);x.gesture(t);assert.equal(x.defer(t),true);}
 x.beat(1200);x.gesture(1200);assert.equal(x.defer(1200),false);
 x.submitted(1200,1260);assert.equal(x.defer(1270),true);
});

test('only two projected stages warm concurrently, shared readiness waits for the last, and a new scene drops queued tickets',async()=>{
 const starts=[],active=[],prepared=[];
 const p=new Picture({canvas:{dataset:{}},still:{},film:{},loader:async()=>({createStage:async()=>({
  preload:ticket=>new Promise(resolve=>{starts.push(ticket.shotId);active.push(resolve);}),
  prepare:async ticket=>prepared.push(ticket.shotId),draw:()=>true
 })})});
 const scene=(id,n)=>({id,durationMs:n*1000,shots:Array.from({length:n},(_,i)=>({id:id+i,kind:'stage',atMs:i*1000,durationMs:1000}))});
 const tick=()=>new Promise(r=>setImmediate(r)),pose={role:'vera'};
 const loading=p.prepare(scene('L',4),pose);await tick();assert.deepEqual(starts,['L0','L1']);assert.deepEqual(prepared,[]);
 active.shift()();await tick();assert.deepEqual(starts,['L0','L1','L2']);active.shift()();await tick();assert.deepEqual(starts,['L0','L1','L2','L3']);
 active.shift()();await tick();assert.deepEqual(prepared,[]);active.shift()();await loading;assert.deepEqual(prepared,['L0']);
 const obsolete=p.prepare(scene('X',4),pose);const rejected=assert.rejects(obsolete,e=>e.name==='AbortError');await tick();assert.deepEqual(starts.slice(-2),['X0','X1']);
 p.reset();for(const done of active.splice(0))done();await rejected;await tick();assert.equal(starts.includes('X2'),false);assert.equal(starts.includes('X3'),false);assert.deepEqual(prepared,['L0']);
});

test('a visual timeout covers a stalled response body, not only its headers; closing a stage also aborts pending transfers',async t=>{
 let signal=null;
 t.mock.method(globalThis,'fetch',async (_url,opts)=>{
  signal=opts.signal;
  return {ok:true,arrayBuffer:()=>new Promise((_r,reject)=>signal.addEventListener('abort',()=>reject(new DOMException('Aborted','AbortError')),{once:true}))};
 });
 const stage=stageTransfers(10);await assert.rejects(stage.read('/model','arrayBuffer','геометрия'),/время ожидания/);
 assert.equal(signal.aborted,true);const second=stage.read('/model','arrayBuffer','геометрия');
 const rejected=assert.rejects(second,/закрыта/);await Promise.resolve();stage.close();await rejected;assert.equal(signal.aborted,true);
 await assert.rejects(stage.read('/another','json','траектория'),/закрыта/);
});

test('a visual stream that keeps delivering bytes may take longer than the inactivity window',async t=>{
 // Virtual time enforces the deadline deterministically, without sleeping or
 // making a slow runner fail merely for delayed JS timers.
 t.mock.timers.enable({apis:['setTimeout']});
 let stream;const body=new ReadableStream({start(controller){stream=controller;}});
 t.mock.method(globalThis,'fetch',async()=>new Response(body));
 const studio=stageTransfers(100),done=studio.read('/large','arrayBuffer','геометрия');
 for(let i=0;i<5;i++){await new Promise(r=>setImmediate(r));t.mock.timers.tick(80);stream.enqueue(Uint8Array.of(i));}
 stream.close();assert.deepEqual([...new Uint8Array(await done)],[0,1,2,3,4]);studio.close();
});
test('a stuck visual decoder is bounded even when native work ignores abort',async()=>{
 const stage=stageTransfers(10);await assert.rejects(stage.decode(()=>new Promise(()=>{})),/время ожидания/);stage.close();
});

test('the lobby and player share one explicit local choice; invalid legacy values and storage failures are native',t=>{
 const old=Object.getOwnPropertyDescriptor(globalThis,'localStorage');let pref='compat';const key='p52.render.raster.v1';
 Object.defineProperty(globalThis,'localStorage',{configurable:true,value:{getItem:k=>k===key?pref:null,setItem:(k,v)=>{assert.equal(k,key);pref=v;}}});
 t.after(()=>{if(old)Object.defineProperty(globalThis,'localStorage',old);else delete globalThis.localStorage;});
 const modes=[],picture={setRasterMode:v=>modes.push(v)},a=new EventTarget(),b=new EventTarget();
 bindRasterMode(picture,[a,b]);assert.deepEqual(modes,['native']);assert.equal(b.value,'native');
 a.value='smooth';a.dispatchEvent(new Event('change'));assert.equal(b.value,'smooth');assert.equal(pref,'smooth');
 const fresh=new EventTarget();bindRasterMode(picture,[fresh]);assert.equal(fresh.value,'smooth');
 b.value='native';b.dispatchEvent(new Event('change'));assert.equal(a.value,'native');assert.equal(pref,'native');
 Object.defineProperty(globalThis,'localStorage',{configurable:true,get(){throw Error('disabled');}});
 bindRasterMode(picture,[fresh]);assert.equal(fresh.value,'native');
});

test('native is unchanged on software; selecting smooth rescales only the raster and shadow maps; restore original sizes',()=>{
 const canvas={clientWidth:1280,clientHeight:720,width:0,height:0,dataset:{}},sizes=[];
 const renderer={setDrawingBufferSize(w,h,k){canvas.width=Math.floor(w*k);canvas.height=Math.floor(h*k);sizes.push([canvas.width,canvas.height]);}};
 const camera={updateProjectionMatrix(){}},r=stageRaster(canvas,renderer,camera,true);
 const size={x:1536,y:1536,set(x,y){this.x=x;this.y=y;}},sh={mapSize:size},lamp={castShadow:true,shadow:sh};
 const world={traverse(fn){fn(lamp);}};r.apply(world);assert.equal(canvas.dataset.stageQuality,'high');assert.deepEqual(sizes,[[1280,720]]);assert.equal(size.x,1536);
 const disposed=[];sh.map={dispose:()=>disposed.push('native')};assert.equal(r.set('smooth'),true);
 assert.deepEqual(sizes,[[1280,720]],'control does not clear a displayed surface');r.apply(world);
 assert.deepEqual(sizes.at(-1),[480,270]);assert.deepEqual(disposed,['native']);assert.equal(size.x,384);assert.equal(lamp.castShadow,true);assert.equal(camera.aspect,16/9);
 r.apply(world);assert.equal(sizes.length,2);sh.map={dispose:()=>disposed.push('smooth')};r.set('native');r.apply(world);
 assert.deepEqual(sizes.at(-1),[1280,720]);assert.equal(canvas.dataset.stageQuality,'high');assert.deepEqual(disposed,['native','smooth']);assert.equal(size.x,1536);assert.equal(size.y,1536);
});

test('changing mode invalidates the old retained zero without stamping or acknowledging a new image',async()=>{
 const modes=[],canvas={hidden:false,width:32,height:18,clientWidth:32,clientHeight:18,dataset:{}};
 const p=new Picture({canvas,film:{},still:{},loader:async()=>({createStage:async()=>({
  preload:async()=>{},prepare:async()=>{},canRetainFrame:()=>true,draw:()=>true,setRasterMode:v=>modes.push(v)
 })})});p.setRasterMode('smooth');
 await p.prepare({id:'s',durationMs:1000,shots:[{kind:'stage',atMs:0,durationMs:1000,id:'p'}]},{role:'vera'});
 assert.deepEqual(modes,['smooth']);p.draw(0,{forceFinalFrame:true});assert.ok(p.zeroSurface());const seq=p.sequence;
 p.setRasterMode('native');assert.equal(p.sequence,seq);assert.equal(p.zeroSurface(),null);assert.equal(p.presentation,null);
 p.draw(0,{forceFinalFrame:true});assert.equal(p.sequence,seq+1);
});
