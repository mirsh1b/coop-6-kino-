// Real receiver cue, sampled by a fast and a slow viewer at the same film time.
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as T from '../../assets/visual/vendor/three.mjs';
import {applyProps} from '../../assets/visual/motion.mjs';
const B=(x,y,z)=>new T.Vector3(x,z,-y);
const cut=JSON.parse(fs.readFileSync(new URL('../../assets/visual/clips/e04_e04_s01_p01.json',import.meta.url)));
const pickup=cut.props.e04_receiver;
function world(){const scenery=new T.Group(),node=new T.Group(),group=new T.Group(),hand=new T.Bone(),knuckle=new T.Bone();node.name='e04_receiver';node.position.set(-4.45,.96,3.22);node.rotation.set(.03,-.39,.15);scenery.add(node);scenery.add(group);group.position.set(-4.40,0,3.43);group.rotation.y=.73;group.add(hand);hand.position.set(.13,1.27,-.11);hand.add(knuckle);knuckle.position.set(.018,.017,-.052);scenery.updateMatrixWorld(true);return {scenery,node,n:{},actors:{denis:{group,bones:{hand_r:hand,middle_01_r:knuckle}}}};}
function pose(w,tt,track=pickup){applyProps(w,{props:new Map([['e04_receiver',track]])},tt,T,B);return [w.node.position.clone(),w.node.quaternion.clone()];}
function equal(a,b){assert(a[0].distanceTo(b[0])<1e-10,'position difference (m): '+a[0].distanceTo(b[0]).toFixed(6));assert(1-Math.abs(a[1].dot(b[1]))<1e-10,'different rotation');}
test('partial pickup is identical on fast and slow clients and repeated paused frames',()=>{const fast=world(),slow=world();for(let i=0;i<45;i++)pose(fast,1.11+(1.245-1.11)*i/45);const end=pose(slow,1.245);equal(pose(fast,1.245),end);for(let i=0;i<20;i++)equal(pose(slow,1.245),end);});
test('seeking before handover restores the authored position and orientation',()=>{const w=world(),start=pose(w,0);pose(w,2);equal(pose(w,0),start);});
test('moving base with successive holders stays at its authored absolute sample',()=>{const w=world(),v=world(),track={transform:[[0,0,0,0,0,0,0,1],[2,1.3,-.17,.23,22,10,37,1]],holdChain:[pickup.held,{...pickup.held,weight:[[0,0],[2,.4]]}]};pose(w,1,track);pose(w,1.9,track);equal(pose(w,1.29,track),pose(v,1.29,track));});
