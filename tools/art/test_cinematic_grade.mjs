import test from 'node:test';
import assert from 'node:assert/strict';
import * as T from '../../assets/visual/vendor/three.mjs';
import {cinematicExposure,configureFilmRenderer,applyFilmExposure} from '../../assets/visual/cinematic_grade.mjs';
import {sceneLights} from '../../assets/visual/stage_lighting.mjs';
import {finishMaterial} from '../../assets/visual/look.mjs';

test('filmic shoulder is one built-in renderer transform with bounded location exposure',()=>{
 const r={};configureFilmRenderer(r);
 assert.equal(r.outputColorSpace,T.SRGBColorSpace);assert.equal(r.toneMapping,T.ACESFilmicToneMapping);
 for(const mood of ['office','inquiry','reading_hall','contest_hall','e07_garage','e07_training','rain_cabin','night_duty','rain_street','blackout_court','yard','unknown']){
  const exposure=cinematicExposure(mood);assert(exposure>=1.00&&exposure<=1.07);
  applyFilmExposure(r,mood);assert.equal(r.toneMappingExposure,exposure);
 }
 assert(cinematicExposure('rain_cabin')>=cinematicExposure('rain_street'));
 assert.equal(cinematicExposure('rain_street'),cinematicExposure('yard'));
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
 for(const name of ['oak','plaster','tarmac']){
  const m=finishMaterial(new T.MeshStandardMaterial({name}),true);
  const shader={vertexShader:'#include <project_vertex>',fragmentShader:'#include <color_fragment>\n#include <roughnessmap_fragment>\n#include <normal_fragment_maps>'};m.onBeforeCompile(shader);
  assert.match(shader.fragmentShader,/p52Height/);assert.match(shader.fragmentShader,/normal=surface52\(-vViewPosition,normal,p52Height,faceDirection\)/);
  assert.match(shader.fragmentShader,/dFdx\(height\)/);assert.equal(m.map,null);assert.equal(m.normalMap,null);
 }
 for(const name of ['tile','steel.002','upholstery','puddle']){
  const m=finishMaterial(new T.MeshStandardMaterial({name}),true);
  const shader={vertexShader:'#include <project_vertex>',fragmentShader:'#include <color_fragment>\n#include <roughnessmap_fragment>\n#include <normal_fragment_maps>'};m.onBeforeCompile(shader);
  assert.doesNotMatch(shader.fragmentShader,/normal=surface52\(-vViewPosition/);assert.match(shader.fragmentShader,/roughnessFactor=clamp/);
 }
 const authored=new T.Texture();const m=finishMaterial(new T.MeshStandardMaterial({name:'oak',normalMap:authored}),true);
 assert.equal(m.normalMap,authored);assert.notEqual(m.customProgramCacheKey(),'p52-material-1');
 const paper=finishMaterial(new T.MeshStandardMaterial({name:'paper'}),true);assert.notEqual(paper.customProgramCacheKey(),'p52-material-1');
});

test('original shadow depth is protected, wet specular remains distinct from dry rough ground',()=>{
 const rain=new T.Scene(),day=new T.Scene();sceneLights(rain,true,null,'rain_street');sceneLights(day,true,null,'yard');assert(rain.fog.density<=.024&&day.fog.density<=.018);
 const make=(name)=>finishMaterial(new T.MeshStandardMaterial({name,roughness:.65}),true);
 const dry=make('tarmac'),wet=make('wet'),pool=make('puddle'),steel=make('steel'),cloth=make('seat');
 assert(pool.roughness<wet.roughness&&wet.roughness<dry.roughness);assert(pool.envMapIntensity>wet.envMapIntensity&&wet.envMapIntensity>dry.envMapIntensity);assert(steel.envMapIntensity>cloth.envMapIntensity);
 const original=new T.Texture(),material=new T.MeshStandardMaterial({name:'veneer',normalMap:original});finishMaterial(material,true);const amplitude=material.normalScale.clone();finishMaterial(material,true);assert(material.normalScale.equals(amplitude));assert.equal(material.normalMap,original);
});


test('mapped surface relief is calibrated, idempotent and preserves the authored channel direction',()=>{
 const texture=new T.Texture();
 for(const [name,authored,floor]of [['oak',.28,.40],['veneer',.20,.34],['plaster',.22,.30],['lower',.16,.24],['actor01_skin',.44,.52],['actor03_skin',.72,.72],['patrol serge',.58,.70],['unmarked label',.12,.12]]){
  const m=new T.MeshStandardMaterial({name,normalMap:texture,normalScale:new T.Vector2(authored,-authored)});
  finishMaterial(m,true);assert.equal(m.normalScale.x,floor,name);assert.equal(m.normalScale.y,-floor,name);
  finishMaterial(m,true);assert.equal(m.normalScale.x,floor,name);assert.equal(m.normalMap,texture);
 }
 const disabled=new T.MeshStandardMaterial({name:'oak',normalMap:texture,normalScale:new T.Vector2(0,0)});
 finishMaterial(disabled,true);assert.equal(disabled.normalScale.length(),0);
});
