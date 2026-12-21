import {test} from 'node:test';import assert from 'node:assert/strict';
import {T,read,readClip,frameCamera,applyProps,block,curve,footing,still,actorFrom,perform,B,decode} from './authoring/posed_court.mjs';
const m=JSON.parse(read('art/units/E06.json')).shots,dump=process.env.M3_E06_DUMP==='1';
const cache=new Map(),assets=p=>{if(!cache.has(p))cache.set(p,decode(p));return cache.get(p)};
const parent=(o,n)=>{for(;o;o=o.parent)if(o===n)return true;return false;},wp=o=>o.getWorldPosition(new T.Vector3());
const marks={
1:[[.15,'interview_unsigned_form',-.098,.041,.799],[3.1,'denis'],[4.56,'denis'],[5.7,'denis'],[9.85,'inspector'],[11.2,'inspector'],[12.55,'inspector']],
2:[[.10,'interview_unsigned_form',-.098,.041,.799],[3.19,'vera'],[4.3,'vera'],[5.8,'vera'],[9.85,'inquiry_private_display',.332,.399,1],[11.3,'inquiry_private_display',.349,.399,.923],[12.35,'inquiry_private_display',.53,.399,.913]]
};
for(const id of [1,2])test('E06 valid opening inquiry lens '+id,async()=>{
 const v=m['E06.S05.P0'+id],raw=JSON.parse(read(v.clip)),c=readClip(raw,curve),scene=new T.Scene(),scenery=(await assets(v.model)).clone(true),camera=new T.PerspectiveCamera(42,16/9,.025,100);
 scenery.traverse(o=>{if(o.userData?.stageGrantOnly===true)o.visible=false});scene.add(scenery);const w={scenery,actors:{},n:{}};
 for(const e of v.cast){const a=actorFrom(await assets(e.model),e.role,new T.Texture());w.actors[e.role]=a;for(const [k,meshes]of Object.entries(a.uniforms))for(const o of meshes)o.visible=k===(raw.actors[e.role].costume||'trainee');for(const o of a.carrier)o.visible=false;scene.add(a.group);}
 let peak={err:0},n=0,incoming=0,min=3,pres=0,bad=[];
 const ts=new Set([...Array(151)].map((_,i)=>i/10));for(const q of marks[id])ts.add(q[0]);
 for(const t of [...ts].sort((a,b)=>a-b)){
  const here=marks[id].filter(u=>u[0]===t);const positions=[],blocks={};
  for(const [who,a]of Object.entries(w.actors)){const bl=blocks[who]=block(c,who,t,footing,still);perform(a,bl,{},t,t,'measured',null);a.group.updateMatrixWorld(true);positions.push(bl.pos);
   for(const [side,h]of Object.entries(bl.hands))if(h.values[3]>.989){const delta=wp(a.bones['hand_'+side]).lerp(wp(a.bones['middle_01_'+side]),.68).distanceTo(B(...h.values));if(t<.5)incoming=Math.max(incoming,delta);else {n++;if(delta>peak.err)peak={err:delta,t,who,side};}}
   if(here.length)a.mesh.traverse(o=>{if(o.isSkinnedMesh){o.skeleton.update();o.computeBoundingSphere()}});
  }
  for(const [i,p]of positions.entries())for(const q of positions.slice(i+1))min=Math.min(min,p.distanceTo(q));
  applyProps(w,c,t,T,B);frameCamera(camera,c,t,T,B);scene.updateMatrixWorld(true);camera.updateMatrixWorld();
  const rayhits=(pt,ignore,margin)=>{const dir=pt.clone().sub(camera.position),ray=new T.Raycaster(camera.position.clone(),dir.clone().normalize(),0,dir.length()-margin),obs=[];scene.traverseVisible(o=>{if(o.isMesh&&(!ignore||!parent(o,ignore)))obs.push(o)});return ray.intersectObjects(obs,false).filter(h=>!(h.object.material?.transparent&&h.object.material.opacity<.65)).map(h=>h.object.name||h.object.parent?.name);};
  for(const [,name,x,y,z]of here){const actor=w.actors[name],item=actor?.group||scenery.getObjectByName(name),b=blocks[name],forward=actor?B(Math.sin(b.yaw),-Math.cos(b.yaw),0):null,pt=actor?wp(actor.bones.head).addScaledVector(forward,.081).add(B(0,0,.057)):item.localToWorld(B(x,y,z)),v=pt.clone().project(camera);let hit;if(Math.abs(v.x)>.92||Math.abs(v.y)>.92||v.z<=0||v.z>=1)hit='outside '+[v.x,v.y].map(x=>x.toFixed(2));else if(!item.visible)hit='hidden';else if(actor&&forward.dot(camera.position.clone().sub(pt).normalize())<.2)hit='back of head';else hit=rayhits(pt,item,.007)[0];if(hit)bad.push([t,name,hit]);else pres++;}
 }
 if(dump)console.log(id,{peak,n,incoming,min,pres,bad});
 assert.ok(min>1.3,'root overlap '+min);assert.ok(n>20); /* Incoming source hand target is diagnostic only; the actual seam is compared byte-for-byte in Python. */assert.ok(peak.err<.016,'bad measured desk support '+JSON.stringify(peak));assert.deepEqual(bad,[]);assert.equal(pres,marks[id].length);
});
