import test from 'node:test';
import assert from 'node:assert/strict';
import {secondaryActing} from '../../assets/visual/motion.mjs';
import {curve,footing,motion} from '../../assets/visual/stage_paths.mjs';
import {actorFrom,perform,still,read,decode,T} from './authoring/posed_court.mjs';

const roles=['denis','vera','anton','asya','portera','porterb','adulta','adultb'];
const near=(a,b,tol=1e-8)=>Math.abs(a-b)<tol;
const scalar=(a,k)=>a[k];

test('secondary acting is bounded, samples identically in reverse, and never opens a silent mouth',()=>{
const times=Array.from({length:401},(_,i)=>i/13.7);for(const role of roles){
 const prior=times.map(t=>secondaryActing(role,t,.63));
 for(let i=times.length-1;i>=0;i--){const a=secondaryActing(role,times[i],.63);assert.deepEqual(a,prior[i]);
 for(const val of Object.values(a))assert(Number.isFinite(val));
 for(const k of ['jaw','round','blinkL','blinkR','brow','press','corner','outerBrow'])assert(a[k]>=0&&a[k]<=1);
 assert.equal(a.jaw,.48*.63);assert(Math.abs(a.breath)<=.0121);assert(Math.abs(a.bob)<=.00161);
 const quiet=secondaryActing(role,times[i]);assert.equal(quiet.jaw,0);assert.equal(quiet.round,0);
 }
 assert.deepEqual(secondaryActing(role,NaN,NaN),secondaryActing(role,0,0));
}});

test('different cast members do not blink in unison, and eyes settle before head rotation',()=>{
 const at=role=>{const out=[];let was=false;for(let i=0;i<1800;i++){const t=i/60,a=secondaryActing(role,t),blink=a.blinkL>.65;if(blink&&!was)out.push(i);was=blink;}return out;};
 const all=roles.map(at);assert.equal(new Set(all.map(JSON.stringify)).size,roles.length);
 for(const hits of all){assert(hits.length>=4&&hits.length<=14,JSON.stringify(hits));assert(hits.some((n,i)=>i>0&&n-hits[i-1]>100));}
 // During real gaze changes there must be a period of motion in the eyes
 // while the head is still on its previous settle. Then the head catches up.
 let leads=0;for(let i=1;i<1000;i++){const x=secondaryActing('denis',i*.01),y=secondaryActing('denis',(i-1)*.01);
 if(Math.abs(x.lookX-y.lookX)>.01&&near(x.headYaw,y.headYaw,1e-8))leads++;}
 assert(leads>3);
});

test('procedural foot lift, arm swing weight and pelvis settle at endpoints while measured paths retain their original marks',()=>{
 const walk=curve([[0,0],[.7,0],[2.43,.17]]);const endpoints=[0,1];for(const u of endpoints){
  const legacy=footing(walk,u),next=footing(walk,u,true);
  assert.equal(next.gaitWeight,0);assert(near(next.pelvis,0));assert(next.pos.distanceTo(legacy.pos)<1e-12);
  for(const s of ['l','r']){assert.equal(next.feet[s].x,legacy.feet[s].x);assert.equal(next.feet[s].z,legacy.feet[s].z);assert(near(next.feet[s].y,.074));}
 }
 const mid=footing(walk,.5,true),legacy=footing(walk,.5);assert.equal(mid.gaitWeight,1);assert(near(mid.pelvis,legacy.pelvis));
 for(const s of ['l','r'])assert(mid.feet[s].distanceTo(legacy.feet[s])<1e-12);
 const wait=motion('denis','office','exit',15,15,'A');assert.equal(wait.gaitWeight,0);assert(near(wait.pelvis,0));
});

test('real dressed performer replays deterministically through pause, waiting and held phase; voice never bleeds to listener',async()=>{
 const art=JSON.parse(read('art/catalog.json'));const d=Object.values(art.shots).flatMap(s=>s.cast||[]).find(c=>c.role==='denis');assert(d);
 const a=actorFrom(await decode(d.model),'denis',new T.Texture());
 const pose=(ctx,t=8,held=false)=>{const m=still(-1.69,1.11,.12);if(held)m.heldPhase=3.0;
  perform(a,m,ctx,t,t,'measured','base');a.group.updateMatrixWorld(true);
  const p=n=>a.bones[n].getWorldPosition(new T.Vector3()).toArray();
  return {feet:[p('foot_l'),p('foot_r')],root:a.group.position.toArray(),face:a.shape.flatMap(o=>Array.from(o.morphTargetInfluences)),head:p('head'),jaw:a.shape[0].morphTargetInfluences[a.shape[0].morphTargetDictionary.jawOpen]};};
 const first=pose({paused:true,speaker:null,mouth:0});pose({},2);assert.deepEqual(pose({paused:true,idleMs:99999}),first);
 const idle=pose({waiting:true,idleMs:2400});assert.notDeepEqual(idle.face,first.face);assert.deepEqual(idle.root,first.root);
 for(let i=0;i<2;i++)assert(Math.hypot(...idle.feet[i].map((x,k)=>x-first.feet[i][k]))<.001);
 const voice=pose({speaker:'denis',mouth:.72});assert(near(voice.jaw,.48*.72));assert.equal(pose({speaker:'vera',mouth:.72}).jaw,0);
 const held=pose({},8,true);assert.deepEqual(pose({waiting:true,idleMs:30000,speaker:'denis',mouth:1},29,true),held);
});
