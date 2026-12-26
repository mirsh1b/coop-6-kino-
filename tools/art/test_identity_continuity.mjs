import test from 'node:test';
import assert from 'node:assert/strict';
import {T,actorFrom,decode} from '../../tests/client/authoring/posed_court.mjs';
import {stillSurface,mountAspect} from '../../assets/visual/portrait_atlas.mjs';

test('a different shot binding preserves the performer’s actual model height, head, and hands',async()=>{
 for(const [role,id,h] of [['asya','08',1.68],['lida','06',1.64]]){
  const scene=await decode('assets/visual/actor'+id+'.glb');
  const normal=actorFrom(scene,role,new T.Texture()), alt=actorFrom(scene,'support_'+role,new T.Texture());
  assert.equal(alt.role,'support_'+role);assert.equal(alt.performanceRole,role);
  assert.equal(alt.height,h);assert.equal(alt.scale,normal.scale);
  for(const name of ['head','hand_l','hand_r']){
   const a=alt.bones[name].getWorldPosition(new T.Vector3()),b=normal.bones[name].getWorldPosition(new T.Vector3());
   assert(a.distanceTo(b)<1e-8,name);
  }
 }
});
test('licensed stills retain the source proportions on the actual physical surface',async()=>{
 const source=await decode('assets/visual/e03_court_second_v.glb');
 const monitor=source.getObjectByName('court_monitor_still');assert(monitor?.isMesh);
 const aspect=mountAspect(monitor);assert(Number.isFinite(aspect)&&aspect>1);
 const tex={width:640,height:480},drawn=[];
 const g={fillRect(){},drawImage(...args){drawn.push(args);}};
 globalThis.document={createElement(){return {getContext(){return g;}};}};
 const canvas=stillSurface(tex,aspect),[img,x,y,w,h]=drawn[0];
 assert.equal(img,tex);assert(x>=0&&y>=0&&w<=canvas.width&&h<=canvas.height);
 assert(Math.abs(w/h*aspect/(canvas.width/canvas.height)-4/3)<.004);
 assert(w<=640&&h<=480);assert(canvas.width<=1024&&canvas.height<=768);
 const plane=new T.Mesh(new T.PlaneGeometry(3,2));plane.scale.x=1.5;plane.rotation.z=.45;
 assert(Math.abs(mountAspect(plane)-2.25)<1e-6);
});
