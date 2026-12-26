import test from 'node:test';
import assert from 'node:assert/strict';
import {speechExpression} from '../../client/core/speech-window.mjs';
import {openingConversation} from '../../assets/visual/motion.mjs';
import {motion} from '../../assets/visual/stage_paths.mjs';
import {T,actorFrom,decode,read,perform,still} from './authoring/posed_court.mjs';
const eps=.000001;
const pos=(a,n)=>a.bones[n].getWorldPosition(new T.Vector3());
const load=async(role)=>actorFrom(await decode(`assets/visual/actor0${role==='denis'?1:2}.glb`),role,new T.Texture());
const catalog=JSON.parse(read('audio/catalog.json'));
function envelope(c,t){const x=t*c.envelopeHz/1000,i=Math.floor(x),f=x-i;return ((c.envelope[i]||0)*(1-f)+(c.envelope[i+1]||0)*f)/255;}

test('measured local voice envelope drives distinct vowel, rounding and consonant closures; no text escapes expression',()=>{
const cue={speaker:'vera',segments:[{atMs:0,endMs:1000,text:'АУМ'}]},v=[];
 for(let t=0;t<1000;t+=10){const x=speechExpression(cue,t,.85);assert.equal(x.mouth,.85);assert.equal(x.speaker,'vera');assert(x.viseme.every(n=>n>=0&&n<=1));assert(!JSON.stringify(x).includes('АУМ'));v.push(x.viseme);const quiet=speechExpression(cue,t,0);assert.equal(quiet.viseme[0],0);assert.equal(quiet.viseme[1],0);assert.equal(quiet.viseme[3],0);}
 assert(Math.max(...v.map(x=>x[0]))>.6);assert(Math.max(...v.map(x=>x[1]))>.5);assert(Math.max(...v.map(x=>x[2]))>.65);
 assert.deepEqual(speechExpression(cue,2000,0).viseme,[0,0,0,0]);assert.deepEqual(speechExpression({speaker:'vera'},2,.2),{speaker:'vera',mouth:.2});
 for(const id of ['E01.L004','E01.L005']){const c=catalog[id],values=[];for(let t=0;t<c.durationMs;t+=25){const m=envelope(c,t),v=speechExpression(c,t,m);assert(v.viseme.every(Number.isFinite));if(m===0)assert.equal(v.viseme[0],0);values.push(v.viseme);}
 assert(Math.max(...values.map(x=>x[0]))>(id==='E01.L004'?.40:.58),id);assert(Math.max(...values.map(x=>x[1]))>.35,id);assert(Math.max(...values.map(x=>x[2]))>.40,id);}
});

test('common office question/answer starts with a glance, rises and settles; no new action on other setups',()=>{
 for(const [role,on,peak,end] of [['vera',15,15.9,18.55],['denis',18,21.0,22.7]]){const at=t=>openingConversation(role,'radio',t);assert(Math.abs(at(on).eye)>0);assert.equal(at(on).gesture,0);assert(at(peak).gesture>.75);assert.equal(at(end).gesture,0);assert.equal(openingConversation(role,'measured',peak),null);}
});

test('two real office rigs perform large right-hand conversation strokes with feet and left-hand contacts retained',async()=>{
 for(const [role,rest,peak,end] of [['vera',14.3,15.95,18.55],['denis',17.5,20.98,22.72]]){const a=await load(role);const pose=(t,setup='radio',ctx={})=>{perform(a,motion(role,'office',setup,t,t,'base'),ctx,t,t,setup,'base');a.group.updateMatrixWorld(true);return {right:pos(a,'hand_r'),left:pos(a,'hand_l'),feet:[pos(a,'foot_l'),pos(a,'foot_r')],root:a.group.position.clone(),head:pos(a,'head')};};
 const before=pose(rest),stroke=pose(peak),settled=pose(end),otherLens=pose(peak,'partner');
 assert(stroke.right.distanceTo(before.right)>.16,role+' stroke');assert(stroke.right.distanceTo(settled.right)>.16,role+' settle');
 assert(stroke.right.distanceTo(otherLens.right)<eps,role+' matching lens');assert(stroke.left.distanceTo(otherLens.left)<eps,role+' held arm matches lens');
 for(let i=0;i<2;i++)assert(before.feet[i].distanceTo(stroke.feet[i])<.007,role+' planted foot');assert(stroke.root.distanceTo(before.root)<eps);
 const other=pose(peak,'partner',{speaker:role,mouth:.75,viseme:[.65,.20,.10,.08]});const f=a.shape[0];assert.equal(f.morphTargetInfluences[f.morphTargetDictionary.jawOpen],.65);assert.equal(f.morphTargetInfluences[f.morphTargetDictionary.lipRound],.20);
 pose(peak,'partner',{speaker:'someone_else',mouth:.75,viseme:[.65,.20,.10,.08]});assert.equal(f.morphTargetInfluences[f.morphTargetDictionary.jawOpen],0);
 pose(1);const again=pose(peak);assert(again.right.distanceTo(stroke.right)<eps);}
});

test('procedural foot roll and torso sway only exist during actual locomotion; recorded keeps its root/stance',()=>{
 let peak=0,moved=0;for(let t=.4;t<4.9;t+=.025){const m=motion('denis','office','printer',t,t,'base');for(const s of ['l','r']){const p=m.stepPitch?.[s]||0;peak=Math.max(peak,Math.abs(p));if(m.feet[s].y<=.074000001)assert(Math.abs(p)<eps);}moved=Math.max(moved,Math.abs(m.walkSway||0));}
 assert(peak>.09);assert(moved>.01);const stop=motion('denis','office','printer',6,6,'base');assert(!stop.stepPitch);assert(!stop.walkSway);
});
