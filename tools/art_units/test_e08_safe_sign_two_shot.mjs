/** Native camera/skin, no mock or browser. A separate replay of the real pair is necessary. */
import path from 'node:path';import fs from 'node:fs';import assert from 'node:assert/strict';
const root=path.resolve(process.argv[2]||'.'),before=process.argv[3]&&JSON.parse(fs.readFileSync(process.argv[3]));
const code=fs.readFileSync(root+'/tools/art_units/e05_transfer_metric_helpers.mjs','utf8')
 .replace("const row=j('art/units/E05.json').shots[sid],sc=","const base=j('art/catalog.json').shots[sid];const row={...base,...base.performances.Nsafe_Tpre},sc=")
 .replace("'everyday':'trainee'","'everyday':(['denis','vera'].includes(person.role)?'patrol':'trainee')");
const H=await import('data:text/javascript;base64,'+Buffer.from(code).toString('base64')),T=H.T;
const s=await H.setup('E08.T01.K'),c=s.c,raw=s.raw,a=s.actors.timur,sign=s.obj('take_old_sign'),old=before?H.readClip(before,H.curve):null;
const stats={frames:0,faceSurfaceSamples:0,faceClippedFrames:0,priorClippedFrames:0,signCutFrames:0,rayProbes:0,blocked:0,scaledMaxFaceX:0,scaledMaxFaceY:0,signMaxX:0,signMaxY:0,peakPanDegPerSecond:0};let last=null;
const memory=new T.PerspectiveCamera(42,16/9,.06,110);const mesh=[],seen=new Set();a.mesh.traverse(o=>{if(!o.isSkinnedMesh||!o.visible)return;
 const i=o.geometry.attributes.skinIndex,w=o.geometry.attributes.skinWeight;
 if(!i||!w)return;for(let n=0;n<i.count;n++)for(let k=0;k<4;k++)if(o.skeleton.bones[i.getComponent(n,k)].name==='head'&&w.getComponent(n,k)>.7){mesh.push([o,n]);seen.add(o);break;}});
assert.ok(mesh.length>500,'real face geometry needed');
if(before){const oldWithNewLens={...before,camera:raw.camera};assert.deepEqual(oldWithNewLens,raw,'the only change is the lens track');
 for(let i=0;i<raw.camera.length;i++){const k=raw.camera[i];assert.deepEqual(k.slice(0,4),before.camera[i].slice(0,4));if(k[0]<=64.8||k[0]>=75.6)assert.deepEqual(k,before.camera[i]);}}
const locations=[[-2.622,5.19,1.322],...[-.118,.118].flatMap(x=>[-.068,.068].map(z=>[-2.622+x,5.19,1.322+z]))].map(q=>s.pt('take_old_sign',...q));
for(let f=0;f<=144;f++){const t=64.5+f/12;s.present(t);
 if(last)stats.peakPanDegPerSecond=Math.max(stats.peakPanDegPerSecond,last.angleTo(s.cam.quaternion)*180/Math.PI*12);last=s.cam.quaternion.clone();
 if(t<65.6||t>73.2)continue;
 if(old){H.frameCamera(memory,old,t,T,H.B);memory.updateMatrixWorld(true);}
 for(const o of seen)o.skeleton.update();
 let xx=0,yy=0,ox=0,oy=0;
 for(const [o,n] of mesh){const p=o.localToWorld(o.getVertexPosition(n,new T.Vector3())),uv=p.clone().project(s.cam);
  xx=Math.max(xx,Math.abs(uv.x));yy=Math.max(yy,Math.abs(uv.y));if(old){p.project(memory);ox=Math.max(ox,Math.abs(p.x));oy=Math.max(oy,Math.abs(p.y));}
 }
 stats.frames++;stats.faceSurfaceSamples+=mesh.length;stats.faceClippedFrames+=xx>=1||yy>=1;stats.priorClippedFrames+=ox>=1||oy>=1;
 stats.scaledMaxFaceX=Math.max(stats.scaledMaxFaceX,xx);stats.scaledMaxFaceY=Math.max(stats.scaledMaxFaceY,yy);
 let cut=false;for(const p of locations){const uv=p.clone().project(s.cam);stats.signMaxX=Math.max(stats.signMaxX,Math.abs(uv.x));stats.signMaxY=Math.max(stats.signMaxY,Math.abs(uv.y));cut ||=Math.abs(uv.x)>=1||Math.abs(uv.y)>=1;}stats.signCutFrames+=cut;
 if(f%6===0){const face=H.world(a.bones.head).add(H.B(0,0,.055));for(const [p,o] of [[face,a.group],...locations.map(p=>[p,sign])]){stats.rayProbes++;if(s.hit(p,o,true))stats.blocked++;}}
}
console.log(JSON.stringify(stats));assert.equal(stats.faceClippedFrames,0);assert.equal(stats.signCutFrames,0);assert.equal(stats.blocked,0);assert.ok(stats.scaledMaxFaceX<.86&&stats.scaledMaxFaceY<.96&&stats.signMaxX<.9&&stats.signMaxY<.9);
assert.ok(stats.peakPanDegPerSecond<48);if(before)assert.ok(stats.priorClippedFrames>50);
