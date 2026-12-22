// Posed distal pad triangles/vertices against the unchanged, physically mounted
// number plaque. Independent of display/camera; never an A/V signoff.
import path from 'node:path';import fs from 'node:fs';import assert from 'node:assert/strict';
const root=path.resolve(process.argv[2]||'.'),old=process.argv.includes('--before');
const text=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8').replace("const row=j('art/units/E05.json').shots[sid],sc=","const base=j('art/catalog.json').shots[sid],row={...base,...base.performances.Nsafe_Tpre},sc=");
const H=await import('data:text/javascript;base64,'+Buffer.from(text).toString('base64')),h=await H.setup('E08.T01.K'),a=h.actors.timur,T=H.T,face=a.mesh.getObjectByName('actor07_face'),d=H.j;
const joints=['thumb','index','middle','ring','pinky'];function skinIds(names){const v=face.geometry.attributes,bi=new Set(names.map(n=>face.skeleton.bones.findIndex(b=>b.name===n)));const arr=[];for(let i=0;i<v.position.count;i++)for(let k=0;k<4;k++)if(bi.has(v.skinIndex.getComponent(i,k))&&v.skinWeight.getComponent(i,k)>=.42){arr.push(i);break;}return arr;}
const fingertip=skinIds(['index_03_l']);const whole=skinIds(['hand_l',...joints.flatMap(n=>[1,2,3].map(j=>n+'_0'+j+'_l'))]);const rightDigits=joints.map(n=>skinIds([n+'_03_r']));
function skin(i){return face.localToWorld(face.getVertexPosition(i,new T.Vector3()));}
function dir(b,c){return H.world(a.bones[c]).sub(H.world(a.bones[b])).normalize();}
function ang(a,b){return a.angleTo(b)*180/Math.PI;}
function P(v){return [v.x,-v.z,v.y];}
const rr=(x)=>+x.toFixed(3);
const mat=h.obj('take_old_sign');const report={posedFrames:0,contactFrames:0,skinPointsPerFrame:whole.length,padCandidates:fingertip.length,plateMaxIntrusionMm:0,cheekMaxIntrusionMm:0,contactErrorMm:0,worstWristAngle:0,worstRightFingerTurn:0,beforeGapMm:null,afterGapMm:null,samplesWithContact:0,samples:[]};

for(let i=0;i<=180;i++){
 const t=45+i/12;h.present(t);a.mesh.traverse(o=>{if(o.isSkinnedMesh)o.skeleton.update()});++report.posedFrames;
 const tipdir=dir('index_02_l','index_03_l');const all=whole.map(skin),dpad=fingertip.map(skin).sort((a,b)=>b.clone().sub(a).dot(tipdir)).slice(0,Math.max(3,Math.round(fingertip.length*.17)));
 const pad=dpad.reduce((a,b)=>a.add(b),new T.Vector3()).multiplyScalar(1/dpad.length),v=P(pad);v[1]=Math.max(...dpad.map(p=>-p.z));let err=(5.1935-v[1])*1000;
 const sphereGap=Math.hypot(Math.max(-2.741-v[0],0,v[0]+2.503),Math.max(5.1935-v[1],0),Math.max(1.252-v[2],0,v[2]-1.392));
 if(i===0)report.beforeGapMm=rr(sphereGap*1000);if(i===180)report.afterGapMm=rr(sphereGap*1000);
 // Continuous solid boxes for the original face/substrate; a point past the
 // far edge of a plate is still inside its correctly continuous masonry.
 for(const p of all){
  const [x,y,z]=P(p);
  if(x> -2.741&&x< -2.503&&z>1.253&&z<1.391)report.plateMaxIntrusionMm=Math.max(report.plateMaxIntrusionMm,(y-5.1935)*1000);
  if(x> -2.800&&x< -2.444&&z>.1&&z<1.465&&(y-5.253)*1000>report.cheekMaxIntrusionMm){report.cheekMaxIntrusionMm=(y-5.253)*1000;report.cheekWorst=[t,x,y,z];}
 }
 const w=ang(dir('lowerarm_r','hand_r'),dir('hand_r','middle_01_r'));report.worstWristAngle=Math.max(report.worstWristAngle,w);
 for(const n of joints.slice(1)){const t1=ang(dir(n+'_01_r',n+'_02_r'),dir(n+'_02_r',n+'_03_r'));report.worstRightFingerTurn=Math.max(report.worstRightFingerTurn,t1);}
 if(t>=50&&t<=54){++report.contactFrames;if(sphereGap<.004&&Math.abs(err)<4)++report.samplesWithContact;report.contactErrorMm=Math.max(report.contactErrorMm,sphereGap*1000,Math.abs(err));}
 if(i%12===0)report.samples.push([t,v.map(rr),rr(err),rr(w)]);

}
const peers=[];
for(const lens of ['k','m','r','v'])for(const tail of ['2','2w','2l']){
 const p=d('assets/visual/clips/e08_t01_'+lens+'_'+tail+'.json');if(!old){assert.deepEqual(p.actors.timur.hands,h.raw.actors.timur.hands);assert.deepEqual(p.actors.timur.elbows,h.raw.actors.timur.elbows);}
 peers.push([lens,tail]);}
report.samePhysicalVariants=peers.length;
console.log(JSON.stringify(report));
if(!old){assert.equal(report.contactFrames,49);assert.equal(report.samplesWithContact,49);assert(report.worstWristAngle<15&&report.worstRightFingerTurn<32,'free right hand is bent or pinched');assert(report.contactErrorMm<4,'pad away from plaque');
 assert(report.plateMaxIntrusionMm<2.1&&report.cheekMaxIntrusionMm<2.1,'finger/hand penetrates mounted object');
 assert(report.beforeGapMm>100&&report.afterGapMm>100,'no approach/release');}
