import {test} from 'node:test';
import assert from 'node:assert/strict';
import {T,B,read,readClip,frameCamera,curve,decode} from './authoring/posed_court.mjs';
import {surfaceTree,firstDistance} from './authoring/stage_surface.mjs';
import {attachDressing} from '../../assets/visual/stage.mjs';

// A paired source/assembled test at the actual Vera timestamps which exposed
// square patches. Checks the shading inputs, not a substitute for re-screening.
test('no discontinuous normals across the same physical water points in the quay reverse',async()=>{
 const raw=await decode('assets/visual/e06_launch.glb'),now=await decode('assets/visual/e06_s05_basin.glb');
 const water=o=>o.getObjectByName('water_surface__Water'),a=water(raw),b=water(now);
 assert.ok(a?.isMesh&&b?.isMesh);const p=a.geometry.attributes.position,old=a.geometry.attributes.normal,fixed=b.geometry.attributes.normal;
 assert.ok(Buffer.from(p.array.buffer,p.array.byteOffset,p.array.byteLength).equals(Buffer.from(b.geometry.attributes.position.array.buffer,b.geometry.attributes.position.array.byteOffset,b.geometry.attributes.position.array.byteLength)));
 const pts=new Map(),tmp=new T.Vector3(),vec=new T.Vector3();let oldSplit=0,newSplit=0,maxOld=0,maxNew=0;
 for(let i=0;i<p.count;i++){
  const pos=tmp.fromBufferAttribute(p,i).toArray(),key=pos.join('/');let e=pts.get(key);
  if(!e){e={pos:new T.Vector3(...pos),first:i,old:0,next:0};pts.set(key,e);}
  const most=(attr)=>vec.fromBufferAttribute(attr,i).angleTo(tmp.fromBufferAttribute(attr,e.first))*180/Math.PI;
  e.old=Math.max(e.old,most(old));e.next=Math.max(e.next,most(fixed));
 }
 for(const v of pts.values()){if(v.old>.1)oldSplit++;if(v.next>.1)newSplit++;maxOld=Math.max(maxOld,v.old);maxNew=Math.max(maxNew,v.next);}
 assert.ok(oldSplit>18000&&maxOld>10);assert.equal(newSplit,0);assert.ok(maxNew<.001);
 const unit=JSON.parse(read('art/units/E06.json')).shots,dress=await decode(unit['E06.S05.P08'].dressing.model);
 const ray=new T.Ray(),info=[];
 for(const [sid,t] of [['E06.S05.P08',1.731],['E06.S05.P08',18.323],['E06.S05.P10',2.910]]){
  const stage=await decode('assets/visual/e06_s05_basin.glb');if(unit[sid].dressing)attachDressing(stage,dress);
  stage.updateMatrixWorld(true);const solids=surfaceTree(stage);const row=unit[sid];
  const file=row.clip||Object.values(row.performances)[0].clip;const clip=readClip(JSON.parse(read(file)),curve);
  const cam=new T.PerspectiveCamera(42,16/9,.045,110);frameCamera(cam,clip,t,T,B);cam.updateMatrixWorld(true);
  let sample=0,hits=0,max=0;const angles=[];
  for(const g of pts.values()){
   if(sample++%11)continue;const pos=g.pos.clone().applyMatrix4(water(stage).matrixWorld),ndc=pos.clone().project(cam);
   if(ndc.z < -1||ndc.z>1||Math.abs(ndc.x)>.965||Math.abs(ndc.y)>.94)continue;
   ray.origin.copy(cam.position);ray.direction.subVectors(pos,cam.position).normalize();const d=pos.distanceTo(cam.position),surface=firstDistance(ray,solids,.045,d+.02);
   if(!Number.isFinite(surface)||Math.abs(surface-d)>.015)continue;
   hits++;max=Math.max(max,g.old);angles.push(g.old);
  }
  angles.sort((a,b)=>a-b);assert.ok(hits>2,`no exposed water in ${sid} at ${t}`);assert.ok(max>4);info.push({sid,t,exposed:hits,medianOldDeg:angles[angles.length>>1],maxOldDeg:max});
 }
 if(process.env.M1_E06_WATER_DUMP==='1')console.log(JSON.stringify({vertexKeys:pts.size,glbNormalCount:p.count,oldSplit,newSplit,maxOld,maxNew,info}));
});
