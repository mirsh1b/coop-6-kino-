import test from 'node:test';
import assert from 'node:assert/strict';
import * as T from '../../assets/visual/vendor/three.mjs';
import {cinematicExposure,configureFilmRenderer,applyFilmExposure} from '../../assets/visual/cinematic_grade.mjs';
import {sceneLights} from '../../assets/visual/stage_lighting.mjs';
import {finishMaterial} from '../../assets/visual/look.mjs';

test('filmic shoulder is one built-in renderer transform with bounded location exposure',()=>{
 const r={};configureFilmRenderer(r);
 assert.equal(r.outputColorSpace,T.SRGBColorSpace);assert.equal(r.toneMapping,T.AgXToneMapping);
 for(const mood of ['office','inquiry','reading_hall','contest_hall','e07_garage','e07_training','rain_cabin','night_duty','rain_street','blackout_court','yard','unknown']){
  const exposure=cinematicExposure(mood);assert(exposure>=1.05&&exposure<=1.70);
  applyFilmExposure(r,mood);assert.equal(r.toneMappingExposure,exposure);
 }
 assert(cinematicExposure('blackout_court')<cinematicExposure('rain_street'));
 assert(cinematicExposure('rain_street')<cinematicExposure('yard'));
 assert.equal(cinematicExposure('__proto__'),cinematicExposure('yard'));
});
test('relighting uses the existing shadow budgets and world-fixed source count',()=>{
 const expected=[['yard',true,3,1],['office',false,6,1],['rain_street',true,6,1],['rain_cabin',false,5,0],['night_duty',false,6,2],['blackout_court',true,2,1],['e07_garage',false,6,1],['e07_training',false,5,1],['contest_hall',false,3,1],['reading_hall',false,5,1],['inquiry',false,5,2]];
 for(const [mood,ext,count,shadow]of expected){
  const scene=new T.Scene();sceneLights(scene,ext,null,mood);const lights=[];scene.traverse(o=>{if(o.isLight)lights.push(o);});
  assert.equal(lights.length,count,mood);assert.equal(lights.filter(l=>l.castShadow).length,shadow,mood);
  for(const light of lights){assert(Number.isFinite(light.intensity)&&light.intensity>0,mood);assert(light.position.toArray().every(Number.isFinite),mood);}
 }
});
test('night lighting still follows physical authored rocker while unswitched exterior remains',()=>{
 const scene=new T.Scene(),rig=sceneLights(scene,false,null,'night_duty');const lights=scene.children.filter(x=>x.isLight),before=lights.map(x=>x.intensity);
 rig.update({n:{e04_duty_switch:{o:{rotation:{x:.314}}}}});
 assert.equal(lights[0].intensity,before[0]);assert.equal(lights.at(-1).intensity,before.at(-1));
 assert(lights[1].intensity<before[1]*.06);assert(lights[2].intensity<before[2]*.06);
 rig.update({n:{e04_duty_switch:{o:{rotation:{x:0}}}}});assert.deepEqual(lights.map(x=>x.intensity),before);
});
test('procedural detail modifies actual normals without adding a texture or replacing authored normal maps',()=>{
 for(const name of ['oak','plaster','floor','tarmac','steel.002','upholstery','puddle']){
  const m=finishMaterial(new T.MeshStandardMaterial({name}),true);
  const shader={vertexShader:'#include <project_vertex>',fragmentShader:'#include <color_fragment>\n#include <roughnessmap_fragment>\n#include <normal_fragment_maps>'};m.onBeforeCompile(shader);
  assert.match(shader.fragmentShader,/p52Height/);assert.match(shader.fragmentShader,/normal=surface52\(-vViewPosition,normal,p52Height,faceDirection\)/);
  assert.match(shader.fragmentShader,/dFdx\(height\)/);assert.equal(m.map,null);assert.equal(m.normalMap,null);
 }
 const authored=new T.Texture();const m=finishMaterial(new T.MeshStandardMaterial({name:'oak',normalMap:authored}),true);
 assert.equal(m.normalMap,authored);assert.notEqual(m.customProgramCacheKey(),'p52-material-1');
 const paper=finishMaterial(new T.MeshStandardMaterial({name:'paper'}),true);assert.notEqual(paper.customProgramCacheKey(),'p52-material-1');
});
