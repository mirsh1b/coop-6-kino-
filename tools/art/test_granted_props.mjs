import test from 'node:test';
import assert from 'node:assert/strict';
import * as T from '../../assets/visual/vendor/three.mjs';
import {applyProps} from '../../assets/visual/motion.mjs';
test('only the granted moving prop becomes visible; explicit zero stays hidden',()=>{
 const scenery=new T.Group();for(const n of ['packet','unused','van']){const o=new T.Group();o.name=n;o.userData.stageGrantOnly=true;o.visible=false;scenery.add(o);}
 const w={n:{},scenery,actors:{}},c={props:new Map([['packet',{transform:[[0,0,0,0,0,0,0,1]]}],['van',{visible:[[0,0]]}]])};
 applyProps(w,c,0,T,(x,y,z)=>new T.Vector3(x,z,-y));assert(scenery.getObjectByName('packet').visible);assert(!scenery.getObjectByName('unused').visible);assert(!scenery.getObjectByName('van').visible);
});
