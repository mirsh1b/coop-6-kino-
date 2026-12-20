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
test('the cloth keeps a physically distinct rough response without repainting the inflatable',async()=>{
 const {finishCoverMaterial}=await import('../../assets/visual/look.mjs');const basic=new T.MeshStandardMaterial({name:'pool',color:0x368b9f,roughness:.5});const cover=finishCoverMaterial(basic);
 assert.notEqual(cover,basic);assert.equal(basic.roughness,.5);assert(cover.roughness>.74);assert.notEqual(cover.color.getHex(),basic.color.getHex());assert.equal(cover.customProgramCacheKey(),'p52-coated-cloth-2');
 const s={vertexShader:'#include <common>\n#include <begin_vertex>',fragmentShader:'#include <common>\n#include <color_fragment>\n#include <roughnessmap_fragment>'};cover.onBeforeCompile(s);assert.match(s.fragmentShader,/fwidth\(freq.x\)/);
});
test('the two night practicals follow the same physical rocker on both clients',async()=>{
 const {rockerLight}=await import('../../assets/visual/look.mjs');assert.equal(rockerLight(0),1);assert(rockerLight(18*Math.PI/180)<.06);
 assert(rockerLight(.17)<rockerLight(.12));assert.equal(rockerLight(.14),rockerLight(-.14));assert.equal(rockerLight(0),1);
});
test('the separate reading room, night office and cab share no outdoor light probe',async()=>{
 const {isInteriorSet}=await import('../../assets/visual/look.mjs');for(const s of ['reading_hall','night_duty','rain_cabin','office'])assert.equal(isInteriorSet(s),true);
 for(const s of ['location','rain_street','yard'])assert.equal(isInteriorSet(s),false);
});
