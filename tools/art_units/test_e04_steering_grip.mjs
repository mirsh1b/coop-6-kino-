/** World-space test of skinned hands against real triangles in the production set.
 * node tools/art_units/test_e04_steering_grip.mjs . [folder of original e04 reels]
 * Not a rasterization or a judgment of the other seat's unrelated action.
 */
import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';
import {arm} from './rig_pose_metrics.mjs';
const root=path.resolve(process.argv[2]||'.'),before=process.argv[3]&&path.resolve(process.argv[3]);
const src=fs.readFileSync(root+'/tools/art_units/e05_transfer_metric_helpers.mjs','utf8').replace("j('art/units/E05.json').shots[sid]",'sid');
const H=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64')),T=H.T,B=H.B,vec=()=>new T.Vector3(),tmp=vec();
const catalog=JSON.parse(fs.readFileSync(root+'/art/units/E04.json')).shots,digits=['thumb','index','middle','ring','pinky'];
const center=B(-.405,-.355,.896),X=B(1,0,0),Y=B(0,Math.sin(.24),Math.cos(.24)),Z=X.clone().cross(Y);
const results=[],summ={qa:null,clipFrames:0,heldPoses:0,wholeHandVertexChecks:0,oldPlusNewPoses:0,controlBones:0,morphChecks:0};
function bind(h){const hero=h.actors.denis,car=h.obj('e04_car'),tri=[],skin=[],digitsN=Array(5).fill(0);h.present(0);
 function surface(p){const v=p.clone().sub(center),x=v.dot(X),y=v.dot(Y),z=v.dot(Z),d=Math.hypot(x,y)-.143;return [Math.hypot(d,z)-.017,Math.atan2(z,d)];}
 const visible=o=>{for(let p=o;p;p=p.parent)if(!p.visible)return false;return true;};
 car.traverse(o=>{if(!o.isMesh||!o.geometry.index)return;const {index,attributes:{position}}=o.geometry,points=[];
  for(let i=0;i<position.count;i++){const p=car.worldToLocal(o.localToWorld(vec().fromBufferAttribute(position,i)));points.push(Math.abs(surface(p)[0])<.00015?p:null);}
  for(let i=0;i<index.count;i+=3){const p=[0,1,2].map(n=>points[index.getX(i+n)]);if(p.every(Boolean)){const box=new T.Box3().setFromPoints(p);tri.push({t:new T.Triangle(...p),l:box.min,u:box.max});}}
 });
 hero.mesh.traverse(o=>{if(!o.isSkinnedMesh||!visible(o))return;const idx=o.geometry.attributes.skinIndex,w=o.geometry.attributes.skinWeight;
  if(!w)return;for(let i=0;i<w.count;i++)for(let j=0;j<4;j++){if(w.getComponent(i,j)<.57)continue;const nm=o.skeleton.bones[idx.getComponent(i,j)].name;
   if(!/^(hand_l|(thumb|index|middle|ring|pinky)_0[123]_l)$/.test(nm))continue;
   const d=digits.findIndex(x=>nm===x+'_03_l');skin.push({o,i,d});if(d>=0)digitsN[d]++;break;}
 });
 assert.equal(tri.length,608);assert(digitsN.every(n=>n>40));const meshes=new Set(skin.map(k=>k.o));
 function pose(t,start){const m=H.block(h.c,'denis',t,H.footing,H.still);
  H.perform(hero,m,{speaker:'denis',mouth:.40+.37*Math.sin(t*.8)},t,t+start,'measured','base');H.applyProps(h.ctx,h.c,t,T,B);h.scene.updateMatrixWorld(true);for(const o of meshes)o.skeleton.update();}
 function measure(){const gap=Array(5).fill(Infinity),angle=Array(5).fill(0);let pen=0;
  for(const {o,i,d} of skin){const p=car.worldToLocal(o.localToWorld(o.getVertexPosition(i,vec()))),[s,a]=surface(p);pen=Math.max(pen,-s);if(d<0)continue;
   // AABBs reject only triangles provably farther than the best measured contact.
   for(const {t,l,u} of tri){const k=gap[d],x=p.x,y=p.y,z=p.z;if(x<l.x-k||x>u.x+k||y<l.y-k||y>u.y+k||z<l.z-k||z>u.z+k)continue;
    const dist=t.closestPointToPoint(p,tmp).distanceTo(p);if(dist<k){gap[d]=dist;angle[d]=a;}}
  }
  const ad=(x,y)=>Math.abs(Math.atan2(Math.sin(x-y),Math.cos(x-y)));
  return {gap,opp:(ad(angle[0],angle[1])+ad(angle[0],angle[2]))/2,pen};
 }
 return {hero,pose,measure,skinN:skin.length,digitsN};
}
for(const [n,start] of [[1,0],[3,15],[5,31]]){
 const spec={...catalog['E04.S01.P0'+n]},h=await H.setup(spec),a=bind(h),hs=h.raw.actors.denis.hands.l;
 const old=before?await H.setup({...spec,clip:path.relative(root,path.join(before,path.basename(spec.clip)))}):null,b=old&&bind(old);
 if(old){const projected=structuredClone(h.raw);projected.actors.denis.hands.l=old.raw.actors.denis.hands.l;assert.deepEqual(projected,old.raw);}
 if(n===1){const bad=(key,val)=>{const s=structuredClone(h.raw);s.actors.denis.hands.l.digitPose[key]=val;assert.throws(()=>H.readClip(s,H.curve));};
  bad('joints',{hand:[0,0,0]});bad('joints',{thumb_01:[46,0,0]});bad('weight',[[0,1.1]]);bad('weight',[[h.raw.duration+1,1]]);
 }
 const stats={n,distalVertices:a.digitsN,held:0,maxGapMm:Array(5).fill(0),maxPenMm:0,minOppRad:9,minElbowDeg:180,maxWristDeg:0,maxFrameWristMm:0};let last=null;
 for(let f=0;f<=24*h.raw.duration;f++){const t=f/24;a.pose(t,start);if(b)b.pose(t,start);summ.clipFrames++;summ.oldPlusNewPoses+=b?2:1;
  const rr=arm(a.hero,'l');if(last)stats.maxFrameWristMm=Math.max(stats.maxFrameWristMm,rr.wrist.distanceTo(last)*1000);last=rr.wrist;
  if(b&&f%3===0){const exactGesture=n===1&&t>=8.21&&t<=12.7;const names=['hand_r','lowerarm_r','foot_l','foot_r','head','neck_01','pelvis',...(exactGesture?['hand_l','lowerarm_l','index_03_l','thumb_03_l']:[])];
   for(const k of names)if(a.hero.bones[k]){assert.ok(H.world(a.hero.bones[k]).distanceTo(H.world(b.hero.bones[k]))<1e-8,k+' '+t);summ.controlBones++;}
   assert.deepEqual(a.hero.shape[0].morphTargetInfluences,b.hero.shape[0].morphTargetInfluences);summ.morphChecks++;
  }
  if(f%6||(n===1&&t>7.58&&t<15))continue;
  const m=a.measure();stats.held++;summ.heldPoses++;summ.wholeHandVertexChecks+=a.skinN;
  stats.maxGapMm=stats.maxGapMm.map((v,i)=>Math.max(v,m.gap[i]*1000));stats.maxPenMm=Math.max(stats.maxPenMm,m.pen*1000);stats.minOppRad=Math.min(stats.minOppRad,m.opp);
  stats.minElbowDeg=Math.min(stats.minElbowDeg,rr.elbowOpen);stats.maxWristDeg=Math.max(stats.maxWristDeg,rr.wristFlex);
  if(n===1&&t===3)summ.qa={after:m,before:b?b.measure():null};
 }
 results.push(stats);
 assert.ok(Math.max(...stats.maxGapMm)<3.2,JSON.stringify(stats));assert.ok(stats.maxPenMm<3,'mesh contacts do not bury knuckles');
 assert.ok(stats.minOppRad>1.3,'thumb opposes closed fingers');assert.ok(stats.minElbowDeg>42&&stats.maxWristDeg<88,JSON.stringify(stats));
 // Repeat a prior instant after a seek: no frame-order accumulation of finger curls.
 a.pose(1,start);const p=H.world(a.hero.bones.thumb_03_l);a.pose(6,start);a.pose(1,start);assert.ok(p.distanceTo(H.world(a.hero.bones.thumb_03_l))<1e-8);
}
console.log(JSON.stringify({summ,results}));
