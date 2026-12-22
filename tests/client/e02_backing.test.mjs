import test from 'node:test';import assert from 'node:assert/strict';
import {Group} from '../../assets/visual/vendor/three.mjs';
import {worldKey,attachDressing} from '../../assets/visual/stage.mjs';
test('town participates in the world key but is never shared as the private foreground',()=>{
 const obj=(n)=>{let g=new Group();g.name=n;return g;};
 const root=obj('court'),privateLayer=obj('seat-layer'),city=obj('city-source');
 privateLayer.add(obj('bus'));city.add(obj('city_west'));
 const s={modelUrl:'court',dressing:{modelUrl:'D'},cast:[],surround:{modelUrl:'visible-city'}};
 assert.notEqual(worldKey(s),worldKey({...s,surround:undefined}));
 assert.notEqual(worldKey(s),worldKey({...s,dressing:{modelUrl:'V'}}));
 assert.throws(()=>worldKey({...s,surround:{}}));
 attachDressing(root,privateLayer);attachDressing(root,city,'public_surround');
 assert.ok(root.getObjectByName('bus'));assert.ok(root.getObjectByName('public_surround').getObjectByName('city_west'));assert.equal(city.parent,null);assert.equal(privateLayer.parent,null);
});
