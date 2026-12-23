// Physical High optics: spoiler-free route geometry only; no A/V approval.
import assert from 'node:assert/strict';import fs from 'node:fs';import path from 'node:path';let root=path.resolve(process.argv[2]||'.');
let hs=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8').replace("j('art/units/E05.json').shots[sid]","j('art/units/E02.json').shots[sid]");const H=await import('data:text/javascript;base64,'+Buffer.from(hs).toString('base64')),T=H.T;
const h=await H.setup('E02.S03.P02'),v=new T.Vector3(),w=new T.Vector3(),ray=new T.Raycaster(),sh=h.obj('sq_wrap'),scene=h.scene;
const cachePose=a=>a.mesh.traverse(o=>{if(!o.isSkinnedMesh||!o.visible)return;o.skeleton.update();o.userData.staticFn??=o.getVertexPosition.bind(o);o.getVertexPosition=o.userData.staticFn;let k=o.geometry.attributes.position.count;o.userData.pp??=new Float64Array(3*k);const x=o.userData.pp;
 for(let i=0;i<k;i++)o.getVertexPosition(i,v).toArray(x,i*3);o.getVertexPosition=(i,t)=>t.fromArray(x,i*3);o.computeBoundingSphere();if(o.boundingBox)o.computeBoundingBox();});
function visible(obj){for(let o=obj;o;o=o.parent)if(!o.visible||(o.userData?.stageGrantOnly===true&&!h.c.props.has(o.name)))return false;return true;}
function clear(q,src){const delta=q.clone().sub(src),len=delta.length();ray.set(src,delta.normalize());ray.far=len-.013;ray.near=.04;
 const hits=ray.intersectObjects([h.sc,...Object.values(h.actors).map(a=>a.mesh)],true);
 for(const a of hits){if(!visible(a.object))continue;let ok=true;for(let p=a.object;p;p=p.parent)if(p===sh)ok=false;
 if(ok&&a.object?.material?.name!=='clear_glass')return a.object.name;}return '';}
const screen=(x,y)=>h.obj('sq_wrap').localToWorld(H.B(x,y,.0025));
const samples=[];for(let i=-1;i<=1;i++)for(let j=-1;j<=1;j++)samples.push([i*.048,j*.096]);

const seen=[],near=[];
let speed=0,ang=0,last=null;for(let i=0;i<=190;i++){const t=i/10;H.frameCamera(h.cam,h.c,t,T,H.B);if(last){speed=Math.max(speed,10*h.cam.position.distanceTo(last.p));ang=Math.max(ang,10*180/Math.PI*h.cam.quaternion.angleTo(last.q));}last={p:h.cam.position.clone(),q:h.cam.quaternion.clone()};}
for(const t of [8.4,9.3,10.2,11,11.8,12.4,13.2,14.4,15.8,16.9,18,18.9,19]){
 h.present(t);for(const a of Object.values(h.actors))cachePose(a);
 // Eight short rays across the actual near frustum check that the new
 // travelling lens is not travelling into an opaque character or post.
 for(const x of [-.9,0,.9])for(const y of [-.9,0,.9]){const pt=new T.Vector3(x,y,-.4).unproject(h.cam),dir=pt.sub(h.cam.position).normalize();ray.set(h.cam.position,dir);ray.near=.00001;ray.far=.19;
 let hit=ray.intersectObjects([h.sc,...Object.values(h.actors).map(a=>a.mesh)],true).find(f=>visible(f.object)&&f.object?.material?.name!=='clear_glass');if(hit)near.push({t,x,y,dist:+hit.distance.toFixed(5),name:hit.object.name});}
 if(t<15.8)continue;
 const pts=samples.map(q=>screen(...q)),screenPts=pts.map(q=>q.clone().project(h.cam)),seenN=pts.map(pt=>clear(pt,h.cam.position)).filter(ob=>!ob||ob.startsWith('sq_buckle')).length;
 const box=new T.Box3();sh.traverse(o=>{if(!o.isMesh)return;for(let i=0;i<o.geometry.attributes.position.count;i++){o.getVertexPosition(i,v);o.localToWorld(v);v.project(h.cam);box.expandByPoint(v);}});
 const q={t,visible:seenN,fullWidthNativePx:Math.round((box.max.x-box.min.x)*480),fullHeightNativePx:Math.round((box.max.y-box.min.y)*270)};
 assert(screenPts.every(p=>Math.max(Math.abs(p.x),Math.abs(p.y))<.8&&p.z>=0&&p.z<1),'cue outside protected centre');
 seen.push(q);
}
console.log(JSON.stringify({speedMps:speed,angularSpeedDegS:ang,near,seen},null,2));
assert(speed<=1.65&&ang<44);assert(near.length===0,'lens grazes scene or actor');
assert(seen.every(s=>s.visible>=8&&s.fullWidthNativePx>=69&&s.fullHeightNativePx>=23),'late material cue no longer reads at native 960x540');
