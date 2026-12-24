import {test} from 'node:test';
import assert from 'node:assert/strict';
import * as T from '../../assets/visual/vendor/three.mjs';
import {createEnvironment,createEffects,updateEffects} from '../../client/bonus/effects.mjs';

test('original anonymous hall has two finished views and a completely cleared film camera/performer volume',()=>{
 const s=new T.Scene(),group=createEnvironment(T,s);s.updateMatrixWorld(true);
 const aisle=new T.Box3(new T.Vector3(-5,.07,-8.8),new T.Vector3(5,4.2,8.8));
 let meshes=0,sides=new Set(),ends=new Set();
 group.traverse(o=>{if(!o.isMesh)return;meshes++;const bounds=new T.Box3().setFromObject(o);assert.ok(!bounds.intersectsBox(aisle),`scenery entered film aisle: ${o.name}`);if(o.name==='side_shell')sides.add(Math.sign(o.position.x));if(o.name==='end_wall')ends.add(Math.sign(o.position.z));assert.ok(o.material.isMaterial);});
 assert.ok(meshes>350);assert.deepEqual([...sides].sort(),[-1,1]);assert.deepEqual([...ends].sort(),[-1,1]);assert.ok(group.getObjectByName('studio_floor'));assert.equal(group.getObjectByName('studio_floor').position.y,0);
 assert.ok(s.children.some(o=>o.isHemisphereLight));
});
test('four local film-time cues never overlap as flashes, remain bounded, and do not accumulate on seek',()=>{
 const s=new T.Scene(),f=createEffects(T,s),time=[2.1,3.8,5.5,7.2];
 assert.deepEqual(f.bursts.map(b=>b.time),time);
 function state(t){updateEffects(f,t);return f.bursts.map(b=>[b.group.visible,b.light.intensity,b.innerMat.opacity,b.outerMat.opacity,...b.flecks.map(x=>[x.node.visible,x.material.opacity,...x.node.position.toArray(),...x.node.scale.toArray()])]);}
 const off=state(0);assert.ok(off.every(b=>!b[0]&&b[1]===0));
 for(let t=0;t<=12;t+=.01){updateEffects(f,t);assert.ok(f.bursts.filter(o=>o.group.visible).length<=1);for(const b of f.bursts){assert.ok(b.light.intensity>=0&&b.light.intensity<=9.00001);for(const k of b.flecks)assert.ok(k.node.position.distanceTo(b.group.position)<.70);}}
 for(let i=0;i<time.length;i++){const a=state(time[i]);assert.ok(a[i][0]&&a[i][1]>8.999);state(11.9);state(.03);assert.deepEqual(state(time[i]),a);}
 assert.deepEqual(state(12).map(x=>[x[0],x[1]]),[[false,0],[false,0],[false,0],[false,0]]);
 assert.deepEqual(state(0),off);
});

test('optional theatrical foam-prop attachment copies its world position, not any direction; backward seek remains exact',()=>{const s=new T.Scene(),e=createEffects(T,s),actors={};for(const [k,x] of [['a',-2.3],['b',2.3]]){let p=new T.Group();p.position.set(x,.8,0);p.rotation.y=.27;s.add(p);let prop=new T.Group();prop.position.set(.03,.07,-.04);p.add(prop);actors[k]={prop};}for(const t of [2.1,3.8,5.5,7.2,0,12,2.1]){updateEffects(e,t,actors);for(const b of e.bursts){const point=actors[b.owner].prop.getWorldPosition(new T.Vector3());assert.ok(b.group.position.distanceTo(point)<1e-8);assert.ok(b.flecks.every(k=>k.node.position.distanceTo(point)<.70));}}});
