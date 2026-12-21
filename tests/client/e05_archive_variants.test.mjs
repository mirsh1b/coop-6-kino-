// True production geometry and physical timing in Node. No GPU or auditory acceptance is claimed.
import {test} from 'node:test';import assert from 'node:assert/strict';
import {T,read,readClip,sample,frameCamera,applyProps,block,curve,footing,still,actorFrom,perform,B,decode,glb} from './authoring/posed_court.mjs';
import {attachDressing} from '../../assets/visual/stage.mjs';
const m=JSON.parse(read('art/units/E05.json')).shots,dump=process.env.M3_E05_DUMP==='1';
const cache=new Map(),assets=p=>{if(!cache.has(p))cache.set(p,decode(p));return cache.get(p)};
const near=(x,y,n=1e-5)=>Math.abs(x-y)<n,parent=(o,n)=>{for(;o;o=o.parent)if(o===n)return true;return false;},wp=o=>o.getWorldPosition(new T.Vector3());
const marks={
3:[[4.13,'witness_drawer',.125,-.127,.106],[6.58,'act_cover',.04,-.026,.018],[9.24,'act_clasp',-.051,-.052,.014],[12.68,'act_cover',.076,.054,.018]],
4:[[4.40,'witness_drawer',-.13,-.126,.103],[6.62,'act_cover',-.027,-.03,.016],[8.93,'act_clasp',.061,-.053,.014],[15.81,'witness_radio',-.010,0,.081]],
5:[[4.12,'witness_drawer',.128,-.127,.106],[6.43,'copy_leaf_l',.027,-.028,.006],[8.83,'copy_leaf_r',.021,.013,.006],[10.96,'copy_leaf_r',.048,.030,.007]],
6:[[4.37,'witness_drawer',-.126,-.128,.104],[6.92,'copy_leaf_r',.042,.031,.009],[9.59,'copy_leaf_l',.017,.026,.008],[15.83,'witness_radio',-.010,0,.081]]
};
for(const [id,role,variant]of [[3,'denis','R2'],[4,'vera','R2'],[5,'denis','R3'],[6,'vera','R3']])test('E05 new role '+role+' '+variant+' true rigs and corrective physical evidence',async()=>{
 const v=m['E05.S03.P0'+id],p=v.performances[variant].clip,raw=JSON.parse(read(p)),c=readClip(raw,curve),scene=new T.Scene(),scenery=(await assets(v.model)).clone(true),camera=new T.PerspectiveCamera(42,16/9,.025,100);
 scenery.traverse(o=>{if(o.userData?.stageGrantOnly===true)o.visible=false});scene.add(scenery);attachDressing(scenery,await assets(v.dressing.model));const w={scenery,actors:{},n:{}};
 for(const e of v.cast){const a=actorFrom(await assets(e.model),e.role,new T.Texture());w.actors[e.role]=a;for(const [k,meshes]of Object.entries(a.uniforms))for(const o of meshes)o.visible=k===(raw.actors[e.role].costume||'trainee');for(const o of a.carrier)o.visible=false;scene.add(a.group);}
 const doc=glb(v.dressing.model);assert.deepEqual(doc.images||[],[]);assert.ok(doc.nodes.every(x=>!x.name?.startsWith('witness_ink_')&&x.name!=='witness_original'));assert.equal(!!scenery.getObjectByName('witness_lamp'),false);
 let peak={err:0},n=0,minSeparation=2,pres=0,bad=[],notOld=0,oldLeaks=[];
 const ts=new Set([...Array(171)].map((_,i)=>i/10));for(const q of marks[id])ts.add(q[0]);
 for(const t of [...ts].sort((a,b)=>a-b)){
  const here=marks[id].filter(u=>u[0]===t);const positions=[];
  for(const [who,a]of Object.entries(w.actors)){const bl=block(c,who,t,footing,still);perform(a,bl,{},t,t,'measured',null);a.group.updateMatrixWorld(true);positions.push(bl.pos);
   for(const [side,h]of Object.entries(bl.hands))if(h.values[3]>.989){const delta=wp(a.bones['hand_'+side]).lerp(wp(a.bones['middle_01_'+side]),.68).distanceTo(B(...h.values));n++;if(delta>peak.err)peak={err:delta,t,who,side};}
   if(here.length||t<3)a.mesh.traverse(o=>{if(o.isSkinnedMesh){o.skeleton.update();o.computeBoundingSphere();}});
  }
  for(const [i,p]of positions.entries())for(const q of positions.slice(i+1))minSeparation=Math.min(minSeparation,p.distanceTo(q));
  applyProps(w,c,t,T,B);frameCamera(camera,c,t,T,B);scene.updateMatrixWorld(true);camera.updateMatrixWorld();
  const rayhits=(pt,ignore,margin)=>{const dir=pt.clone().sub(camera.position),ray=new T.Raycaster(camera.position.clone(),dir.clone().normalize(),0,dir.length()-margin),obs=[];scene.traverseVisible(o=>{if(o.isMesh&&(!ignore||!parent(o,ignore)))obs.push(o)});return ray.intersectObjects(obs,false).filter(h=>!(h.object.material?.transparent&&h.object.material.opacity<.65)).map(h=>h.object.name||h.object.parent?.name);};
  if(t<3&&Number.isInteger(t*10)){
   // Possible preceding tone-private returns never visibly disappear on the cut. For each bounding box corner
   // use the actual stage occlusion when it is on screen; the proof works for all three independently.
   for(const x of [1.32,1.66])for(const y of [1.81,2.21])for(const z of [.914,.947]){
    const pt=B(x,y,z),s=pt.clone().project(camera);if(s.z>0&&s.z<1&&Math.abs(s.x)<1.02&&Math.abs(s.y)<1.02){
      if(!rayhits(pt,null,.02).length){oldLeaks.push([t,x,y,z]);}else notOld++;
    }else notOld++;
   }
  }
  for(const [,name,x,y,z]of here){const item=scenery.getObjectByName(name),pt=item.localToWorld(B(x,y,z)),v=pt.clone().project(camera);let hit;if(Math.abs(v.x)>.92||Math.abs(v.y)>.92||v.z<=0||v.z>=1)hit='outside '+[v.x,v.y].map(x=>x.toFixed(2));else if(!item.visible)hit='hidden';else hit=rayhits(pt,item,.006)[0];if(hit&&process.env.M3_E05_SEARCH==='1'){const was=camera.position.clone(),candidates=[];for(const r of [.245,.42,.67])for(const a of [-160,-115,-75,-30,10,50,94,135])for(const h of [.15,.38,.65,.90]){
    let angle=a*Math.PI/180;const candidate=pt.clone().add(B(r*Math.cos(angle),r*Math.sin(angle),h));camera.position.copy(candidate);if(!rayhits(pt,item,.004).length)candidates.push([candidate.distanceTo(was),[candidate.x,-candidate.z,candidate.y].map(x=>+x.toFixed(2))]);}
    candidates.sort((a,b)=>a[0]-b[0]);console.log('clear',id,t,name,candidates.slice(0,4));camera.position.copy(was);}
    if(hit)bad.push([t,name,hit]);else pres++;}
 }
 if(dump)console.log(id,{peak,n,minSeparation,pres,bad,notOld,oldLeaks:oldLeaks.slice(0,20)});
 assert.ok(minSeparation>.48,'root overlap '+minSeparation);assert.ok(n>60,'no sustained contacts');assert.ok(peak.err<.018,'bad measured grip '+JSON.stringify(peak));assert.deepEqual(bad,[]);assert.deepEqual(oldLeaks,[]);assert.equal(pres,marks[id].length);
});
