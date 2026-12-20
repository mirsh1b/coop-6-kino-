import {test} from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';
import {readClip,sample} from '../../assets/visual/motion.mjs';
const root=new URL('../../',import.meta.url),file=p=>fs.readFileSync(new URL(p,root)),json=p=>JSON.parse(file(p)),unit=json('art/units/E02.json').shots,raw=i=>json(unit['E02.S04.P0'+i].clip);
const near=(a,b,tol=.001)=>{assert.equal(a.length,b.length);for(let i=0;i<a.length;i++)assert.ok(Math.abs(a[i]-b[i])<tol,[a,b,i]);};
test('six private grants cover one contiguous 53-second S04, including the final pair, with no doubled runtime',()=>{
 const J=json('story/episodes/E02.json').scenes['E02.S04'];assert.equal(J.durationMs,53000);
 for(const seat of ['denis','vera']){let next=0;for(const g of J.shots.filter(x=>x.visibility===seat)){let p=unit[g.id];assert.ok(p&&p.setup==='measured');let c=json(p.clip),rt=readClip(c,()=>({}));assert.equal(g.atMs,next);assert.equal(c.duration*1000,g.durationMs);next+=g.durationMs;if(g.atMs===35000){assert.equal(rt.actors.size,12);assert.ok(rt.actors.has('worker')&&rt.actors.has('gleb'));assert.equal(rt.props.has('sq_phone_d'),seat==='denis');assert.equal(rt.props.has('sq_phone_v'),seat==='vera');}}assert.equal(next,53000);}
 const d=raw(5),v=raw(6);assert.notDeepEqual(d.camera,v.camera);for(const n of ['arrival_car','arrival_stand','fallen','room_docket','arrival_hub_lf','arrival_hub_rr'])assert.deepEqual(d.props[n],v.props[n]);
});
test('new layers use the real car, four separated tires, two textured background depths, and no giant far mesh in the close-shot budget',()=>{
 for(const idx of [5,6]){let b=file(unit['E02.S04.P0'+idx].dressing.model),g=JSON.parse(b.subarray(20,20+b.readUInt32LE(12))),map=new Map(g.nodes.map((n,i)=>[n.name,{...n,i}]));assert.equal(b.readUInt32LE(8),b.length);assert.ok(b.length<3400000);assert.ok(g.images.length>=4&&g.images.every(im=>'bufferView'in im&&!('uri'in im)));
 const car=map.get('arrival_car');near(car.rotation,[0,-Math.SQRT1_2,0,Math.SQRT1_2],.0001);
 for(const n of ['lf','lr','rf','rr']){const w=map.get('arrival_hub_'+n);assert.ok(car.children.includes(w.i));const acc=g.meshes[w.mesh].primitives.map(p=>g.accessors[p.attributes.POSITION]);assert.ok(Math.min(...acc.map(a=>a.min[1]))<-.32&&Math.max(...acc.map(a=>a.max[1]))>.32);}
 assert.ok([...map.keys()].filter(k=>k.startsWith('arrival_backdrop_ext_market_')).length>=5);assert.ok(map.has('arrival_line')&&map.has('arrival_stand'));}
});
test('braking, true wheel roll, feet of the driver, dry passage and actual white line agree on both clients',()=>{
 for(const i of [5,6]){const c=raw(i),p=c.props,prev=raw(i-2);readClip(c,()=>({}));for(const [n,a] of Object.entries(prev.actors)){near(a.root.at(-1).slice(1),c.actors[n].root[0].slice(1));for(const k of ['l','r'])near(a.feet[k].at(-1).slice(1),c.actors[n].feet[k][0].slice(1));}
 let x0=sample(p.arrival_car.transform,0)[0];for(let j=0;j<=180;j++){let t=j/10,car=sample(p.arrival_car.transform,t),sg=sample(p.arrival_stand.transform,t);
 for(const k of ['lf','lr','rf','rr'])near([sample(p['arrival_hub_'+k].transform,t)[3]*Math.PI/180*.33],[x0-car[0]],.001);
 const drv=sample(c.actors.worker.root,t);near(drv.slice(0,2),[car[0]+.005,car[1]+.405],.001);
 // World car width .985m including the face of the original hub, prop base radius .34m.
 assert.ok(sg[1]-.17>car[1]+.99);assert.ok(car[0]-1.98>-1.65+.068);
 if(t>=8.96)near(car.slice(0,3),[.475,-1.88,0]);}
 }
});
