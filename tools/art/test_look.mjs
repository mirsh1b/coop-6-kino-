import test from 'node:test';import assert from 'node:assert/strict';import * as T from '../../assets/visual/vendor/three.mjs';import {finishMaterial,officeWindowMap} from '../../assets/visual/look.mjs';
test('transparent vehicle windows keep both alpha and physical roughness; the labels stay legible',()=>{
 const make=(key)=>Object.assign(new T.MeshStandardMaterial(),{name:key});
 for(const q of [false,true]){const m=finishMaterial(make('clear_glass'),q);assert.equal(m.transparent,true);assert.equal(m.alphaTest,0);assert.equal(m.depthWrite,false);}
 const wood=finishMaterial(make('oak'),true),chalk=finishMaterial(make('paper'),true);
 assert.equal(wood.customProgramCacheKey(),'p52-material-1');assert.notEqual(chalk.customProgramCacheKey(),wood.customProgramCacheKey());
});
test('window transmission has real corner falloff and separated bays, independent of view',()=>{
 const tex=officeWindowMap(128),a=tex.image.data,p=(u,v)=>a[4*(Math.floor(v*128)*128+Math.floor(u*128))];
 assert.equal(p(.01,.15),0);assert(p(.36,.44)>160);assert(p(.50,.44)<p(.36,.44)*.48);assert(p(.36,.635)<p(.36,.44)*.70);tex.dispose();
});
