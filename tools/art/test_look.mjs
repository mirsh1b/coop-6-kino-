import test from 'node:test';import assert from 'node:assert/strict';import * as T from '../../assets/visual/vendor/three.mjs';import {qualityChoice,finishMaterial} from '../../assets/visual/look.mjs';
test('explicit quality does not misidentify the renderer or silently choose the lighter models',()=>{
 for(const sw of [false,true]){assert.equal(qualityChoice('high',sw),'high');assert.equal(qualityChoice('compat',sw),'compat');}
 assert.equal(qualityChoice('auto',true),'compat');assert.equal(qualityChoice('auto',false),'high');assert.equal(qualityChoice(null,false),'high');
});
test('transparent vehicle windows keep both alpha and physical roughness; the labels stay legible',()=>{
 const make=(key)=>Object.assign(new T.MeshStandardMaterial(),{name:key});
 for(const q of [false,true]){const m=finishMaterial(make('clear_glass'),q);assert.equal(m.transparent,true);assert.equal(m.alphaTest,0);assert.equal(m.depthWrite,false);}
 const wood=finishMaterial(make('oak'),true),chalk=finishMaterial(make('paper'),true);
 assert.equal(wood.customProgramCacheKey(),'p52-material-1');assert.notEqual(chalk.customProgramCacheKey(),wood.customProgramCacheKey());
});
