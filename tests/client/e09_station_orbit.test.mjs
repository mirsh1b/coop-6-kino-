import test from 'node:test';
import assert from 'node:assert/strict';
import {T,read,readClip,frameCamera,sample,curve,B,decode} from './authoring/posed_court.mjs';
import {attachDressing} from '../../assets/visual/stage.mjs';
const catalog=JSON.parse(read('art/units/E09.json')).shots;
test('both legal workshop arrangements retain solid scene geometry across the clock-to-desk pan',async()=>{
 for(const id of ['E09.S02D.P02','E09.S02V.P01','E09.S02D.P01','E09.S02V.P02']){
  const shot=catalog[id],scene=await decode(shot.model),c=readClip(JSON.parse(read(shot.clip)),curve);
  attachDressing(scene,await decode(shot.dressing.model));scene.updateMatrixWorld(true);
  const lens=new T.PerspectiveCamera(42,16/9,.06,110),ray=new T.Raycaster(),meshes=[];
  scene.traverse(o=>{if(!o.isMesh)return;for(let p=o;p;p=p.parent)if(!p.visible||p.userData.stageGrantOnly&&!c.props.has(p.name))return;meshes.push(o);});
  for(let f=0;f<=120;f++){
   const t=10+f/24,[x,y,z,ax,ay,az]=sample(c.camera,t),d=Math.hypot(ax-x,ay-y);
   assert.ok(d>.45 && Math.abs(az-z)<d,id+' lens folded through itself at '+t);
   frameCamera(lens,c,t,T,B);lens.updateMatrixWorld(true);let n=0;
   for(const [u,v] of [[0,0],[-.7,.7],[.7,.7],[-.7,-.7],[.7,-.7]]){
    ray.setFromCamera(new T.Vector2(u,v),lens);ray.near=lens.near;ray.far=lens.far;
    const seen=ray.intersectObjects(meshes,false).some(h=>{const m=Array.isArray(h.object.material)?h.object.material[h.face.materialIndex]:h.object.material;return !(m.transparent&&m.opacity<.65);});
    if(!u&&!v)assert.ok(seen,id+' empty at center, '+t);n+=+seen;
   }
   assert.ok(n>=3,id+' insufficient scene around optical axis at '+t);
  }
 }
});
