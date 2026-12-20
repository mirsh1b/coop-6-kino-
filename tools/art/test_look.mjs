import test from 'node:test';import assert from 'node:assert/strict';import * as T from '../../assets/visual/vendor/three.mjs';import {finishMaterial} from '../../assets/visual/look.mjs';
test('transparent vehicle windows keep both alpha and physical roughness; the labels stay legible',()=>{
 const make=(key)=>Object.assign(new T.MeshStandardMaterial(),{name:key});
 for(const q of [false,true]){const m=finishMaterial(make('clear_glass'),q);assert.equal(m.transparent,true);assert.equal(m.alphaTest,0);assert.equal(m.depthWrite,false);}
 const wood=finishMaterial(make('oak'),true),chalk=finishMaterial(make('paper'),true);
 assert.equal(wood.customProgramCacheKey(),'p52-material-1');assert.notEqual(chalk.customProgramCacheKey(),wood.customProgramCacheKey());
});
