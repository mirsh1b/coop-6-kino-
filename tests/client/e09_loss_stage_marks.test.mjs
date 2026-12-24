import {test} from 'node:test';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {T,read,readClip,frameCamera,applyProps,block,curve,footing,still,actorFrom,perform,B,decode,glb} from './authoring/posed_court.mjs';
import {attachDressing} from '../../assets/visual/stage.mjs';
const grants=JSON.parse(read('art/units/E09.json')).shots;
const originalMotion={'05_d':'b93fb8b187cfb92d8e32104f79c9119331d1fc5a88edb0445c22e1bc4f58119a','05_v':'666cb2d70b8aa4b01329e7deab24b98d24c8a939234fbb03286301026bb62d30','06_d':'b85deffd5c0867c27a8a6296df7b068a6e09fd2d8403c1fa8c38180cb680fc40','06_v':'f70d08480605e707202c18706fda0d4d3527399693929c13f28d18386be374a8'};
const cases=[];for(const id of ['E09.S05.P05','E09.S05.P06']){
 const v=grants[id];cases.push([id,'denis',v], [id,'vera',{...v,...v.insideVeraCut}]);
}
test('new marks remain gated to original consequence, not neutral/wound grants or guests',()=>{
 for(const [id,g] of Object.entries(grants)){
  const entries=[g,...Object.values(g.performances||{}),...(g.insideVeraCut?[g.insideVeraCut]:[])];for(const e of entries){if(e.dressing?.model?.includes('exit_loss_mark'))assert.ok(['E09.S05.P05','E09.S05.P06'].includes(id));if(!e.clip)continue;const p=JSON.parse(read(e.clip)).props||{};for(const n of Object.keys(p).filter(n=>n.startsWith('r28_')))assert.ok(['E09.S05.P05','E09.S05.P06'].includes(id));}
 }
 for(const [id,patient,g] of cases){assert.ok(!g.cast.some(x=>/^g\d/.test(x.role)));const x=JSON.parse(read(g.clip));assert.equal(x.props.r28_cloth_denis?.worn.actor||x.props.r28_cloth_vera?.worn.actor,patient);const unchanged=Object.fromEntries(Object.entries(x.props).filter(([k])=>!k.startsWith('r28_')));assert.equal(createHash('sha256').update(JSON.stringify({actors:x.actors,props:unchanged})).digest('hex'),originalMotion[g.clip.match(/(0[56]_[dv])\.json$/)[1]]); }
});
for(const [id,patient,g] of cases)test(id+' '+patient+' existing film trace follows the real sleeve; independent angles show incident area',async()=>{
 const c=readClip(JSON.parse(read(g.clip)),curve),set=await decode(g.model),d=await decode(g.dressing.model),sc=new T.Scene();attachDressing(set,d);sc.add(set);set.traverse(o=>{if(o.userData?.stageGrantOnly===true)o.visible=false});
 const a=actorFrom(await decode(g.cast.find(x=>x.role===patient).model),patient,new T.Texture());sc.add(a.group);for(const [k,meshes]of Object.entries(a.uniforms))for(const m of meshes)m.visible=k==='elite';const cam=new T.PerspectiveCamera(42,16/9,.06,110);sc.add(cam);
 const world={scenery:set,actors:{[patient]:a},n:{}}; // Only the two mark tracks tested here, no reduced production model.
 const tracks={...c,props:[...c.props].filter(([id])=>id.startsWith('r28_'))};const cloth=set.getObjectByName('r28_cloth_'+patient),floor=set.getObjectByName('r28_floor_mark');assert.ok(cloth&&floor);let visible=0;let start,past;
 for(const t of [0,2.4,2.47,4.35,4.36,5,6,7,8,9,10,0,8]){
  perform(a,block(c,patient,t,footing,still),{},t,8+t,'measured','L');a.group.updateMatrixWorld(true);applyProps(world,tracks,t,T,B);frameCamera(cam,c,t,T,B);sc.updateMatrixWorld(true);
  assert.equal(cloth.visible,t>=2.47);assert.equal(floor.visible,t>=4.36);if(cloth.visible){const bone=a.bones.lowerarm_r;const p=bone.getWorldPosition(new T.Vector3()).add(new T.Vector3(0,.146,0).applyQuaternion(bone.getWorldQuaternion(new T.Quaternion())));assert.ok(cloth.getWorldPosition(new T.Vector3()).distanceTo(p)<1e-6);}
  if(floor.visible){const pt=floor.getWorldPosition(new T.Vector3()),v=pt.clone().project(cam);assert.ok(pt.distanceTo(B(3.185,-3.24,.0004))<1e-6);assert.ok(Math.abs(v.x)<.9&&Math.abs(v.y)<.9&&v.z>0&&v.z<1);visible++;}if(t===8){const p=cloth.getWorldPosition(new T.Vector3());if(start)assert.ok(start.distanceTo(p)<1e-7);else start=p;}
 }
 assert.equal(visible,8);const gd=glb(g.dressing.model);assert.ok(gd.nodes.find(n=>n.name==='r28_floor_mark')?.extras.stageGrantOnly);
});

test('new private dressings preserve each original role binary and base geometry, with extra branch-only nodes',()=>{for(const r of ['d','v']){const a=read('assets/visual/e09_exit_'+r+'.glb'),b=read('assets/visual/e09_exit_loss_mark_'+r+'.glb');const l=a.readUInt32LE(12),m=b.readUInt32LE(12),old=glb('assets/visual/e09_exit_'+r+'.glb'),next=glb('assets/visual/e09_exit_loss_mark_'+r+'.glb');assert.deepEqual(a.subarray(l+28,l+28+old.buffers[0].byteLength),b.subarray(m+28,m+28+old.buffers[0].byteLength));for(const q of ['nodes','meshes','materials','accessors','bufferViews'])assert.deepEqual(next[q].slice(0,old[q].length),old[q]);assert.deepEqual(next.nodes.slice(old.nodes.length).map(x=>[x.name,x.extras]),['r28_floor_mark','r28_cloth_denis','r28_cloth_vera'].map(name=>[name,{stageGrantOnly:true}]));}});
