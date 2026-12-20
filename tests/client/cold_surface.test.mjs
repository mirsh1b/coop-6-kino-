import test from 'node:test';import assert from 'node:assert/strict';import {coldScope,coldEntry} from '../../client/core/cold-surface.mjs';import {Picture} from '../../client/core/picture.mjs';
test('cold cache keys the content of this role’s private grant and cannot represent elapsed playback or recovery',()=>{
 const s={phase:'loading',elapsedMs:0,sceneRev:4,sceneTag:'token',self:{role:'vera',character:'vera'},scene:{id:'s',shots:[{kind:'stage',visual:{modelUrl:'one'}}],cues:[{url:'two'}]}};
 const k=coldScope(s);assert.ok(k);assert.equal(coldScope(structuredClone(s)),k);
 for(const fn of [x=>x.sceneRev++,x=>x.sceneTag='other',x=>x.self.role='denis',x=>x.self.character='denis',x=>x.scene.shots[0].visual.modelUrl='new',x=>x.scene.cues[0].url='changed']){const a=structuredClone(s);fn(a);assert.notEqual(coldScope(a),k);}
 assert.equal(coldScope({...s,sceneTag:''}),null);assert.ok(coldEntry(s));for(const q of [{...s,elapsedMs:1},{...s,phase:'playing'},{...s,self:{...s.self,recovery:{fromMs:0,toMs:60}}}])assert.equal(coldEntry(q),false);
});
test('retaining the cold stage can only identify its actual exact last submission, never stamp it as freshly drawn',()=>{
 const sh={kind:'stage'},a={shot:sh,time:0,speaker:null,mouth:0,w:480,h:270,bw:480,bh:270,dpr:1,seq:7};
 const init=()=>Object.assign(Object.create(Picture.prototype),{lastSubmitted:a,current:sh,pick:()=>sh,canvas:{hidden:false,isConnected:true,width:480,height:270,clientWidth:480,clientHeight:270},stage:{canRetainFrame:()=>true},sequence:7,presentation:null});
 const ok=init();assert.equal(ok.zeroSurface(),a);assert.equal(ok.sequence,7);assert.equal(ok.presentation,null);
 for(const fn of [p=>p.lastSubmitted=null,p=>p.lastSubmitted={...a,time:1},p=>p.canvas.hidden=true,p=>p.canvas.clientWidth=479,p=>p.canvas.height=260,p=>p.canvas.isConnected=false,p=>p.current={},p=>p.pick=()=>({}),p=>p.stage.canRetainFrame=()=>false,p=>p.pendingKey='next',p=>p.problem=Error('lost')]){const p=init();fn(p);assert.equal(p.zeroSurface(),null);}
});
