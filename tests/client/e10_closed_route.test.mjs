import {test} from 'node:test';import assert from 'node:assert/strict';
import {T,read,readClip,frameCamera,applyProps,block,curve,footing,still,actorFrom,perform,B,decode,glb} from './authoring/posed_court.mjs';
import {attachDressing} from '../../assets/visual/stage.mjs';
const m=JSON.parse(read('art/units/E10.json')).shots,dump=process.env.M3_E10_DUMP==='1';
const cache=new Map(),assets=p=>{if(!cache.has(p))cache.set(p,decode(p));return cache.get(p)};
const parent=(o,n)=>{for(;o;o=o.parent)if(o===n)return true;return false;},wp=o=>o.getWorldPosition(new T.Vector3());
const marks={
'05.05':[[2.68,'closed_lane',-2.67,4.409,.704],[3.16,'adulta',0,0,0],[5.41,'closed_carton_1',-2.352,3.719,.364],[6.79,'adulta',0,0,0]],
'05.06':[[2.67,'closed_lane',-2.65,4.407,.702],[3.28,'adulta',0,0,0],[5.77,'closed_carton_2',-1.762,3.838,.324],[7.38,'contest_closed_folder',.05,-.03,.009]]
};
for(const id of Object.keys(marks))test('E10 live geometry lens '+id,async()=>{
 const [sc,num]=id.split('.');
 const v=m['E10.S'+sc+'.P'+num],raw=JSON.parse(read(v.performances.W.clip)),c=readClip(raw,curve),scene=new T.Scene(),scenery=(await assets(v.model)).clone(true),camera=new T.PerspectiveCamera(42,16/9,.025,100);
 scenery.traverse(o=>{if(o.userData?.stageGrantOnly===true)o.visible=false});scene.add(scenery);attachDressing(scenery,await assets(v.dressing.model));const w={scenery,actors:{},n:{}};
 for(const e of v.cast){const a=actorFrom(await assets(e.model),e.role,new T.Texture());w.actors[e.role]=a;for(const [k,meshes]of Object.entries(a.uniforms))for(const o of meshes)o.visible=k===(raw.actors[e.role].costume||'trainee');for(const o of a.carrier)o.visible=false;scene.add(a.group);}
 assert.deepEqual(glb(v.dressing.model).images.map(i=>i.name),['source_stub','carbon_stub','check_stub',...(sc==='06A'?['correct_stub']:[])]);
 let peak={err:0},n=0,min=3,worst=[],pres=0,bad=[],footGap=3,gateGap=3;
 const ts=new Set([...Array(raw.duration*20+1)].map((_,i)=>i/20));for(const q of marks[id])ts.add(q[0]);
 for(const t of [...ts].sort((a,b)=>a-b)){
  const here=marks[id].filter(u=>u[0]===t);const positions=[];
  for(const [who,a]of Object.entries(w.actors)){const bl=block(c,who,t,footing,still);perform(a,bl,{},t,t,'measured',null);a.group.updateMatrixWorld(true);positions.push([who,bl.pos]);
   for(const [side,h]of Object.entries(bl.hands))if(who==='archivist'&&h.values[3]>.989){const delta=wp(a.bones['hand_'+side]).lerp(wp(a.bones['middle_01_'+side]),.68).distanceTo(B(...h.values));n++;if(delta>peak.err)peak={err:delta,t,who,side};}
   if(who==='adulta'){
    gateGap=Math.min(gateGap,4.418+bl.pos.z);
    const clearance=(q,x,y,hx,hy)=>Math.hypot(Math.max(0,Math.abs(q.x-x)-hx),Math.max(0,Math.abs(-q.z-y)-hy));
    for(const node of ['foot_l','foot_r']){const f=wp(a.bones[node]);footGap=Math.min(footGap,clearance(f,-2.37,3.775,.21,.21),clearance(f,-1.78,3.804,.235,.20));}
   }
   if(here.length)a.mesh.traverse(o=>{if(o.isSkinnedMesh){o.skeleton.update();o.computeBoundingSphere()}});
  }
  for(const [i,[who,p]]of positions.entries())for(const [wh,q] of positions.slice(i+1)){const d=p.distanceTo(q);if(d<min){min=d;worst=[t,who,wh];}}
  applyProps(w,c,t,T,B);frameCamera(camera,c,t,T,B);scene.updateMatrixWorld(true);camera.updateMatrixWorld();
  const rayhits=(pt,ignore,margin)=>{const dir=pt.clone().sub(camera.position),ray=new T.Raycaster(camera.position.clone(),dir.clone().normalize(),0,dir.length()-margin),obs=[];scene.traverseVisible(o=>{if(o.isMesh&&(!ignore||!parent(o,ignore)))obs.push(o)});return ray.intersectObjects(obs,false).filter(h=>!(h.object.material?.transparent&&h.object.material.opacity<.65)).map(h=>h.object.name||h.object.parent?.name);};
  for(const [,name,x,y,z]of here){const a=w.actors[name],item=a?.group||scenery.getObjectByName(name),pt=a?wp(a.bones.head).add(B(0,0,-.045)):item.localToWorld(B(x,y,z)),v=pt.clone().project(camera);let hit;if(Math.abs(v.x)>.92||Math.abs(v.y)>.92||v.z<=0||v.z>=1)hit='outside '+[v.x,v.y].map(x=>x.toFixed(2));else if(!item.visible)hit='hidden';else hit=rayhits(pt,item,.007)[0];if(hit)bad.push([t,name,hit]);else pres++;}
 }
 if(dump)console.log(id,{peak,n,min,worst,pres,bad,footGap,gateGap});
 assert.ok(n>30);assert.ok(footGap>.025,'foot in carton '+footGap);assert.ok(gateGap>.23,'actor crosses closed lane '+gateGap);
 assert.ok(min>.40,'root overlap '+min);assert.ok(peak.err<.021,'bad measured contact '+JSON.stringify(peak));assert.deepEqual(bad,[]);assert.equal(pres,marks[id].length);
});
