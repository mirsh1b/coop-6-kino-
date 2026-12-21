import {test} from 'node:test';import assert from 'node:assert/strict';
import {T,read,readClip,sample,frameCamera,applyProps,block,curve,footing,still,actorFrom,perform,B,decode,glb} from './authoring/posed_court.mjs';
import {attachDressing} from '../../assets/visual/stage.mjs';
const catalog=JSON.parse(read('art/units/E08.json')).shots,D=20,cache=new Map();
const asset=p=>{if(!cache.has(p))cache.set(p,decode(p));return cache.get(p)};
const wp=o=>o.getWorldPosition(new T.Vector3()),bd=(a,side)=>wp(a.bones['hand_'+side]).lerp(wp(a.bones['middle_01_'+side]),.68);
const desc=(n)=>catalog['E08.S06.P0'+n],owned=(o,root)=>{for(;o;o=o.parent)if(o===root)return true;return false};
const xyz=q=>q.toArray().map(n=>Number(n.toFixed(3)));
const marks={1:[[5.45,'thresh_fabric',.636,4.608,1.220],[7.95,'denis'],[11.85,'thresh_receiver',0,0,.013],[13.28,'denis']],
2:[[5.60,'thresh_fabric',.615,4.610,1.222],[8.46,'adulta'],[10.68,'denis'],[15.37,'vera']],
3:[[5.25,'thresh_fabric',.94,4.610,1.222],[8.92,'vera'],[13.33,'night_wet_cover',.66,4.80,.984],[18.17,'denis']],
4:[[5.80,'thresh_fabric',.97,4.608,1.222],[8.75,'vera'],[13.14,'night_wet_cover',.733,4.80,.984],[16.44,'vera']]};
async function probe(v,start){
 const row=desc(start),raw=JSON.parse(read(row.performances[v].clip)),raw2=JSON.parse(read(desc(start+1).performances[v].clip));assert.deepEqual(raw2.props,raw.props);assert.deepEqual(raw.actors,raw2.actors);assert.notDeepEqual(raw.camera,raw2.camera);
 const c=readClip(raw,curve),c2=readClip(raw2,curve),scene=new T.Scene(),scenery=(await asset(row.model)).clone(true);
 scenery.traverse(o=>{if(o.userData?.stageGrantOnly===true)o.visible=false});scene.add(scenery);attachDressing(scenery,await asset(row.dressing.model));
 const world={scenery,actors:{},n:{}},cam=new T.PerspectiveCamera(42,16/9,.025,100);
 for(const e of row.cast){const a=actorFrom(await asset(e.model),e.role,new T.Texture());world.actors[e.role]=a;for(const [k,meshes]of Object.entries(a.uniforms))for(const o of meshes)o.visible=k===(raw.actors[e.role].costume||'patrol');for(const o of a.carrier)o.visible=false;scene.add(a.group);}
 let n=0,poses=0,dist=1000,near,err={},bad=[],seen=[],peaks={},tips={},active=true,range={},clearance=[Infinity];
 const times=new Set([...Array(101)].map((_,i)=>i/5));for(const q of [...marks[start],...marks[start+1]])times.add(q[0]);
 for(const t of [...times].sort((a,b)=>a-b)){
  const here=[...marks[start],...marks[start+1]].some(q=>q[0]===t);let roots=[];
  for(const [role,a]of Object.entries(world.actors)){const bl=block(c,role,t,footing,still);perform(a,bl,{},t,t,'measured',null);a.group.updateMatrixWorld(true);poses++;roots.push([role,bl.pos]);
   if(here)a.mesh.traverse(o=>{if(o.isSkinnedMesh){o.skeleton.update();o.computeBoundingSphere()}});
   for(const [s,h]of Object.entries(bl.hands))if(h.values[3]>.989){const d=bd(a,s).distanceTo(B(...h.values));n++;if(d>(err[role+s]||0)){err[role+s]=d;peaks[role+s]=[t,xyz(bd(a,s)),h.values.slice(0,3)]}}
  }
  for(const [i,[ra,aa]]of roots.entries())for(const [rb,bb]of roots.slice(i+1)){const d=aa.distanceTo(bb);if(d<dist){dist=d;near=[t,ra,rb]}}
  applyProps(world,c,t,T,B);scene.updateMatrixWorld(true);
  for(const [plan,clip]of [[start,c],[start+1,c2]]){
   frameCamera(cam,clip,t,T,B);cam.updateMatrixWorld();
   for (const [k,a] of Object.entries(world.actors))for(const bone of ['head','spine_02','upperarm_l','upperarm_r']){if(!a.bones[bone])continue;const d=wp(a.bones[bone]).distanceTo(cam.position);if(d<clearance[0])clearance=[d,plan,t,k,bone];}
   for(const [,key,x,y,z]of marks[plan].filter(q=>t===q[0])){
    const a=world.actors[key],item=a?.group||scenery.getObjectByName(key),pt=a?wp(a.bones.head).add(B(0,0,-.045)):item.localToWorld(B(x,y,z)),v=pt.clone().project(cam);
    const dir=pt.clone().sub(cam.position);const ray=new T.Raycaster(cam.position.clone(),dir.clone().normalize(),0,dir.length()-.010),obs=[];scene.traverseVisible(o=>{if(o.isMesh&&!owned(o,item))obs.push(o)});
    let obstruction=ray.intersectObjects(obs,false).filter(h=>!(h.object.material?.transparent&&h.object.material.opacity<.65)).map(h=>h.object.name||h.object.parent?.name)[0];
    const visible=item.visible&&Math.abs(v.x)<.94&&Math.abs(v.y)<.94&&v.z>0&&v.z<1&&!obstruction;
    if(visible)seen.push([plan,t,key]);else bad.push([plan,t,key,xyz(v),obstruction||'outside',xyz(pt)]);
   }
  }
  const who=v==='R1'?'denis':'vera',bone=v==='R1'?'lowerarm_r':'upperarm_l';const band=scenery.getObjectByName('thresh_wrap'),a=world.actors[who];
  assert.equal(band.visible,t>=9.38);
  if(band.visible){const b=a.bones[bone],w=raw.props.thresh_wrap.worn,want=wp(b).add(new T.Vector3(...w.offset).applyQuaternion(b.getWorldQuaternion(new T.Quaternion())));assert.ok(wp(band).distanceTo(want)<1e-6);}
 }
 const stats={v,poses,contacts:n,dist,near,err,peaks,bad,seen,clearance};if(process.env.M4_DUMP)console.log(JSON.stringify(stats));
 assert.ok(n>45);assert.ok(dist>.39,'mutual overlap '+[dist,near]);assert.ok(Math.max(...Object.values(err))<.055,'actual locked palm off '+JSON.stringify({err,peaks}));
 assert.ok(clearance[0]>.19,JSON.stringify(clearance));assert.deepEqual(bad,[]);assert.equal(seen.length,8);
}
test('R1: both production cameras, cast contacts, non-spoofed dressing and bone wrap',()=>probe('R1',1));
test('R2: both production cameras, shared carried prop and stable branch-local wrap',()=>probe('R2',3));
