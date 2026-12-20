import test from 'node:test';import assert from 'node:assert/strict';
import {T,read,readClip,sample,frameCamera,applyProps,block,curve,footing,still,actorFrom,perform,B,glb,decode} from './authoring/posed_court.mjs';
const grants=JSON.parse(read('art/units/E03.json')).shots;
const jobs=[3,4,5,6].map(i=>[i,grants['E03.S05.P0'+i]]).filter(([,v])=>v);
test('two outcome paths retain the original edition; unique private material never crosses seats',()=>{
 assert.ok(jobs.length>=2);
 for(const [i,s] of jobs){const c=readClip(JSON.parse(read(s.clip)),curve),nodes=glb(s.dressing.model).nodes.map(n=>n.name);
 assert.equal(c.duration,14);assert.equal(c.actors.has('nina'),i%2===0);assert.equal(nodes.includes('private_inspection_tag'),!!(i%2));assert.equal(nodes.includes('evening_book'),!(i%2));
 assert.equal(nodes.includes('park_cup_left'),i<5);assert.equal(nodes.includes('park_cup_right'),i<5);assert.equal(nodes.includes('lost_blanket'),i>4);
 if(i>4){assert.equal(sample(c.props.get('car_lamp_check').visible,3)[0],0);assert.equal(sample(c.props.get('car_lamp_check').visible,5)[0],1);assert.ok(sample(c.props.get('lost_blanket').transform,7.16)[2]>.85);}
 }
});
test('both cup bottoms settle at their distinct foley marks on the actual roof triangles',async()=>{
 const x=await decode(jobs[0][1].model);x.updateMatrixWorld(true);const rc=new T.Raycaster();
 for(const [i,g] of jobs.filter(([i])=>i<5)){const c=readClip(JSON.parse(read(g.clip)),curve);
  for(const [id,t] of [['park_cup_left',4.2],['park_cup_right',7.4]]){const tr=c.props.get(id).transform,pp=sample(tr,t);const [x0,y0,height]=pp;
   rc.set(new T.Vector3(x0,2.4,-y0),new T.Vector3(0,-1,0));const h=rc.intersectObject(x,true)[0];assert.ok(h.object.name.startsWith('park_car_'));assert.ok(Math.abs(height-h.point.y)<.001,[id,height,h.point.y]); assert.ok(sample(tr,t-.31)[2]>height+.03);assert.deepEqual(sample(tr,t+1.3),pp);
  }
 }
});
test('live skinned geometry does not hide each actual side of the main physical action',async()=>{
 for(const [i,s] of jobs){
  const scene=new T.Scene(),set=await decode(s.model),detail=await decode(s.dressing.model);set.add(detail);scene.add(set);const actors={};for(const a of s.cast){const actor=actors[a.role]=actorFrom(await decode(a.model),a.role,new T.Texture());scene.add(actor.group);}
  const c=readClip(JSON.parse(read(s.clip)),curve),w={actors,scenery:set,n:{},defaults:[]},cam=new T.PerspectiveCamera(45,16/9,.06,110),rc=new T.Raycaster();
  const data=i===3?['park_cup_left',[4.2,4.8,5.5],[0,0,.097]]:i===4?['park_cup_right',[7.4,8.1,8.6],[0,0,.097]]:i===5?['lost_blanket',[4,5.3,7.1],[0,0,.042]]:['car_lamp_check',[5.3,6.6,7.6],[0,-.031,0]];
  for(const t of data[1]){for(const [r,a] of Object.entries(actors)){perform(a,block(c,r,t,footing,still),{speaker:null,mouth:0},t,t,'measured','base');a.group.updateMatrixWorld(true);a.mesh.traverse(o=>{if(o.isSkinnedMesh){o.skeleton.update();o.computeBoundingSphere();if(o.boundingBox)o.computeBoundingBox();}});}
   applyProps(w,c,t,T,B);frameCamera(cam,c,t,T,B);scene.updateMatrixWorld(true);cam.updateMatrixWorld(true);const item=set.getObjectByName(data[0]);const pt=item.localToWorld(B(...data[2])),q=pt.clone().project(cam);assert.ok(Math.abs(q.x)<.85&&Math.abs(q.y)<.84&&q.z>0&&q.z<1,[i,t,'framing',...q.toArray()]);
   const d=pt.clone().sub(cam.position);rc.set(cam.position,d.clone().normalize());rc.near=.04;rc.far=d.length()+.095;
   const h=rc.intersectObjects([set,...Object.values(actors).map(a=>a.mesh)],true).find(h=>{for(let o=h.object;o;o=o.parent)if(!o.visible)return false;const m=Array.isArray(h.object.material)?h.object.material[h.face.materialIndex]:h.object.material;return !(m.transparent&&m.opacity<.65);});
   let ok=false;for(let o=h?.object;o;o=o.parent)if(o===item){ok=true;break;} assert.ok(ok,[i,t,data[0],h?.object?.name,h?.object?.material?.name]);
  }
 }
});
