// Actual High skin, physical pad and cylindrical shoe support. Not an A/V sign-off.
import assert from 'node:assert/strict';import fs from 'node:fs';import path from 'node:path';
const root=path.resolve(process.argv[2]||'.'),j=p=>JSON.parse(fs.readFileSync(path.join(root,p)));
let src=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8').replace("j('art/units/E05.json').shots[sid]",'sid');
const H=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64')),T=H.T,tab=j('art/units/E09.json').shots;
const only=process.argv.includes('--measure-only'),rnd=x=>Number(x.toFixed(5)),A=new T.Vector3(),UP=new T.Vector3(0,1,0),rc=new T.Raycaster();
const bound={x:-3.362,y:2.045,dx:.18,dy:.175,b:.579,top:.657},bar={x:-3.34,y:2.166,z:.315,half:.16,r:.011};
function skin(actor,t){let embeddedTorso=0,underPad=0,minHip=Infinity,minThigh=Infinity,contact=0;
 actor.mesh.traverse(o=>{if(!o.isSkinnedMesh||!o.visible||!o.name.includes('casualsuit'))return;o.skeleton.update();
  const attr=o.geometry.attributes,SI=attr.skinIndex,SW=attr.skinWeight;if(!o.userData.seatVerts){
   const vv=[];for(let i=0;i<attr.position.count;i++){let b=0,v=0;for(let k=0;k<4;k++){const w=SW.getComponent(i,k);if(w>v){v=w;b=SI.getComponent(i,k)}}const n=o.skeleton.bones[b].name;if(n==='pelvis'||/^(spine_|thigh_)/.test(n))vv.push([i,n]);}o.userData.seatVerts=vv;}
  for(const [i,n] of o.userData.seatVerts){const v=o.localToWorld(o.getVertexPosition(i,A));if(Math.abs(v.x-bound.x)>bound.dx||Math.abs(-v.z-bound.y)>bound.dy)continue;const z=v.y;
   if(n.startsWith('spine_')&&z<=bound.top)embeddedTorso++;
   if(n==='pelvis')minHip=Math.min(minHip,z);if(n.startsWith('thigh_'))minThigh=Math.min(minThigh,z);
   if(n==='pelvis'||n.startsWith('thigh_')){if(z>bound.b&&z<bound.top-.015)underPad++;if(Math.abs(z-bound.top)<.012)contact++;}
  }
 });return {embeddedTorso,underPad,minHip,minThigh,contact};}
function footSupport(o){o.skeleton.update();if(!o.userData.baseSkin)o.userData.baseSkin=o.getVertexPosition.bind(o);
 o.getVertexPosition=o.userData.baseSkin;const data=o.userData.verts??=new Float64Array(3*o.geometry.attributes.position.count);
 for(let i=0;i<data.length/3;i++)o.getVertexPosition(i,A).toArray(data,3*i);
 o.getVertexPosition=(i,t)=>t.fromArray(data,3*i);o.computeBoundingSphere();if(o.boundingBox)o.computeBoundingBox();
 for(const m of Array.isArray(o.material)?o.material:[o.material])m.side=T.DoubleSide;
 const minGap=[Infinity,Infinity],good=[0,0];let overlap=0;
 for(let i=0;i<=24;i++)for(const f of [-.70,0,.70]){
  const x=bar.x-bar.half+.004+(2*bar.half-.008)*i/24,dy=bar.r*f,top=bar.z+Math.sqrt(bar.r**2-dy**2),bottom=2*bar.z-top;
  rc.set(new T.Vector3(x,0,-bar.y-dy),UP);rc.near=0;rc.far=.73;
  const z=[];for(const h of rc.intersectObject(o,false))if(!z.length||h.point.y-z.at(-1)>.0001)z.push(h.point.y);
  for(let k=0;k+1<z.length;k+=2){if(z[k+1]<bottom-.03)continue;const gap=z[k]-top,idx=x<bar.x?0:1;
    minGap[idx]=Math.min(minGap[idx],gap);if(Math.abs(gap)<.009)good[idx]++;
    overlap=Math.max(overlap,Math.min(top,z[k+1])-Math.max(bottom,z[k]));
  }
 }return {minGap,good,overlap};}
const rows=[];for(const num of [11,12,17,18]){
 const cfg=tab['E09.S06.P'+num],h=await H.setup(cfg),actor=h.actors.lida;H.dressVisible(actor,'elite');
 const shoe=actor.mesh.getObjectByName('actor06_shoes03');assert(shoe&&h.obj('dispatch_stool'));
 const times=[...new Set([...Array.from({length:91},(_,i)=>+(9.35+i*.025).toFixed(4)),...Array.from({length:18},(_,i)=>+(11.6+i*.60).toFixed(4)),22])].sort((a,b)=>a-b);
 let maxTorso=0,maxPad=0,maxBar=0,worstSole=0,minContact=9999,mouthHigh=9,minFaceClearance=9,maxPalm=0,palmCount=0,maxRelativeMotion=0,last=null;const errors=[];
 for(const t of times){h.present(t);actor.mesh.updateMatrixWorld(true);const s=skin(actor,t),foot=footSupport(shoe),m=H.block(h.c,'lida',t,H.footing,H.still);
  maxTorso=Math.max(maxTorso,s.embeddedTorso);maxPad=Math.max(maxPad,s.underPad);maxBar=Math.max(maxBar,foot.overlap);
  if(t>=11.4){minContact=Math.min(minContact,s.contact);
    if(!foot.good.every(x=>x>0))errors.push([rnd(t),'no sole support',foot.good]);
    worstSole=Math.max(worstSole,...foot.minGap.map(Math.abs));const height=H.world(actor.bones.head).y;mouthHigh=Math.min(mouthHigh,height-1.145);}
  for(const side of ['r','l']){const hand=m.hands?.[side];if((hand?.values?.[3]||0)>.99){
    const p=H.world(actor.bones['hand_'+side]).lerp(H.world(actor.bones['middle_01_'+side]),.68),[x,y,z]=hand.values;
    maxPalm=Math.max(maxPalm,p.distanceTo(H.B(x,y,z)));palmCount++;
  }}
  const pp=H.world(actor.bones.pelvis);if(last)maxRelativeMotion=Math.max(maxRelativeMotion,pp.distanceTo(last.p)/(t-last.t));last={t,p:pp};
 }
 const q={shot:num,poseCount:times.length,maxTorsoVerticesBelowPad:maxTorso,maxHipOrThighInSolidPad:maxPad,maxCylinderPenetrationM:rnd(maxBar),minSettledContactVertices:minContact,maxSettledSoleGapM:rnd(worstSole),headBaseAboveButtonsM:rnd(mouthHigh),lockedPalmSamples:palmCount,maxLockedPalmOffsetM:rnd(maxPalm),maxPelvisSpeedMps:rnd(maxRelativeMotion),errors:errors.slice(0,3)};
 rows.push(q);if(!only){assert.equal(maxTorso,0);assert.equal(maxPad,0);assert(maxBar<.004&&Number.isFinite(maxRelativeMotion)&&maxRelativeMotion<2);assert(worstSole<.006&&minContact>0&&mouthHigh>.17);assert(palmCount>2&&maxPalm<.025);assert(errors.length===0);}
}console.log(JSON.stringify(rows,null,2));
