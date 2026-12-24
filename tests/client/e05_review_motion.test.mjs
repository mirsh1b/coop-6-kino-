// Real glTFs and production Three posing; independent game playback is still required.
import {test} from 'node:test';import assert from 'node:assert/strict';
import {T,read,readClip,sample,frameCamera,applyProps,block,curve,footing,still,actorFrom,perform,B,decode,glb} from './authoring/posed_court.mjs';
import {attachDressing} from '../../assets/visual/stage.mjs';
const m=JSON.parse(read('art/units/E05.json')).shots,cache=new Map(),assets=p=>{if(!cache.has(p))cache.set(p,decode(p));return cache.get(p)};
const parent=(o,n)=>{for(;o;o=o.parent)if(o===n)return true;return false;},wp=o=>o.getWorldPosition(new T.Vector3());
const marks={
7:[[5.1,'review_blue_lid',0,-.12,.025],[12.9,'review_speaker',3.971,-.66,1.26],[15.65,'review_monitor_d',4.059,-1.40,1.262]],
8:[[5.75,'review_monitor_v',4.059,.08,1.263],[7.6,'review_rec_lamp',4.052,.209,1.146],[14.5,'review_blue_lid',0,-.12,.025]],
9:[[1.9,'review_monitor_d',4.059,-1.4,1.265],[2.65,'review_monitor_d',4.059,-1.47,1.24],[4.55,'review_monitor_d',4.059,-1.33,1.24]],
10:[[1.5,'review_monitor_v',4.059,.08,1.265],[3.25,'review_monitor_v',4.059,.02,1.24],[5.16,'review_monitor_v',4.059,.15,1.24]]};
for(const id of [7,8,9,10])test('E05 east wing actual stage '+id,async()=>{
 let peak=0,count=0,pres=0,min=3,worst=[],bad=[];const v=m['E05.S03.P'+String(id).padStart(2,'0')],raw=JSON.parse(read(v.clip)),c=readClip(raw,curve),scene=new T.Scene(),scenery=(await assets(v.model)).clone(true),camera=new T.PerspectiveCamera(42,16/9,.025,100);
 scenery.traverse(o=>{if(o.userData?.stageGrantOnly===true)o.visible=false});scene.add(scenery);attachDressing(scenery,await assets(v.dressing.model));const w={scenery,actors:{},n:{}};
 for(const e of v.cast){const a=actorFrom(await assets(e.model),e.role,new T.Texture());w.actors[e.role]=a;for(const [k,meshes]of Object.entries(a.uniforms))for(const o of meshes)o.visible=k===(raw.actors[e.role].costume||'trainee');for(const o of a.carrier)o.visible=false;scene.add(a.group);}
 const names=glb(v.dressing.model).images.map(i=>i.name).sort();assert.deepEqual(names,['review_public_menu','review_'+({7:'actor',8:'cuff',9:'wave',10:'packet'}[id])].sort());assert.equal(!!scenery.getObjectByName('review_rec_lamp'),id===8);
 for(const t of [...new Set([...Array(raw.duration*10+1)].map((_,i)=>i/10).concat(marks[id].map(q=>q[0])))].sort((a,b)=>a-b)){
  const here=marks[id].filter(q=>q[0]===t),pos=[];
  for(const [who,a]of Object.entries(w.actors)){const bl=block(c,who,t,footing,still);perform(a,bl,{},t,t,'measured',null);a.group.updateMatrixWorld(true);pos.push([who,bl.pos]);
   if(here.length)a.mesh.traverse(o=>{if(o.isSkinnedMesh){o.skeleton.update();o.computeBoundingSphere()}});
   for(const [side,h]of Object.entries(bl.hands))if(h.values[3]>.989){const d=wp(a.bones['hand_'+side]).lerp(wp(a.bones['middle_01_'+side]),.68).distanceTo(B(...h.values));peak=Math.max(peak,d);count++;}
  }
  for(const [i,[who,p]]of pos.entries())for(const [wh,q]of pos.slice(i+1)){const d=p.distanceTo(q);if(d<min){min=d;worst=[t,who,wh];}}
  applyProps(w,c,t,T,B);frameCamera(camera,c,t,T,B);scene.updateMatrixWorld(true);camera.updateMatrixWorld();
  // Keep the personal monitor insert intact; once its owner leaves, the
  // monitor, both walking characters and the room must not collapse into one back.
  if(id===9&&[7.1,7.8,8.5,9.4,10.6,12.4].includes(t)){
   for(const role of ['denis','vera']){
    const actor=w.actors[role],point=wp(actor.bones.head),ndc=point.clone().project(camera);
    assert.ok(camera.position.distanceTo(point)>1.45&&Math.abs(ndc.x)<.85&&Math.abs(ndc.y)<.80&&ndc.z>0&&ndc.z<1,role+' departure not readable at '+t);
   }
  }
  for(const [,name,x,y,z]of here){const o=scenery.getObjectByName(name),pt=o.localToWorld(B(x,y,z)),v=pt.clone().project(camera),dir=pt.clone().sub(camera.position),ray=new T.Raycaster(camera.position.clone(),dir.clone().normalize(),0,dir.length()-.007),obs=[];scene.traverseVisible(ch=>{if(ch.isMesh&&!parent(ch,o))obs.push(ch)});const hits=ray.intersectObjects(obs,false).filter(h=>!(h.object.material?.transparent&&h.object.material.opacity<.65));const fail=(!o.visible?'hidden':Math.abs(v.x)>.93||Math.abs(v.y)>.93||v.z<=0||v.z>=1?'frame '+[v.x,v.y].map(x=>x.toFixed(2)).join(','):hits[0]?.object?.name);if(fail)bad.push([t,name,fail]);else pres++;}
 }
 if(process.env.M3_E05_DUMP==='1')console.log({id,peak,count,min,worst,pres,bad});assert.ok(min>.42,'shared root overlap '+[min,...worst]);assert.ok(peak<.018,'rail palm '+peak);if(id<=8)assert.ok(count>170);assert.deepEqual(bad,[]);assert.equal(pres,marks[id].length);
});
