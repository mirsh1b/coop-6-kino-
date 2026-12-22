import {test} from 'node:test';
import assert from 'node:assert/strict';
import {T,read,readClip,frameCamera,applyProps,block,curve,footing,still,actorFrom,perform,B,decode}
  from './authoring/posed_court.mjs';
import {attachDressing} from '../../assets/visual/stage.mjs';

// The actual two restored authorizations in recipe d grant these uniforms and
// these eight actors. Do not invent geometry for the two absent optional people.
const row=JSON.parse(read('art/units/E09.json')).shots['E09.S04.P04'];
const roles=new Set(['denis','vera','older','adultb','archivist','lida','asya','adulta']);
const under=(o,p)=>{for(;o;o=o.parent)if(o===p)return true;return false;};

test('reversed indoor entry clears the two-second face and six-second coat while retaining the work subject',async()=>{
  const c=readClip(JSON.parse(read(row.performances.IV.clip)),curve);
  const scene=new T.Scene(),camera=new T.PerspectiveCamera(32,16/9,.045,110),scenery=await decode(row.model);
  scene.add(scenery,camera);attachDressing(scenery,await decode(row.dressing.model));
  scenery.traverse(o=>{if(o.userData?.stageGrantOnly===true)o.visible=false});
  const host={actors:{},scenery,n:{}};
  for(const entry of row.cast.filter(e=>roles.has(e.role))){
    const a=actorFrom(await decode(entry.model),entry.role,new T.Texture());host.actors[entry.role]=a;scene.add(a.group);
    const wanted=c.actors.get(entry.role)?.costume==='everyday'?'everyday':'elite';
    for(const [tier,meshes]of Object.entries(a.uniforms))for(const m of meshes)m.visible=tier===wanted;
    for(const m of a.carrier)m.visible=false;
  }
  for(const t of [.25,.5,.75,1,1.5,2,2.5,3.5,4.5,5.5,6.5,7.5,8,9]){
    for(const [role,a]of Object.entries(host.actors)){
      perform(a,block(c,role,t,footing,still),{speaker:null,mouth:0},t,t,'measured','IV');
      a.group.updateMatrixWorld(true);a.mesh.traverse(m=>{if(m.isSkinnedMesh){m.skeleton.update();m.computeBoundingSphere()}});
    }
    applyProps(host,c,t,T,B);frameCamera(camera,c,t,T,B);scene.updateMatrixWorld(true);camera.updateMatrixWorld();
    const bodies=[],objects=[];for(const a of Object.values(host.actors))a.mesh.traverseVisible(m=>{if(m.isMesh)bodies.push(m)});
    scene.traverseVisible(m=>{if(m.isMesh&&m.material?.opacity>=.65)objects.push(m)});
    let count=0;for(const x of [-.7,-.35,0,.35,.7])for(const y of [-.48,0,.48]){
      const ray=new T.Raycaster();ray.setFromCamera(new T.Vector2(x,y),camera);ray.near=camera.near;ray.far=.48;
      if(ray.intersectObjects(bodies,false).some(h=>!(h.object.material?.opacity<.65)))count++;
    }
    assert.ok(count<=(t<.75?7:2),`${t}s: ${count}/15 central rays enter a nearby actor`);
    const prop=t===2.5||t===4.5,person=t===6.5;if(!(prop||person))continue;
    const target=prop?scenery.getObjectByName('p09_inner_device'):host.actors.older.group;
    const spot=prop?target.localToWorld(B(0,0,.018)):host.actors.older.bones.head.getWorldPosition(new T.Vector3()).add(B(0,0,.05));
    const ndc=spot.clone().project(camera),v=spot.clone().sub(camera.position);
    assert.ok(Math.abs(ndc.x)<.8&&Math.abs(ndc.y)<.8&&ndc.z>0&&ndc.z<1,`${t}s: required work or listener is out of frame`);
    const ray=new T.Raycaster(camera.position.clone(),v.clone().normalize(),camera.near,v.length()-.018);
    assert.equal(ray.intersectObjects(objects.filter(o=>!under(o,target)),false)[0]?.object?.name,undefined,`${t}s: work subject is obstructed`);
  }
});
