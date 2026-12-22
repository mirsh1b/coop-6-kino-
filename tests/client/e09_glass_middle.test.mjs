import {test} from 'node:test';
import assert from 'node:assert/strict';
import {T,read,readClip,frameCamera,applyProps,block,curve,footing,still,actorFrom,perform,B,decode} from './authoring/posed_court.mjs';
import {attachDressing} from '../../assets/visual/stage.mjs';

const entries=JSON.parse(read('art/units/E09.json')).shots,DUMP=process.env.M1_E09_DUMP==='1';
const cache=new Map(),assets=p=>{if(!cache.has(p))cache.set(p,decode(p));return cache.get(p);};
const wp=o=>o.getWorldPosition(new T.Vector3());
const parent=(o,n)=>{for(;o;o=o.parent)if(o===n)return true;return false;};
const input=(n,iv)=>{const a=entries[`E09.S04.P${String(n).padStart(2,'0')}`];
 const g=iv?a.insideVeraCut:a,clip=g.clip||Object.values(a.performances)[0].clip;
 return {base:a.model,dressing:g.dressing.model,cast:a.cast,raw:JSON.parse(read(clip))};};
function marksFor(n,outside){
 if(n===7||n===8)return outside?[[4.8,'p09_witness_b'],[7.1,'p09_witness_b']]:[[6.2,'older']];
 if(n===9||n===10)return outside?[[7.9,'p09_witness_a'],[8.75,'p09_witness_b']]:[[8.2,'older']];
 if(n===11||n===12)return outside?[[6.1,'asya']]:[[6.5,'older']];
 if(n===13||n===14)return outside?[[5.6,'asya']]:[[6.6,'older']];
 return [];
}
for(const [n,iv,remote] of [[8,false,true],[7,true,true],...[3,4,17,18].map(n=>[n,false]),...Array.from({length:10},(_,i)=>[i+5,true]),...Array.from({length:8},(_,i)=>[i+7,false])]){
 test(`E09.S04 physical cut ${n}${iv?' IV':''}${remote?' remote':''}`,async()=>{
  const {base,dressing,cast,raw}=input(n,iv),outside=!dressing.endsWith('_d.glb'),p=readClip(raw,curve);
  const scenery=(await assets(base)).clone(true),scene=new T.Scene(),camera=new T.PerspectiveCamera(42,16/9,.025,100);
  scenery.traverse(o=>{if(o.userData?.stageGrantOnly===true)o.visible=false});scene.add(scenery);attachDressing(scenery,await assets(dressing));
  const w={scenery,actors:{},n:{}};
  assert.equal(!!scenery.getObjectByName('print_source_mount'),outside);
  assert.equal(!!scenery.getObjectByName('p09_timestamp_card'),outside);
  for(const entry of cast){
   if(remote&&entry.role===(iv?'denis':'vera'))continue;
   if([11,12,13,14].includes(n)&&['marina','gleb'].includes(entry.role))continue;
   const a=actorFrom(await assets(entry.model),entry.role,new T.Texture());w.actors[entry.role]=a;
   for(const [k,meshes]of Object.entries(a.uniforms))for(const o of meshes)o.visible=k===(raw.actors[entry.role].costume||'trainee');
   for(const o of a.carrier)o.visible=false;scene.add(a.group);
  }
  const marks=marksFor(n,outside),times=new Set([...Array(raw.duration*8+1)].map((_,i)=>i/8));for(const q of marks)times.add(q[0]);
  let min=3,minAt=null,peek=0,peekInfo=null,contactCount=0;const obstructed=[];
  for(const t of [...times].sort((a,b)=>a-b)){
   const here=marks.filter(q=>q[0]===t),positions=[];
   for(const [who,a] of Object.entries(w.actors)){
    const pose=block(p,who,t,footing,still);perform(a,pose,{},t,t,'measured',null);a.group.updateMatrixWorld(true);
    positions.push([who,pose.pos]);
    for(const [side,h] of Object.entries(pose.hands)){
     if(h.values[3] < .99 || !(who==='older'||who==='archivist'||['denis','vera','marina','gleb'].includes(who)))continue;
     const actual=wp(a.bones['hand_'+side]).lerp(wp(a.bones['middle_01_'+side]),.68),m=actual.distanceTo(B(...h.values));
     contactCount++;if(m>peek){peek=m;peekInfo=[t,who,side,actual.toArray().map(x=>x.toFixed(3)),h.values.slice(0,3).map(x=>x.toFixed(3))];}
    }
    if(here.length)a.mesh.traverse(o=>{if(o.isSkinnedMesh){o.skeleton.update();o.computeBoundingSphere();}});
   }
   for(const [i,[who,p]] of positions.entries())for(const [wh,q] of positions.slice(i+1)){
    const d=p.distanceTo(q);if(d<min){min=d;minAt=[t,who,wh];}
   }
   applyProps(w,p,t,T,B);frameCamera(camera,p,t,T,B);scene.updateMatrixWorld();camera.updateMatrixWorld();
   for(const [,key] of here){
    const a=w.actors[key],item=a?.group||scenery.getObjectByName(key);
    const point=a?wp(a.bones.head).add(B(0,0,-.045)):item.localToWorld(B(0,0,.013));
    const view=point.clone().project(camera),dir=point.clone().sub(camera.position);
    const ray=new T.Raycaster(camera.position.clone(),dir.clone().normalize(),0,dir.length()-.010),obs=[];
    scene.traverseVisible(o=>{if(o.isMesh&&!parent(o,item))obs.push(o)});
    const hit=ray.intersectObjects(obs,false).find(h=>!(h.object.material?.transparent&&h.object.material.opacity<.65));
    if(Math.max(Math.abs(view.x),Math.abs(view.y))>.9||view.z<=0||view.z>=1||hit)obstructed.push([t,key,view.x.toFixed(2),view.y.toFixed(2),hit?.object?.name||hit?.object?.parent?.name||null]);
   }
  }
  if(DUMP)console.log(n,iv,{min,minAt,peek,peekInfo,contactCount,obstructed});
  assert.ok(min>.37,`separation ${min} ${minAt}`);
  assert.ok(peek<.040,`palm error ${peek} ${peekInfo}`);
  assert.deepEqual(obstructed,[],'not readable from the authored lens');
 });
}
