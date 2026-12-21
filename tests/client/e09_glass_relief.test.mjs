import {test} from 'node:test';import assert from 'node:assert/strict';
import {T,read,readClip,frameCamera,applyProps,block,curve,footing,still,actorFrom,perform,B,decode,glb} from './authoring/posed_court.mjs';
import {attachDressing} from '../../assets/visual/stage.mjs';
const m=JSON.parse(read('art/units/E09.json')).shots,dump=process.env.M3_E09_DUMP==='1';
const cache=new Map(),assets=p=>{if(!cache.has(p))cache.set(p,decode(p));return cache.get(p)};
const parent=(o,n)=>{for(;o;o=o.parent)if(o===n)return true;return false;},wp=o=>o.getWorldPosition(new T.Vector3());
const marks={
1:[[5.03,'older',0,0,0],[16.91,'press_relief_flap',-.20,.002,.965]],
2:[[8.87,'press_relief_rx_o',.04,-.055,.052],[17.43,'press_relief_flap',-.210,.007,.963]],
5:[[6.12,'press_relief_rx_i',.020,-.053,.052],[14,'older',0,0,0]],
6:[[5.35,'press_relief_rx_o',.020,-.053,.052],[13.31,'older',0,0,0]],
15:[[8.33,'older',0,0,0],[15.1,'older',0,0,0]],
16:[[6.32,'press_partition_clearness',0,0,0],[13.55,'press_partition_clearness',0,0,0]]
};
for(const id of [1,2,5,6,15,16])test('E09 guard and glass lens '+id,async()=>{
 const v=m['E09.S04.P'+String(id).padStart(2,'0')],raw=JSON.parse(read(v.clip||(v.performances.ID||v.performances.A).clip)),c=readClip(raw,curve),scene=new T.Scene(),scenery=(await assets(v.model)).clone(true),camera=new T.PerspectiveCamera(42,16/9,.025,100);
 scenery.traverse(o=>{if(o.userData?.stageGrantOnly===true)o.visible=false});scene.add(scenery);attachDressing(scenery,await assets(v.dressing.model));const w={scenery,actors:{},n:{}};
 for(const e of v.cast){const a=actorFrom(await assets(e.model),e.role,new T.Texture());w.actors[e.role]=a;for(const [k,meshes]of Object.entries(a.uniforms))for(const o of meshes)o.visible=k===(raw.actors[e.role].costume||'trainee');for(const o of a.carrier)o.visible=false;scene.add(a.group);}
 assert.equal(!!scenery.getObjectByName('print_source_mount'),id%2===0);assert.equal(!!scenery.getObjectByName('p09_paper'),id%2===0);
 let peak={err:0},n=0,min=3,worst=[],pres=0,bad=[];
 const ts=new Set([...Array(raw.duration*10+1)].map((_,i)=>i/10));for(const q of marks[id])ts.add(q[0]);
 for(const t of [...ts].sort((a,b)=>a-b)){
  const here=marks[id].filter(u=>u[0]===t);const positions=[];
  for(const [who,a]of Object.entries(w.actors)){const bl=block(c,who,t,footing,still);perform(a,bl,{},t,t,'measured',null);a.group.updateMatrixWorld(true);positions.push([who,bl.pos]);
   for(const [side,h]of Object.entries(bl.hands))if(who==='older'&&h.values[3]>.989){const delta=wp(a.bones['hand_'+side]).lerp(wp(a.bones['middle_01_'+side]),.68).distanceTo(B(...h.values));n++;if(delta>peak.err)peak={err:delta,t,who,side};}
   if(here.length)a.mesh.traverse(o=>{if(o.isSkinnedMesh){o.skeleton.update();o.computeBoundingSphere()}});
  }
  for(const [i,[who,p]]of positions.entries())for(const [wh,q] of positions.slice(i+1)){const d=p.distanceTo(q);if(d<min){min=d;worst=[t,who,wh];}}
  applyProps(w,c,t,T,B);frameCamera(camera,c,t,T,B);scene.updateMatrixWorld(true);camera.updateMatrixWorld();
  const rayhits=(pt,ignore,margin)=>{const dir=pt.clone().sub(camera.position),ray=new T.Raycaster(camera.position.clone(),dir.clone().normalize(),0,dir.length()-margin),obs=[];scene.traverseVisible(o=>{if(o.isMesh&&(!ignore||!parent(o,ignore)))obs.push(o)});return ray.intersectObjects(obs,false).filter(h=>!(h.object.material?.transparent&&h.object.material.opacity<.65)).map(h=>h.object.name||h.object.parent?.name);};
  for(const [,name,x,y,z]of here){const a=w.actors[name],item=a?.group||scenery.getObjectByName(name==='press_partition_clearness'?'press_quiet_room':name),pt=a?wp(a.bones.head).add(B(0,0,-.045)):name==='press_partition_clearness'?B(3.57,-1.23,1.31):item.localToWorld(B(x,y,z)),v=pt.clone().project(camera);let hit;if(Math.abs(v.x)>.92||Math.abs(v.y)>.92||v.z<=0||v.z>=1)hit='outside '+[v.x,v.y].map(x=>x.toFixed(2));else if(!item.visible)hit='hidden';else hit=rayhits(pt,item,.007)[0];if(hit)bad.push([t,name,hit]);else pres++;}
 }
 if(dump)console.log(id,{peak,n,min,worst,pres,bad});
 assert.ok(min>.40,'root overlap '+min);if(id<=2)assert.ok(n>=15);assert.ok(peak.err<.018,'bad measured contact '+JSON.stringify(peak));assert.deepEqual(bad,[]);assert.equal(pres,marks[id].length);
});
