import {test} from 'node:test';import assert from 'node:assert/strict';
import {T,read,readClip,frameCamera,applyProps,block,curve,footing,still,actorFrom,perform,B,decode,glb} from './authoring/posed_court.mjs';
import {attachDressing} from '../../assets/visual/stage.mjs';
const m=JSON.parse(read('art/units/E10.json')).shots,dump=process.env.M3_E10_DUMP==='1';
const cache=new Map(),assets=p=>{if(!cache.has(p))cache.set(p,decode(p));return cache.get(p)};
const parent=(o,n)=>{for(;o;o=o.parent)if(o===n)return true;return false;},wp=o=>o.getWorldPosition(new T.Vector3());
const marks={
'05.01':[[2.41,'archivist',0,0,0],[6.02,'contest_carbon_leaf',.095,-.027,.007],[9.15,'contest_carbon_leaf',.055,-.032,.006]],
'05.02':[[2.45,'archivist',0,0,0],[6.02,'contest_carbon_leaf',.088,-.03,.007],[9.17,'contest_source_leaf',-.031,.02,.006]],
'05.03':[[3.64,'contest_read_radio',.012,-.056,.048],[7.94,'contest_source_leaf',.085,-.038,.006]],
'05.04':[[2.8,'contest_read_radio',.012,-.056,.048],[7.75,'contest_verified_leaf',.083,-.045,.007]],
'05.07':[[2.75,'major',0,0,0],[5.66,'contest_source_leaf',.080,-.035,.007]],
'05.08':[[2.83,'major',0,0,0],[6.27,'contest_source_leaf',.082,-.034,.007]],
'06A.01':[[3.97,'contest_correction_leaf',.094,-.029,.006],[6.62,'contest_correction_leaf',.072,-.025,.006],[9.62,'contest_verified_leaf',.052,-.031,.006]],
'06A.02':[[4.06,'contest_correction_leaf',.094,-.029,.006],[7.02,'contest_correction_leaf',.077,-.029,.006],[10.49,'contest_verified_leaf',.067,-.033,.006]]
};
for(const id of Object.keys(marks))test('E10 live geometry lens '+id,async()=>{
 const [sc,num]=id.split('.');
 const v=m['E10.S'+sc+'.P'+num],raw=JSON.parse(read(v.clip||(v.performances.M||v.performances.A).clip)),c=readClip(raw,curve),scene=new T.Scene(),scenery=(await assets(v.model)).clone(true),camera=new T.PerspectiveCamera(42,16/9,.025,100);
 scenery.traverse(o=>{if(o.userData?.stageGrantOnly===true)o.visible=false});scene.add(scenery);attachDressing(scenery,await assets(v.dressing.model));const w={scenery,actors:{},n:{}};
 for(const e of v.cast){const a=actorFrom(await assets(e.model),e.role,new T.Texture());w.actors[e.role]=a;for(const [k,meshes]of Object.entries(a.uniforms))for(const o of meshes)o.visible=k===(raw.actors[e.role].costume||'trainee');for(const o of a.carrier)o.visible=false;scene.add(a.group);}
 assert.deepEqual(glb(v.dressing.model).images.map(i=>i.name),['source_stub','carbon_stub','check_stub',...(sc==='06A'?['correct_stub']:[])]);
 let peak={err:0},n=0,min=3,worst=[],pres=0,bad=[];
 const ts=new Set([...Array(raw.duration*10+1)].map((_,i)=>i/10));for(const q of marks[id])ts.add(q[0]);
 for(const t of [...ts].sort((a,b)=>a-b)){
  const here=marks[id].filter(u=>u[0]===t);const positions=[];
  for(const [who,a]of Object.entries(w.actors)){const bl=block(c,who,t,footing,still);perform(a,bl,{},t,t,'measured',null);a.group.updateMatrixWorld(true);positions.push([who,bl.pos]);
   for(const [side,h]of Object.entries(bl.hands))if(who==='archivist'&&h.values[3]>.989){const delta=wp(a.bones['hand_'+side]).lerp(wp(a.bones['middle_01_'+side]),.68).distanceTo(B(...h.values));n++;if(delta>peak.err)peak={err:delta,t,who,side};}
   if(here.length)a.mesh.traverse(o=>{if(o.isSkinnedMesh){o.skeleton.update();o.computeBoundingSphere()}});
  }
  for(const [i,[who,p]]of positions.entries())for(const [wh,q] of positions.slice(i+1)){const d=p.distanceTo(q);if(d<min){min=d;worst=[t,who,wh];}}
  applyProps(w,c,t,T,B);frameCamera(camera,c,t,T,B);scene.updateMatrixWorld(true);camera.updateMatrixWorld();
  const rayhits=(pt,ignore,margin)=>{const dir=pt.clone().sub(camera.position),ray=new T.Raycaster(camera.position.clone(),dir.clone().normalize(),0,dir.length()-margin),obs=[];scene.traverseVisible(o=>{if(o.isMesh&&(!ignore||!parent(o,ignore)))obs.push(o)});return ray.intersectObjects(obs,false).filter(h=>!(h.object.material?.transparent&&h.object.material.opacity<.65)).map(h=>h.object.name||h.object.parent?.name);};
  for(const [,name,x,y,z]of here){const a=w.actors[name],item=a?.group||scenery.getObjectByName(name),pt=a?wp(a.bones.head).add(B(0,0,-.045)):item.localToWorld(B(x,y,z)),v=pt.clone().project(camera);let hit;if(Math.abs(v.x)>.92||Math.abs(v.y)>.92||v.z<=0||v.z>=1)hit='outside '+[v.x,v.y].map(x=>x.toFixed(2));else if(!item.visible)hit='hidden';else hit=rayhits(pt,item,.007)[0];if(hit)bad.push([t,name,hit]);else pres++;}
 }
 if(dump)console.log(id,{peak,n,min,worst,pres,bad});
 assert.ok(min>.40,'root overlap '+min);assert.ok(peak.err<.021,'bad measured contact '+JSON.stringify(peak));assert.deepEqual(bad,[]);assert.equal(pres,marks[id].length);
});
