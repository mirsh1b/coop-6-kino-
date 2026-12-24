import test from 'node:test';
import assert from 'node:assert/strict';
import {T,read,readClip,frameCamera,block,curve,footing,still,actorFrom,perform,B,decode} from './authoring/posed_court.mjs';
const catalog=JSON.parse(read('art/units/E07.json')).shots;
const models={},ray=new T.Raycaster(),uv=new T.Vector2(),point=new T.Vector3();
const mat=new T.MeshBasicMaterial({side:T.DoubleSide});
function snapshot(root){
 const out=[];root.traverseVisible(m=>{
  if(!m.isMesh)return;if(m.isSkinnedMesh)m.skeleton.update();
  const g=new T.BufferGeometry(),p=m.geometry.attributes.position,f=new Float32Array(p.count*3);
  for(let n=0;n<p.count;n++){m.getVertexPosition(n,point).applyMatrix4(m.matrixWorld).toArray(f,n*3);}
  g.setAttribute('position',new T.BufferAttribute(f,3));g.setIndex(m.geometry.index);g.computeBoundingSphere();out.push(new T.Mesh(g,mat));
 });return out;
}
for(const id of [1,2,7,8]){
 test('E07.S02 real moving observer does not film their own face or collar in plan '+id,async()=>{
  const who=(id%2)?'denis':'vera',times=id<3?[6.6,7,9.5,10.8,11.88,12.25,12.61,13.2,15]:[6.5,8.5,10.8,11.98,12.3,12.71];
  const shot=catalog['E07.S02.P0'+id],raw=JSON.parse(read(shot.clip)),clip=readClip(raw,curve),file=shot.cast.find(a=>a.role===who).model;
  const actor=actorFrom(models[file]??=await decode(file),who,new T.Texture());
  for(const [tier,parts] of Object.entries(actor.uniforms))for(const m of parts)m.visible=tier==='command'||tier==='patrol';
  for(const m of actor.carrier)m.visible=false;
  const camera=new T.PerspectiveCamera(42,16/9,.06,110);
  let worst=0,minSkin=100;
  for(const t of times){
   perform(actor,block(clip,who,t,footing,still),{},t+(id<3?0:35),t,'measured','R1');actor.group.updateMatrixWorld(true);
   frameCamera(camera,clip,t,T,B);camera.updateMatrixWorld(true);const parts=snapshot(actor.group);
   let count=0;
   for(const y of [-.40,0,.40])for(const x of [-.48,0,.48]){
    ray.setFromCamera(uv.set(x,y),camera);ray.near=.025;ray.far=.28;
    const h=ray.intersectObjects(parts,false)[0];if(h){count++;minSkin=Math.min(minSkin,h.distance);}
   }
   for(const m of parts)m.geometry.dispose();
   worst=Math.max(worst,count);
  }
  assert.ok(worst<=1,'near observer skin blocks '+worst+'/9 central rays, nearest '+minSkin.toFixed(3)+'m');
 });
}
