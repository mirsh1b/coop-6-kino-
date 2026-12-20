import {test} from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';
import {readClip,sample} from '../../assets/visual/motion.mjs';
const root=new URL('../../',import.meta.url),file=p=>fs.readFileSync(new URL(p,root)),json=p=>JSON.parse(file(p)),unit=json('art/units/E02.json').shots,raw=i=>json(unit['E02.S04.P0'+i].clip);
const near=(a,b,tol=.001)=>{assert.equal(a.length,b.length);for(let i=0;i<a.length;i++)assert.ok(Math.abs(a[i]-b[i])<tol,[a,b,i]);};
test('two actual authorized receiving-room views share the 18 second score but not private geometry or camera',()=>{
 const a=raw(1),b=raw(2);for(let i=1;i<=2;i++){const c=raw(i),rt=readClip(c,()=>({})),g=unit['E02.S04.P0'+i];assert.equal(c.duration,18);assert.equal(rt.actors.size,9);assert.ok(g.dressing.model.endsWith('_'+(i===1?'d':'v')+'.glb'));assert.equal(rt.props.has('sq_phone_d'),i===1);assert.equal(rt.props.has('sq_phone_v'),i===2);assert.equal(rt.props.has('sq_arrow'),i===1);assert.deepEqual(c.camera,json('tests/client/authoring/e02_s04_cameras.json').tracks['E02.S04.P0'+i].camera);}
 assert.notDeepEqual(a.camera,b.camera);for(const n of ['chair','trolley','room_stub','room_cover','room_crate','leftentry','rightentry','street_bus'])assert.deepEqual(a.props[n],b.props[n]);for(const n in a.actors){assert.deepEqual(a.actors[n].root,b.actors[n].root);assert.deepEqual(a.actors[n].feet,b.actors[n].feet);}
});
test('existing cast, load and rails start where last stage ended; lift and separate release happen in the threshold order',()=>{
 for(let i=1;i<=2;i++){const c=raw(i),old=json(unit['E02.S03.P0'+(i+4)].clip);for(const [n,p] of Object.entries(c.actors)){near(p.root[0].slice(1),old.actors[n].root.at(-1).slice(1));for(const side of ['r','l'])near(p.feet[side][0].slice(1),old.actors[n].feet[side].at(-1).slice(1));}
 for(const n of ['truck','trolley','chair','sq_wrap','sq_buckle','sq_board'])near(c.props[n].transform[0].slice(1),old.props[n].transform.at(-1).slice(1));
 const q=c.props,chair=t=>sample(q.chair.transform,t),cart=t=>sample(q.trolley.transform,t),stub=t=>sample(q.room_stub.transform,t);assert.ok(chair(3.6)[2]+.43>.302&&cart(3.6)[1]+1.06<3.0);assert.ok(chair(6.7)[1]+3.72>4.33&&chair(7.10)[2]+.43<.104);assert.equal(sample(q.room_cover.morph.spread,0)[0],0);assert.equal(sample(q.room_cover.morph.spread,9)[0],1);assert.equal(sample(q.room_stub.visible,7.09)[0],0);assert.ok(stub(7.10)[2]>.69&&stub(7.91)[2]<.11&&stub(12.86)[2]>1.24);assert.equal(sample(q.street_bus.transform,6)[0],sample(q.street_bus.transform,18)[0]);}
});
