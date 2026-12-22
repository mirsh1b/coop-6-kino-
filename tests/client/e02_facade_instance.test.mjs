import test from 'node:test';import assert from 'node:assert/strict';
import * as T from '../../assets/visual/vendor/three.mjs';
import {instanceE02PublicFacade} from '../../assets/visual/e02_public_facade.mjs';
function make(){
 const scene=new T.Group(),extra=new T.Group(),anchor=new T.Group();anchor.name='city_e02_s03_east_house_locator';
 for(const name of ['ext_courtyard_rear_0','ext_courtyard_rear_1','set_leaf','set_leafhi','private_panel']){
  const m=new T.Mesh(new T.BoxGeometry(.4,.7,.2),new T.MeshStandardMaterial());m.name=name;scene.add(m);
 }return {scene,extra,anchor};
}
test('no locator means no faces or visibility changes in other scene dressings',()=>{let {scene,extra}=make();assert.equal(instanceE02PublicFacade(scene,extra),false);assert.equal(scene.getObjectByName('set_leaf').visible,true);});
test('public neutral architecture: same geometries and materials; do not copy private props',()=>{let {scene,extra,anchor}=make();extra.add(anchor);let foliage=new T.Group();foliage.name='city_e02_s03_yard_crowns';extra.add(foliage);assert.equal(instanceE02PublicFacade(scene,extra),true);
 assert.equal(anchor.children.length,2);for(let i=0;i<2;i++){let orig=scene.getObjectByName('ext_courtyard_rear_'+i),copy=anchor.children[i];assert.notEqual(orig,copy);assert.equal(orig.geometry,copy.geometry);assert.equal(orig.material,copy.material);assert.equal(copy.position.z,17.1);}
 assert.equal(anchor.getObjectByName('private_panel'),undefined);assert.equal(scene.getObjectByName('set_leaf').visible,false);assert.equal(scene.getObjectByName('set_leafhi').visible,false);assert.throws(()=>instanceE02PublicFacade(scene,extra));
});
test('missing public geometry fails closed instead of copying another named mesh',()=>{let {scene,extra,anchor}=make();extra.add(anchor);scene.remove(scene.getObjectByName('ext_courtyard_rear_1'));assert.throws(()=>instanceE02PublicFacade(scene,extra));assert.equal(anchor.children.length,0);});
