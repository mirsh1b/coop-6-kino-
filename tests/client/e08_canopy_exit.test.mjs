import {test} from 'node:test';import assert from 'node:assert/strict';
import {T,read,readClip,frameCamera,applyProps,block,curve,footing,still,actorFrom,perform,B,decode,glb} from './authoring/posed_court.mjs';
import {attachDressing} from '../../assets/visual/stage.mjs';
const m=JSON.parse(read('art/units/E08.json')).shots,dump=process.env.M3_E08_DUMP==='1';
const cache=new Map(),assets=p=>{if(!cache.has(p))cache.set(p,decode(p));return cache.get(p)};
const parent=(o,n)=>{for(;o;o=o.parent)if(o===n)return true;return false;},wp=o=>o.getWorldPosition(new T.Vector3());
const marks={
'05.01':[[4.88,'night_recovery_indicator',0,0,.002],[8.93,'night_contact_book',.006,-.025,.014]],
'05.02':[[6.36,'night_wet_cover',.649,4.841,.982],[10.56,'night_contact_book',.013,.002,.013]],
'05.90':[[4.9,'vera',0,0,0],[10.3,'vera',0,0,0]],
'05.05':[[1.5,'night_recovery_indicator',0,0,.002],[5.98,'denis',0,0,0]],
'05.06':[[1.72,'night_wet_cover',.65,4.83,.984],[6.58,'vera',0,0,0]],
// The ordinary exit isn't a back-of-uniform insert: keep both partners in the
// actual scene at the same time through the second radio exchange.
'06.05':[[2.6,'denis',0,0,0],...[12.48,14.4,15,16.5].flatMap(t=>['denis','vera'].map(role=>[t,role,0,0,0])),[17.75,'adulta',0,0,0]],
'06.06':[[6.98,'vera',0,0,0],[15.4,'vera',0,0,0]],
'06.07':[[2.15,'denis',0,0,0],[6.77,'vera',0,0,0]],
'06.08':[[2.08,'vera',0,0,0],[5.96,'vera',0,0,0]]
};
for(const id of Object.keys(marks))test('E08 actual canopy lens '+id,async()=>{
 const [sc,num]=id.split('.');
 const v=m['E08.S'+sc+'.P'+num],raw=JSON.parse(read(v.clip||v.performances.R3.clip)),c=readClip(raw,curve),scene=new T.Scene(),scenery=(await assets(v.model)).clone(true),camera=new T.PerspectiveCamera(42,16/9,.025,100);
 scenery.traverse(o=>{if(o.userData?.stageGrantOnly===true)o.visible=false});scene.add(scenery);attachDressing(scenery,await assets(v.dressing.model));const w={scenery,actors:{},n:{}};
 for(const e of v.cast){const a=actorFrom(await assets(e.model),e.role,new T.Texture());w.actors[e.role]=a;for(const [k,meshes]of Object.entries(a.uniforms))for(const o of meshes)o.visible=k===(raw.actors[e.role].costume||'trainee');for(const o of a.carrier)o.visible=false;scene.add(a.group);}
 assert.deepEqual(glb(v.dressing.model).images.map(i=>i.name),['duty_sleeve']);
 let peak={err:0},n=0,min=3,worst=[],pres=0,bad=[];
 // Body-centre rays alone also pass behind an opaque head. The jaw morph's actual
 // animated skin gives the horizontal front of the face without assumptions about rig axes.
 const reaction=id==='05.05'?w.actors.denis:id==='05.06'?w.actors.vera:null;
 const rt=new Set(reaction?[3.92,4.8,5.98,6.58,7.53,8.1]:[]),jaw=[];
 if(reaction)for(const mesh of reaction.shape){
  const j=mesh.morphTargetDictionary?.jawOpen,p=mesh.geometry.morphAttributes.position?.[j],q=mesh.geometry.attributes.position;if(!p)continue;
  for(let i=0;i<p.count;i++){const dy=p.getY(i)-(mesh.geometry.morphTargetsRelative?0:q.getY(i));if(Math.abs(dy)>.0009)jaw.push([mesh,i]);}
 }
 if(reaction)assert.ok(jaw.length>100,'expected a genuine face mesh');
 const ts=new Set([...Array(raw.duration*10+1)].map((_,i)=>i/10));for(const q of marks[id])ts.add(q[0]);for(const at of rt)ts.add(at);
 for(const t of [...ts].sort((a,b)=>a-b)){
  const here=marks[id].filter(u=>u[0]===t);const positions=[];
  for(const [who,a]of Object.entries(w.actors)){const bl=block(c,who,t,footing,still);perform(a,bl,{},t,t,'measured',null);a.group.updateMatrixWorld(true);positions.push([who,bl.pos]);
   for(const [side,h]of Object.entries(bl.hands))if(who==='adultb'&&h.values[3]>.989){const delta=wp(a.bones['hand_'+side]).lerp(wp(a.bones['middle_01_'+side]),.68).distanceTo(B(...h.values));n++;if(delta>peak.err)peak={err:delta,t,who,side};}
   if(here.length)a.mesh.traverse(o=>{if(o.isSkinnedMesh){o.skeleton.update();o.computeBoundingSphere()}});
  }
  for(const [i,[who,p]]of positions.entries())for(const [wh,q] of positions.slice(i+1)){const d=p.distanceTo(q);if(d<min){min=d;worst=[t,who,wh];}}
  applyProps(w,c,t,T,B);frameCamera(camera,c,t,T,B);scene.updateMatrixWorld(true);camera.updateMatrixWorld();
  if(rt.has(t)){
   reaction.mesh.traverseVisible(o=>{if(o.isSkinnedMesh)o.skeleton.update();});
   const head=wp(reaction.bones.head),mouth=new T.Vector3(),v=new T.Vector3();
   for(const [mesh,i]of jaw)mouth.add(mesh.localToWorld(mesh.getVertexPosition(i,v)));mouth.divideScalar(jaw.length);
   const face=mouth.clone().sub(head),gaze=camera.position.clone().sub(head),ndc=mouth.clone().project(camera);face.y=gaze.y=0;
   assert.ok(face.normalize().dot(gaze.normalize())>.20,`reaction faces away from the lens in ${id} at ${t}`);
   assert.ok(camera.position.distanceTo(head)>1.35&&Math.abs(ndc.x)<.84&&Math.abs(ndc.y)<.8,`unreadable reaction in ${id} at ${t}`);
  }
  const rayhits=(pt,ignore,margin)=>{const dir=pt.clone().sub(camera.position),ray=new T.Raycaster(camera.position.clone(),dir.clone().normalize(),0,dir.length()-margin),obs=[];scene.traverseVisible(o=>{if(o.isMesh&&(!ignore||!parent(o,ignore)))obs.push(o)});return ray.intersectObjects(obs,false).filter(h=>!(h.object.material?.transparent&&h.object.material.opacity<.65)).map(h=>h.object.name||h.object.parent?.name);};
  for(const [,name,x,y,z]of here){const a=w.actors[name],item=a?.group||scenery.getObjectByName(name),pt=a?wp(a.bones.head).add(B(0,0,-.045)):item.localToWorld(B(x,y,z)),v=pt.clone().project(camera);let hit;if(Math.abs(v.x)>.92||Math.abs(v.y)>.92||v.z<=0||v.z>=1)hit='outside '+[v.x,v.y].map(x=>x.toFixed(2));else if(!item.visible)hit='hidden';else hit=rayhits(pt,item,.007)[0];if(hit)bad.push([t,name,hit]);else pres++;}
 }
 if(dump)console.log(id,{min,worst,pres,bad,peak});
 assert.ok(min>.40,'root overlap '+min);assert.ok(n>90);assert.ok(peak.err<.016,'physical card palm '+JSON.stringify(peak));assert.deepEqual(bad,[]);assert.equal(pres,marks[id].length);
});
