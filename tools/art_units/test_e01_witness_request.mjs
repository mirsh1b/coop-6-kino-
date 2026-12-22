/** Both actual square lenses; filmed problem was a held arm through a 5.196s line.
 * node tools/art_units/test_e01_witness_request.mjs . [previous stage.mjs]
 * Base footage is separate; numerical checks are not a rerecording.
 */
import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';import {arm} from './rig_pose_metrics.mjs';
const root=path.resolve(process.argv[2]||'.'),oldStage=process.argv[3];
const code=fs.readFileSync(root+'/tools/art_units/e05_transfer_metric_helpers.mjs','utf8')
 .replace('perform,dressVisible,B};','perform,dressVisible,B,motion,cameraFor,paperAndProps,setupWorld};')
 .replace('dressVisible,B,attachDressing}','dressVisible,B,motion,cameraFor,paperAndProps,setupWorld,attachDressing}')
 .concat('\nexport {model};');
const open=s=>import('data:text/javascript;base64,'+Buffer.from(s).toString('base64'));
const H=await open(code),P=oldStage?await open(code.replace("fs.readFileSync(path.join(vs,'stage.mjs'),'utf8')",`fs.readFileSync(${JSON.stringify(path.resolve(oldStage))},'utf8')`)):null;
const T=H.T,cat=H.j('art/catalog.json').shots,raw=H.j('story/episodes/E01.json').scenes['E01.S02A'],line=raw.cues.find(c=>c.speaker==='anton');
const marks=[3.2,4.0,4.5,5.75,7.36,8.4,10.05,13.65],usec=(x,d)=>Math.round(x*d);
assert.equal(line.atMs,13800);assert.equal(H.j('audio/catalog.json')[line.lineId].durationMs,5196);
async function stage(m,id){const c=cat[id],cast=c.cast.map(o=>({...o,uniformTier:o.role==='anton'?undefined:'trainee'}));
 const d={...c,role:id.endsWith('6')?'denis':'vera',variant:'A',shotId:id,shotDurationMs:14400,cast},sources=new Map();
 for(const x of cast)sources.set(x.role,await m.model(x.model));
 const w=m.setupWorld(await m.model(c.model),sources,d,new T.Texture(),null);
 return {m,w,d,cam:new T.PerspectiveCamera(42,16/9,.06,110)};}
function pose(s,t){const {m,w,d,cam}=s,st=t+10.6;
 for(const [role,a]of Object.entries(w.actors)){const mot=m.motion(role,d.set,d.setup,t,st,d.variant);
  m.perform(a,mot,{speaker:t>=3.2&&t<8.396?'anton':null,mouth:.47+.3*Math.cos(t*7)},t,st,d.setup,d.variant);}
 m.paperAndProps(w,d,t,st);m.cameraFor(cam,w,d,t,st);w.scene.updateMatrixWorld(true);cam.updateMatrixWorld(true);}
function blocked(s,p){const v=p.clone().sub(s.cam.position),r=new T.Raycaster(s.cam.position,v.clone().normalize(),.06,v.length()-.034);
 const arr=[s.w.scenery,...Object.values(s.w.actors).map(a=>a.mesh),s.w.paper];const h=r.intersectObjects(arr,true).find(h=>{for(let o=h.object;o;o=o.parent)if(!o.visible)return false;const m=Array.isArray(h.object.material)?h.object.material[h.face.materialIndex]:h.object.material;return !(m?.transparent&&m.opacity<.65);});
 return h?.object.name;}
const results=[];
for(const id of ['E01.S01.P06','E01.S01.P07']){
 const active=await stage(H,id),prev=P?await stage(P,id):null,a=active.w.actors.anton,rows=[],r={id,frames:0,eyePan:0,controls:0,rays:0,clear:0,wristPeakMm:0,minElbow:180,maxWrist:0};
 const lo=[Infinity,Infinity],hi=[-Infinity,-Infinity];
 for(const [variant,rate] of [['A',30],['B',2],['C',2],['D',2]]){active.d.variant=variant;if(prev)prev.d.variant=variant;
  let last=null;
  for(let n=0;n<=Math.floor(14.4*rate);n++){const t=n/rate;pose(active,t);const ap=arm(a,'r'),cam=active.cam;
   const uv=ap.wrist.clone().project(cam);
   if(variant==='A'&&t>=3.2&&t<=8.396){lo[0]=Math.min(lo[0],ap.wrist.y);hi[0]=Math.max(hi[0],ap.wrist.y);}
   if(variant==='A'){if(last)r.wristPeakMm=Math.max(r.wristPeakMm,ap.wrist.distanceTo(last)*1000);last=ap.wrist;
    r.minElbow=Math.min(r.minElbow,ap.elbowOpen);r.maxWrist=Math.max(r.maxWrist,ap.wristFlex);r.frames++;}
   if(prev){pose(prev,t);const pp=arm(prev.w.actors.anton,'r');const unchanged=variant!=='A'||t<=2.56||t>=13.65;
    for(const [role,k] of [['anton','foot_r'],['anton','foot_l'],['anton','hand_l'],['denis','hand_l'],['vera','hand_l'],['denis','head'],['vera','head'],...(unchanged?[['anton','hand_r']]:[])]){assert.ok(H.world(active.w.actors[role].bones[k]).distanceTo(P.world(prev.w.actors[role].bones[k]))<1e-8,role+k);r.controls++;}
    assert.ok(cam.position.distanceTo(prev.cam.position)<1e-9&&cam.quaternion.angleTo(prev.cam.quaternion)<1e-7&&cam.fov===prev.cam.fov,'preserve actual framing');
    assert.equal(active.w.paper.visible,prev.w.paper.visible);assert.ok(active.w.paper.position.distanceTo(prev.w.paper.position)<1e-8&&active.w.paper.quaternion.angleTo(prev.w.paper.quaternion)<1e-7);
    assert.deepEqual(a.shape[0].morphTargetInfluences,prev.w.actors.anton.shape[0].morphTargetInfluences);
    if(variant==='A'&&t>=3.2&&t<=8.396){lo[1]=Math.min(lo[1],pp.wrist.y);hi[1]=Math.max(hi[1],pp.wrist.y);}
    if(variant==='A'&&t>=3.2&&t<=8.4)r.eyePan=Math.max(r.eyePan,T.MathUtils.radToDeg(a.bones.head.quaternion.angleTo(prev.w.actors.anton.bones.head.quaternion)));
   }
   if(variant==='A'&&marks.some(k=>usec(k,rate)===n)){
    const p0=prev&&arm(prev.w.actors.anton,'r').wrist,old=p0?.clone().project(prev.cam),delta=old?Math.hypot((old.x-uv.x)*384,(old.y-uv.y)*216):null;
    for(const actor of Object.values(active.w.actors))actor.mesh.traverse(o=>{if(o.isSkinnedMesh&&o.visible){o.skeleton.update();o.computeBoundingSphere();if(o.boundingBox)o.computeBoundingBox();}});
    const tips=['index_03_r','middle_03_r','thumb_03_r'].map(k=>H.world(a.bones[k]));let clear=0;
    for(const tip of tips){const q=tip.clone().project(cam);if(Math.abs(q.x)<.95&&Math.abs(q.y)<.95&&!blocked(active,tip))clear++;}r.rays+=3;r.clear+=clear;
    rows.push({t,dy:ap.wrist.y,uv:[uv.x,uv.y],deltaPx:delta,clear});}
  }
 }
 r.speakingHandExcursionMm=1000*(hi[0]-lo[0]);if(prev)r.priorSpeakingHandExcursionMm=1000*(hi[1]-lo[1]);
 assert.ok(r.speakingHandExcursionMm>200&&r.speakingHandExcursionMm<300,'the witness visibly indicates himself');
 if(prev){assert.ok(r.priorSpeakingHandExcursionMm<10);assert.ok(rows[1].deltaPx>40&&rows[4].deltaPx>15,'each separate semantic gesture must read on this physical camera');}
 assert.ok(rows[1].clear>=2&&rows[4].clear>=2,'actual sign/ask tips not buried or masked');
 r.rows=rows;results.push(r);assert.ok(r.wristPeakMm<34&&r.minElbow>36&&r.maxWrist<85,JSON.stringify(r));assert.equal(rows.length,marks.length);
}
console.log(JSON.stringify(results));
