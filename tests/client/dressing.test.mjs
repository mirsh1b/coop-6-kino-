import {test} from 'node:test';
import assert from 'node:assert/strict';
import {Group} from '../../assets/visual/vendor/three.mjs';
import {worldKey,attachDressing} from '../../assets/visual/stage.mjs';
const world={modelUrl:'/granted/set',modelKey:'s',cast:[{role:'denis',modelKey:'p',modelUrl:'/granted/actor'}]};
test('no decoration is guessed; different opaque dressing stays in a different world and URL renewals do not recompile',()=>{
 const d={...world,dressing:{modelUrl:'/granted/d',modelKey:'d'}},v={...world,dressing:{modelUrl:'/granted/v',modelKey:'v'}};
 assert.notEqual(worldKey(world),worldKey(d));assert.notEqual(worldKey(d),worldKey(v));
 assert.equal(worldKey(d),worldKey({...d,dressing:{modelUrl:'/granted/d2',modelKey:'d'}}));
 assert.throws(()=>worldKey({...world,dressing:{modelKey:'wrong'}}));
});
test('a shot receives a detached per-world prop instance and cannot animate an older equal-named base prop',()=>{
 const holder=n=>{const g=new Group();g.name=n;return g;},sc=holder('base'),part=holder('board'),asset=holder('original'),owned=holder('ring');sc.add(part);asset.add(owned);
 attachDressing(sc,asset);const copy=sc.getObjectByName('ring');assert.notEqual(copy,owned);assert.equal(asset.parent,null);
 copy.position.x=2;assert.equal(owned.position.x,0);assert.throws(()=>attachDressing(sc,asset));
});
