import test from 'node:test';import assert from 'node:assert/strict';
import {T,read,readClip,sample,frameCamera,applyProps,block,curve,footing,still,actorFrom,perform,B,glb,decode} from './authoring/posed_court.mjs';
const grants=JSON.parse(read('art/units/E03.json')).shots;
const jobs=[7,8,9].map(n=>grants['E03.S05.P0'+n]);
test('moving stand has rolling tyres, not a sliding placard; the neutral and marked works contain different geometry',()=>{
 for(const [i,s] of jobs.entries()){const c=readClip(JSON.parse(read(s.clip)),curve),r=i===1?'vera':'denis';assert.deepEqual([...c.actors.keys()],[r]);assert.equal(c.duration,6);
  assert.equal(c.props.has('private_map_edge'),i!==1);assert.equal(sample(c.props.get('depart_reflection').visible,4)[0],0);assert.equal(sample(c.props.get('depart_reflection').visible,5)[0],1);
  const a=sample(c.props.get('depart_stand').transform,0),b=sample(c.props.get('depart_stand').transform,6);assert.ok(Math.abs((b[0]-a[0])+4.53)<.001);const wheel=c.props.get('depart_wheel_lb').transform;assert.ok(Math.abs((sample(wheel,6)[4]-sample(wheel,0)[4])*Math.PI/180*.074-(b[0]-a[0]))<.001);
  const doc=glb(s.dressing.model),pg=doc.nodes.find(o=>o.name==='private_map_edge');if(i!==1){const mats=doc.meshes[pg.mesh].primitives.map(p=>doc.materials[p.material].name);assert.equal(mats.includes('ink'),i===2);}else assert.ok(!pg);
 }
});
test('the moving sign, final lamp image and private appearance are optically visible in both physical rear-window views',async()=>{
 for(const [i,s] of jobs.entries()){
  const scene=new T.Scene(),set=await decode(s.model),detail=await decode(s.dressing.model);set.add(detail);scene.add(set);const actors={};for(const a of s.cast){const actor=actors[a.role]=actorFrom(await decode(a.model),a.role,new T.Texture());scene.add(actor.group);}
  const c=readClip(JSON.parse(read(s.clip)),curve),w={actors,scenery:set,n:{},defaults:[]},cam=new T.PerspectiveCamera(45,16/9,.06,110),rc=new T.Raycaster();
  const data=[[2.5,'depart_stand',[0,-.024,1.30]],[2.78,'depart_stand',[0,-.024,1.30]],[3.3,'depart_stand',[0,-.024,1.30]],[3.56,'depart_stand',[0,-.024,1.30]],[5.3,'depart_reflection',[0,-.0012,0]],[6,'depart_reflection',[0,-.0012,0]]];if(i!==1)data.unshift([.95,'private_map_edge',[-.030,-.004,.012]]);
  for(const [t,name,pt0] of data){for(const [r,a] of Object.entries(actors)){perform(a,block(c,r,t,footing,still),{speaker:null,mouth:0},t,t,'measured','base');a.group.updateMatrixWorld(true);a.mesh.traverse(o=>{if(o.isSkinnedMesh){o.skeleton.update();o.computeBoundingSphere();if(o.boundingBox)o.computeBoundingBox();}});}
   applyProps(w,c,t,T,B);frameCamera(cam,c,t,T,B);scene.updateMatrixWorld(true);cam.updateMatrixWorld(true);const item=set.getObjectByName(name),pt=item.localToWorld(B(...pt0)),q=pt.clone().project(cam);assert.ok(Math.abs(q.x)<.84&&Math.abs(q.y)<.8&&q.z>0&&q.z<1,[i,t,'out',...q.toArray()]);
   const d=pt.clone().sub(cam.position);rc.set(cam.position,d.clone().normalize());rc.near=.04;rc.far=d.length()+.045;
   const h=rc.intersectObjects([set,...Object.values(actors).map(a=>a.mesh)],true).find(h=>{for(let o=h.object;o;o=o.parent)if(!o.visible)return false;const m=Array.isArray(h.object.material)?h.object.material[h.face.materialIndex]:h.object.material;return !(m.transparent&&m.opacity<.65);});
   let ok=false;for(let o=h?.object;o;o=o.parent)if(o===item){ok=true;break;} assert.ok(ok,[i,t,name,h?.object?.name,h?.object?.material?.name]);
  }
 }
});
