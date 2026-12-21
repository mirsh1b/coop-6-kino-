import {test} from 'node:test';import assert from 'node:assert/strict';
import {T,read,readClip,frameCamera,applyProps,block,curve,footing,still,actorFrom,perform,B,decode,glb} from './authoring/posed_court.mjs';
import {attachDressing} from '../../assets/visual/stage.mjs';
const m=JSON.parse(read('art/units/E07.json')).shots,dump=process.env.M3_E07_DUMP==='1';
const cache=new Map(),assets=p=>{if(!cache.has(p))cache.set(p,decode(p));return cache.get(p)};
const parent=(o,n)=>{for(;o;o=o.parent)if(o===n)return true;return false;},wp=o=>o.getWorldPosition(new T.Vector3());
const marks={
1:[[.25,'receipt_sheet',.007,.002,.006],[3.3,'receipt_pencil',-.043,.000,.004],[16.4,'receipt_radio_light',0,0,.002],[20.7,'receipt_radio',.021,-.054,.045]],
2:[[.25,'receipt_sheet',.037,-.014,.01],[9.2,'receipt_sleeve',.053,-.035,.007],[12.72,'receipt_sleeve',.058,.047,.009],[17.31,'receipt_radio_light',0,0,.002]],
5:[[1.8,'receipt_radio_light',0,0,.002],[14.5,'vera',0,0,0]],
6:[[2.14,'receipt_radio_light',0,0,.002],[13,'denis',0,0,0]],
7:[[2,'vera',0,0,0],[6.71,'vera',0,0,0]],
8:[[2.09,'denis',0,0,0],[7.54,'denis',0,0,0]]
};
for(const id of [1,2,5,6,7,8])test('E07 actual body lens '+id,async()=>{
 const v=m['E07.S04.P0'+id],raw=JSON.parse(read(v.clip||v.performances.R1.clip)),c=readClip(raw,curve),scene=new T.Scene(),scenery=(await assets(v.model)).clone(true),camera=new T.PerspectiveCamera(42,16/9,.025,100);
 scenery.traverse(o=>{if(o.userData?.stageGrantOnly===true)o.visible=false});scene.add(scenery);attachDressing(scenery,await assets(v.dressing.model));const w={scenery,actors:{},n:{}};
 for(const e of v.cast){const a=actorFrom(await assets(e.model),e.role,new T.Texture());w.actors[e.role]=a;for(const [k,meshes]of Object.entries(a.uniforms))for(const o of meshes)o.visible=k===(raw.actors[e.role].costume||'trainee');for(const o of a.carrier)o.visible=false;scene.add(a.group);}
 assert.deepEqual(glb(v.dressing.model).images.map(i=>i.name),['handover_card']);
 let peak={err:0},n=0,min=3,pres=0,bad=[];
 const ts=new Set([...Array(raw.duration*10+1)].map((_,i)=>i/10));for(const q of marks[id])ts.add(q[0]);
 for(const t of [...ts].sort((a,b)=>a-b)){
  const here=marks[id].filter(u=>u[0]===t);const positions=[];
  for(const [who,a]of Object.entries(w.actors)){const bl=block(c,who,t,footing,still);perform(a,bl,{},t,t,'measured',null);a.group.updateMatrixWorld(true);positions.push(bl.pos);
   for(const [side,h]of Object.entries(bl.hands))if(h.values[3]>.989){const delta=wp(a.bones['hand_'+side]).lerp(wp(a.bones['middle_01_'+side]),.68).distanceTo(B(...h.values));n++;if(delta>peak.err)peak={err:delta,t,who,side};}
   if(here.length)a.mesh.traverse(o=>{if(o.isSkinnedMesh){o.skeleton.update();o.computeBoundingSphere()}});
  }
  for(const [i,p]of positions.entries())for(const q of positions.slice(i+1))min=Math.min(min,p.distanceTo(q));
  applyProps(w,c,t,T,B);frameCamera(camera,c,t,T,B);scene.updateMatrixWorld(true);camera.updateMatrixWorld();
  const rayhits=(pt,ignore,margin)=>{const dir=pt.clone().sub(camera.position),ray=new T.Raycaster(camera.position.clone(),dir.clone().normalize(),0,dir.length()-margin),obs=[];scene.traverseVisible(o=>{if(o.isMesh&&(!ignore||!parent(o,ignore)))obs.push(o)});return ray.intersectObjects(obs,false).filter(h=>!(h.object.material?.transparent&&h.object.material.opacity<.65)).map(h=>h.object.name||h.object.parent?.name);};
  for(const [,name,x,y,z]of here){const a=w.actors[name],item=a?.group||scenery.getObjectByName(name),pt=a?wp(a.bones.head).add(B(0,0,-.045)):item.localToWorld(B(x,y,z)),v=pt.clone().project(camera);let hit;if(Math.abs(v.x)>.92||Math.abs(v.y)>.92||v.z<=0||v.z>=1)hit='outside '+[v.x,v.y].map(x=>x.toFixed(2));else if(!item.visible)hit='hidden';else hit=rayhits(pt,item,.007)[0];if(hit)bad.push([t,name,hit]);else pres++;}
 }
 if(dump)console.log(id,{peak,n,min,pres,bad});
 assert.ok(min>.62,'root overlap '+min);if(id<=2)assert.ok(n>60);assert.ok(peak.err<.016,'bad measured contact '+JSON.stringify(peak));assert.deepEqual(bad,[]);assert.equal(pres,marks[id].length);
});
