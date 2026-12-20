import {test} from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';
import {readClip,sample} from '../../assets/visual/motion.mjs';
const root=new URL('../../',import.meta.url),file=p=>fs.readFileSync(new URL(p,root)),json=p=>JSON.parse(file(p)),unit=json('art/units/E02.json').shots,doc=json('story/episodes/E02.json').scenes;
const variants=['K','R'].filter(k=>unit['E02.S04'+k+'.P01']);
const near=(a,b,t=.001)=>{assert.equal(a.length,b.length);for(let n=0;n<a.length;n++)assert.ok(Math.abs(a[n]-b[n])<t,[a,b,n]);};
test('each issued existing variant is twelve seconds for both seats and keeps its original branching, private camera, cast and geometry',()=>{
 assert.ok(variants.includes('K'));
 for(const k of variants){const scene=doc['E02.S04'+k];assert.equal(scene.durationMs,12000);let pair=[];
 for(const [j,g] of scene.shots.entries()){let item=unit[g.id];assert.ok(item);const c=json(item.clip),rt=readClip(c,()=>({}));assert.equal(c.duration,12);assert.equal(rt.actors.size,12);assert.deepEqual(c.camera,json('tests/client/authoring/e02_s04_variants_cameras.json').tracks[g.id].camera);
 assert.equal(rt.props.has('decision_tick'),j===0);assert.equal(rt.props.has('decision_drops'),j===0);assert.equal(rt.props.get('decision_watch').worn.bone,'lowerarm_r');assert.ok(!rt.props.get('decision_watch').transform);assert.equal(item.dressing.model.endsWith('_'+(j?'v':'d')+'.glb'),true);pair.push(c);}
 assert.notDeepEqual(pair[0].camera,pair[1].camera);assert.deepEqual(pair[0].actors,pair[1].actors);for(const n of ['decision_leftdoor','decision_pane','room_docket','decision_note','arrival_car','arrival_stand'])assert.deepEqual(pair[0].props[n],pair[1].props[n]);}
});
test('new variant starts from the actual stationary car and actor marks; sheet can be shown only beside an actually opened glass/door aperture',()=>{
 for(const k of variants){for(const i of [1,2]){const c=json(unit['E02.S04'+k+'.P0'+i].clip),old=json(unit['E02.S04.P0'+(i+4)].clip);for(const n of Object.keys(old.actors)){near(old.actors[n].root.at(-1).slice(1),c.actors[n].root[0].slice(1));for(const s of ['l','r'])near(old.actors[n].feet[s].at(-1).slice(1),c.actors[n].feet[s][0].slice(1));}
 const p=c.props;near(sample(p.arrival_car.transform,0),sample(p.arrival_car.transform,12));assert.equal(sample(p.decision_leftdoor.transform,0)[5],0);assert.equal(sample(p.decision_leftdoor.transform,12)[5],55);assert.ok(sample(p.decision_pane.transform,3.2)[2]<-.40);assert.ok(sample(c.actors.vera.hands.l.keys,8.5)[3]>.99);if(i===1){assert.equal(sample(p.decision_tick.morph.tick,8.95)[0],0);assert.equal(sample(p.decision_tick.morph.tick,9)[0],1);}}}
});

test('new native outcomes are separate real camera edits, and return to exactly the same downstream footing and parked load',()=>{
 if(!variants.includes('R'))return;
 for(let i=1;i<=2;i++){const k=json(unit['E02.S04K.P0'+i].clip),r=json(unit['E02.S04R.P0'+i].clip);
 assert.notDeepEqual(k.camera,r.camera);assert.notDeepEqual(k.props.decision_leftdoor.transform,r.props.decision_leftdoor.transform);
 for(const n of Object.keys(k.actors)){near(k.actors[n].root.at(-1),r.actors[n].root.at(-1));for(const side of ['l','r'])near(k.actors[n].feet[side].at(-1),r.actors[n].feet[side].at(-1));}
 for(const n of ['arrival_car','decision_leftdoor','decision_pane','decision_note','room_docket'])near(k.props[n].transform.at(-1),r.props[n].transform.at(-1));}
});
