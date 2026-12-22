import {test} from 'node:test';
import assert from 'node:assert/strict';
import {T,read,readClip,frameCamera,applyProps,block,curve,footing,still,actorFrom,perform,B,decode}
  from './authoring/posed_court.mjs';
import {attachDressing} from '../../assets/visual/stage.mjs';

const rows=JSON.parse(read('art/units/E08.json')).shots;
const cache=new Map();
const get=path=>{if(!cache.has(path))cache.set(path,decode(path));return cache.get(path)};
const wp=o=>o.getWorldPosition(new T.Vector3());

for(const [branch,first,patient] of [['r1',1,'denis'],['r2',3,'vera']])for(const side of [0,1]){
 const tail=7+side, i=first+side, suffix=x=>String(x).padStart(2,'0');
 test(branch+' P'+suffix(tail)+' carries the same physical joint across the cut, continuous playback, pause and seek',async()=>{
  const descriptor=rows['E08.S06.P'+suffix(tail)];
  const base=JSON.parse(read(descriptor.clip));
  const before=JSON.parse(read('assets/visual/clips/e08_threshold_p'+suffix(i)+'.json'));
  const after=JSON.parse(read('assets/visual/clips/e08_exit_wrap_'+branch+'p'+suffix(tail)+'.json'));
  assert.equal((await get(descriptor.dressing.model)).getObjectByName('thresh_wrap'),undefined,'neutral take must not display this item');
  const {thresh_wrap,thresh_fabric,...rest}=after.props;
  assert.deepEqual(rest,base.props);
  if(branch==='r1'){
   const den=after.actors.denis,original=base.actors.denis,revised=structuredClone(after.actors);
   for(const n of [0,-1]){
    assert.deepEqual(den.neck.at(n),original.neck.at(n));
    for(const k of ['keys','grip'])assert.deepEqual(den.hands.r[k].at(n),original.hands.r[k].at(n));
   }
   revised.denis.neck=original.neck;revised.denis.hands.r=original.hands.r;
   assert.deepEqual(revised,base.actors,'only one gaze and one forearm gesture may differ');
  } else assert.deepEqual(after.actors,base.actors);
  assert.deepEqual({...after,actors:base.actors,camera:base.camera,props:base.props},base,'no unrelated actor, prop or timing edits');
  for(const n of [0,-1])assert.deepEqual(after.camera.at(n),base.camera.at(n));
  const w=thresh_wrap.worn;assert.deepEqual(w,before.props.thresh_wrap.worn);assert.equal(w.actor,patient);
  assert.deepEqual(thresh_fabric.transform[0].slice(1),before.props.thresh_fabric.transform.at(-1).slice(1));
  const scenery=(await get(descriptor.model)).clone(true),sc=new T.Scene();
  attachDressing(scenery,await get('assets/visual/e08_threshold_'+branch+'.glb'));
  scenery.traverse(o=>{if(o.userData?.stageGrantOnly===true)o.visible=false});
  sc.add(scenery);
  const a=actorFrom(await get(descriptor.cast.find(e=>e.role===patient).model),patient,new T.Texture());
  sc.add(a.group);const world={scenery,actors:{[patient]:a},n:{}};
  const item=scenery.getObjectByName('thresh_wrap'),fabric=scenery.getObjectByName('thresh_fabric');
  assert.ok(item&&fabric);
  const clip=raw=>readClip({...raw,props:{thresh_wrap:raw.props.thresh_wrap,thresh_fabric:raw.props.thresh_fabric}},curve);
  const c0=clip(before),c1=clip(after);
  function pose(c,t){
   perform(a,block(c,patient,t,footing,still),{},t,t+(c===c0?0:20),'measured',null);a.group.updateMatrixWorld(true);
   applyProps(world,c,t,T,B);sc.updateMatrixWorld(true);assert.ok(item.visible&&fabric.visible);
   const bone=a.bones[w.bone],q=bone.getWorldQuaternion(new T.Quaternion());
   const target=wp(bone).add(new T.Vector3(...w.offset).applyQuaternion(q)),actual=wp(item);
   assert.ok(actual.distanceTo(target)<0.000001,'wrap detached at '+t);
   return actual;
  }
  const exit=pose(c0,20),entry=pose(c1,0),jump=entry.distanceTo(exit);
  assert.ok(jump<(branch==='r1'?.0075:.014),'posed joint jumps '+jump.toFixed(5)+' m at cut');
  const camera=new T.PerspectiveCamera(42,16/9,.025,100);
  let minMargin=1;
  for(let n=0;n<=40;n++){
   const t=n/4,pt=pose(c1,t);if(t<2.25||t>7)continue;
   frameCamera(camera,c1,t,T,B);camera.updateMatrixWorld();const v=pt.clone().project(camera);
   minMargin=Math.min(minMargin,1-Math.max(Math.abs(v.x),Math.abs(v.y)));
   if(branch==='r1'){
    const palm=wp(a.bones.hand_r).lerp(wp(a.bones.middle_01_r),.68);
    assert.ok(a.group.worldToLocal(palm).z>.30,'forearm gesture folds into torso');
    const head=wp(a.bones.head).project(camera);
    assert.ok(Math.abs(head.x)<.91&&head.y<.89&&head.z>0&&head.z<1,'head cropped during gesture '+t+' '+head.toArray());
   }
   assert.ok(v.z>0&&v.z<1&&Math.abs(v.x)<.90&&Math.abs(v.y)<.90,'physical item outside safe frame '+t+' '+v.toArray());
  }
  console.log(branch+' P'+suffix(tail)+' minimum optical margin '+Math.round(minMargin*100)+'% of half-frame');

  const mid=pose(c1,4.675);pose(c1,10);pose(c1,0);assert.ok(mid.distanceTo(pose(c1,4.675))<1e-8);
  console.log(branch+' P'+suffix(tail)+': join '+(jump*1000).toFixed(3)+' mm, anchors followed at 0–10s');
 });
}
