import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';
import {T,read,readClip,sample,frameCamera,applyProps,block,curve,footing,still,actorFrom,perform,B,glb,decode} from './authoring/posed_court.mjs';
const grants=JSON.parse(read('art/units/E03.json')).shots;
const g=[grants['E03.S01.P05'],grants['E03.S01.P06']],clips=g.map(v=>JSON.parse(read(v.clip)));
test('two actual approaching queues, role-private prints and physical pickups inside the same final twelve seconds',()=>{
 assert.equal(clips[0].duration,12);assert.deepEqual(clips[0].actors,clips[1].actors);assert.deepEqual(clips[0].props,clips[1].props);assert.notDeepEqual(clips[0].camera,clips[1].camera);
 const c=readClip(clips[0],curve);assert.equal(c.actors.size,12);
 for(const [role,id,at] of [['denis','court_award_d',.76],['vera','court_award_v',4.52]]){
  const pp=c.props.get(id).transform,grip=c.actors.get(role).hands[role==='denis'?'l':'r'].keys;
  assert.ok(Math.abs(sample(pp,0)[2]-.479)<.001);assert.ok(Math.abs(sample(pp,at)[2]-.479)<.001);assert.ok(sample(pp,at+1.5)[2]>.99);
  assert.ok(sample(grip,at)[3]>.99);assert.ok(sample(pp,8.5)[2]>1.2);
 }
 const w=glb(g[0].dressing.model),v=glb(g[1].dressing.model);
 const textured=doc=>doc.nodes.filter(n=>doc.meshes[n.mesh].primitives.some(p=>doc.materials[p.material].pbrMetallicRoughness.baseColorTexture)).map(n=>n.name);
 assert.deepEqual(textured(w),['court_award_d']);assert.deepEqual(textured(v),['court_award_v']);
});
test('the actually printed material survives the moving cast in both different final lenses',async()=>{
 for(const [i,s] of g.entries()){
  const scene=new T.Scene(),set=await decode(s.model),detail=await decode(s.dressing.model);set.add(detail);scene.add(set);
  const c=readClip(clips[i],curve),actors={},world={actors,scenery:set,n:{},defaults:[]},cam=new T.PerspectiveCamera(45,16/9,.06,110),rc=new T.Raycaster();
  for(const a of s.cast){const actor=actors[a.role]=actorFrom(await decode(a.model),a.role,new T.Texture());scene.add(actor.group);}
  for(const t of (i?[6.54,7.27,8.60,9.0,9.35,11.8]:[7.80,8.60,9.0,9.35])){
   for(const [role,actor] of Object.entries(actors)){perform(actor,block(c,role,t,footing,still),{speaker:null,mouth:0},t,t,'measured','base');actor.group.updateMatrixWorld(true);actor.mesh.traverse(o=>{if(o.isSkinnedMesh){o.skeleton.update();o.computeBoundingSphere();if(o.boundingBox)o.computeBoundingBox();}});}
   applyProps(world,c,t,T,B);frameCamera(cam,c,t,T,B);cam.updateMatrixWorld(true);scene.updateMatrixWorld(true);
   const name=i?'court_award_v':'court_award_d',item=set.getObjectByName(name);
   const coords=[[0,-.0031,0],[.075,-.0031,.025],[-.075,-.0031,.025]];
   let seen=0;const failures=[];for(const pt of coords){const target=item.localToWorld(B(...pt)),q=target.clone().project(cam);
    if(Math.abs(q.x)>=.84||Math.abs(q.y)>=.82||q.z<=0||q.z>=1){failures.push(q.toArray());continue;}
    const d=target.clone().sub(cam.position);rc.set(cam.position,d.clone().normalize());rc.near=.06;rc.far=d.length()+.01;
    const h=rc.intersectObjects([set,...Object.values(actors).map(a=>a.mesh)],true).find(h=>{for(let o=h.object;o;o=o.parent)if(!o.visible)return false;return true;});
    let owner=null;for(let o=h?.object;o;o=o.parent){for(const [r,a] of Object.entries(actors))if(o===a.group)owner=r;}failures.push([h?.object?.name,owner,cam.position.toArray()]);for(let o=h?.object;o;o=o.parent)if(o===item){seen++;break;}
   }assert.ok(seen>=2,name+' '+t+' only '+seen+'/3 visible: '+JSON.stringify(failures));
  }
 }
});
