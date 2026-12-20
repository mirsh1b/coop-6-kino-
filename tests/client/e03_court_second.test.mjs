import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';
import {T,read,readClip,sample,frameCamera,applyProps,block,curve,footing,still,actorFrom,perform,B,glb,decode} from './authoring/posed_court.mjs';
const grants=JSON.parse(read('art/units/E03.json')).shots;
const g=[grants['E03.S01.P03'],grants['E03.S01.P04']],clips=g.map(v=>JSON.parse(read(v.clip)));
test('both seats see the same wind, catch and shoe stop; only the second seat gets the local licensed still',()=>{
 assert.deepEqual(clips[0].actors,clips[1].actors);assert.deepEqual(clips[0].props,clips[1].props);assert.notDeepEqual(clips[0].camera,clips[1].camera);
 assert.equal(clips[0].duration,16);assert.equal(g[0].portraits,undefined);
 assert.ok(!glb(g[0].dressing.model).nodes.some(n=>n.name==='court_monitor_still'));assert.ok(glb(g[1].dressing.model).nodes.some(n=>n.name==='court_monitor_still'));
 assert.equal(g[1].portraits.length,1);assert.equal(g[1].portraits[0].visibility,'vera');assert.equal(read(g[1].portraits[0].photo).subarray(8,12).toString(),'WEBP');
 const c=readClip(clips[0],curve),p=c.props;let high=0;for(let t=0;t<=16;t+=.25)high=Math.max(high,sample(p.get('court_sheet').transform,t)[2]);assert.ok(high>.89);
 const f=c.actors.get('vera').feet.l;for(const t of [4.57,4.78,4.96]){
  const v=sample(f,t),b=sample(p.get('court_case').transform,t);const d=Math.hypot(v[0]-b[0],v[1]-b[1]);assert.ok(d>.165&&d<.27,'wheel case did not approach the planted shoe');assert.ok(v[2]<.08);
 }
 assert.deepEqual(sample(p.get('court_case').transform,6),sample(p.get('court_case').transform,16));
 assert.ok(Math.abs(sample(p.get('court_puck').transform,15)[2]-sample(p.get('court_sheet').transform,15)[2])<.002);
});
test('the physical paper and the authorized screen surface are readable past the actors, not just in camera projection',async()=>{
 for(const [i,s] of g.entries()){
  const scene=new T.Scene(),set=await decode(s.model),detail=await decode(s.dressing.model);set.add(detail);scene.add(set);
  const c=readClip(clips[i],curve),actors={},world={actors,scenery:set,n:{},defaults:[]},cam=new T.PerspectiveCamera(45,16/9,.06,110),rc=new T.Raycaster();
  for(const a of s.cast){const actor=actors[a.role]=actorFrom(await decode(a.model),a.role,new T.Texture());scene.add(actor.group);}
  for(const t of (i?[11.3,12,12.7]:[3.4,8.75,9.2,10.3])){
   for(const [role,actor] of Object.entries(actors)){perform(actor,block(c,role,t,footing,still),{speaker:null,mouth:0},t,t,'measured','base');actor.group.updateMatrixWorld(true);actor.mesh.traverse(o=>{if(o.isSkinnedMesh){o.skeleton.update();o.computeBoundingSphere();if(o.boundingBox)o.computeBoundingBox();}});}
   applyProps(world,c,t,T,B);frameCamera(cam,c,t,T,B);cam.updateMatrixWorld(true);scene.updateMatrixWorld(true);
   const name=i?'court_monitor_still':'court_sheet',item=set.getObjectByName(name);
   const coords=i?[[2.84,3.151,1.52],[2.67,3.151,1.57],[3.01,3.151,1.57]]:[[0,0,.001],[.08,.042,.001],[-.075,.035,.001]];
   let seen=0;const failures=[];for(const pt of coords){const target=i?B(...pt):item.localToWorld(B(...pt)),q=target.clone().project(cam);
    if(Math.abs(q.x)>=.84||Math.abs(q.y)>=.82||q.z<=0||q.z>=1){failures.push(q.toArray());continue;}
    const d=target.clone().sub(cam.position);rc.set(cam.position,d.clone().normalize());rc.near=.06;rc.far=d.length()+.01;
    const h=rc.intersectObjects([set,...Object.values(actors).map(a=>a.mesh)],true).find(h=>{for(let o=h.object;o;o=o.parent)if(!o.visible)return false;return true;});
    failures.push(h?.object?.name??[name,item.type,item.children.length,item.position.toArray(),target.toArray(),d.length(),rc.intersectObject(item,true).slice(0,2).map(h=>[h.distance,h.object?.name]),cam.position.toArray()]);for(let o=h?.object;o;o=o.parent)if(o===item){seen++;break;}
   }assert.ok(seen>=2,name+' '+t+' only '+seen+'/3 visible: '+JSON.stringify(failures));
  }
 }
});
