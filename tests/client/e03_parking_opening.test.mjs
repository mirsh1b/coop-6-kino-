import test from 'node:test';import assert from 'node:assert/strict';
import {T,read,readClip,sample,frameCamera,applyProps,block,curve,footing,still,actorFrom,perform,B,glb,decode} from './authoring/posed_court.mjs';
const grants=JSON.parse(read('art/units/E03.json')).shots;
const g=[grants['E03.S05.P01'],grants['E03.S05.P02']],clips=g.map(q=>JSON.parse(read(q.clip)));
test('each fully dressed personal performance receives just its own actor and independently hinged door',()=>{
 const door=['court_park_leftdoor','court_park_rightdoor'];
 const car=glb(g[0].model);for(const n of [...door,'park_grounds','park_east_wing','park_west_wing'])assert.ok(car.nodes.some(q=>q.name===n),n);
 for(const [i,r] of ['denis','vera'].entries()){
  const c=readClip(clips[i],curve);assert.deepEqual([...c.actors.keys()],[r]);assert.deepEqual(g[i].cast.map(a=>a.role),[r]);assert.ok(c.props.has(door[i]));assert.ok(!c.props.has(door[1-i]));assert.equal(c.duration,15);
  assert.ok(Math.abs(sample(c.props.get(door[i]).transform,0)[5])>35);assert.equal(sample(c.props.get(door[i]).transform,15)[5],0);assert.ok(sample(c.props.get('park_wrap').visible,10.8)[0]>.7);assert.equal(sample(c.props.get('park_wrap').visible,11.1)[0],0);
  assert.ok(glb(g[i].dressing.model).nodes.some(q=>q.name==='park_spare_shoe'));
 }
});
test('the actor, bag and window are framed in the real parked model with no opaque door/body blocking the focus',async()=>{
 for(const [i,r] of ['denis','vera'].entries()){
  const s=g[i],c=readClip(clips[i],curve),set=await decode(s.model),detail=await decode(s.dressing.model),actor=actorFrom(await decode(s.cast[0].model),r,new T.Texture());set.add(detail);
  const scene=new T.Scene();scene.add(set,actor.group);const w={actors:{[r]:actor},scenery:set,n:{},defaults:[]},cam=new T.PerspectiveCamera(45,16/9,.06,110),rc=new T.Raycaster();
  for(const [t,focus] of [[.5,'head'],[1.4,'head'],[8.3,'bag'],[9.4,'bag'],[14.45,'head']]){
   perform(actor,block(c,r,t,footing,still),{speaker:null,mouth:0},t,t,'measured','base');actor.group.updateMatrixWorld(true);applyProps(w,c,t,T,B);frameCamera(cam,c,t,T,B);scene.updateMatrixWorld(true);cam.updateMatrixWorld(true);
   const v=(focus==='head'?actor.bones.head:set.getObjectByName('park_soft_bag')).getWorldPosition(new T.Vector3());if(focus==='bag')v.y+=.19;
   const uv=v.clone().project(cam);assert.ok(Math.abs(uv.x)<.85&&Math.abs(uv.y)<.85&&uv.z>0&&uv.z<1,[r,t,focus,'outside',uv.toArray()]);
   const d=v.clone().sub(cam.position);rc.set(cam.position,d.clone().normalize());rc.near=.04;rc.far=d.length()-(focus==='head'?.095:.026);
   const hit=rc.intersectObject(set,true).find(h=>{for(let o=h.object;o;o=o.parent)if(!o.visible)return false;if(focus==='bag'){for(let o=h.object;o;o=o.parent)if(['park_soft_bag','park_wrap'].includes(o.name))return false;}const m=Array.isArray(h.object.material)?h.object.material[h.face.materialIndex]:h.object.material;return !(m.transparent&&m.opacity<.65);});
   assert.ok(!hit,[r,t,focus,'blocked',hit?.object?.name,hit?.object?.material?.name]);
  }
 }
});
