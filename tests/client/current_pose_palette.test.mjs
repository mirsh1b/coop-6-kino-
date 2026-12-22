import test from 'node:test';import assert from 'node:assert/strict';
import * as T from '../../assets/visual/vendor/three.mjs';
import {syncSubmittedPose} from '../../assets/visual/pose_palette.mjs';
test('stage uses current pose now, including first submitted frame after a discontinuity',()=>{
 const bone=new T.Bone(),sk=new T.Skeleton([bone]);let group=new T.Group();group.add(bone);const a={group,palettes:[sk]};
 for(const p of [0,5.23,1.08,-2.61]){bone.position.x=p;group.updateMatrixWorld(true);assert.equal(syncSubmittedPose(a),1);assert.ok(Math.abs(sk.boneMatrices[12]-p)<.00001);}
});
test('no resource update for a hidden actor or a scene without skins',()=>{let calls=0,a={group:{visible:false},palettes:[{update:()=>{calls++}}]};assert.equal(syncSubmittedPose(a),0);assert.equal(calls,0);assert.equal(syncSubmittedPose({group:{visible:true},palettes:[]}),0);});
