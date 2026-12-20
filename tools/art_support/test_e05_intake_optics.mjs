// Archive intake optical and contact regression; textures alone are stripped for Node.
// The production set mesh, pose, joint winding, camera, receiver and skin are unchanged.
import assert from 'node:assert/strict';import fs from 'node:fs'; import path from 'node:path'; import {pathToFileURL} from 'node:url';
const vs=path.resolve('assets/visual'),prefix=pathToFileURL(vs+'/').href;
const T=await import(prefix+'vendor/three.mjs');const {GLTFLoader}=await import(prefix+'vendor/gltf.mjs');const {readClip,block,applyProps,frameCamera}=await import(prefix+'motion.mjs');
const source=fs.readFileSync(path.join(vs,'stage.mjs'),'utf8').replace(/(['"])\.\//g,'$1'+prefix)+'\nexport {curve,footing,still,actorFrom,perform,B,dressVisible};';const {curve,footing,still,actorFrom,perform,B,dressVisible}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
async function clean(name){
 const raw=fs.readFileSync(path.join(vs,name+'.glb'));const old=raw.readUInt32LE(12);const j=JSON.parse(raw.subarray(20,20+old));delete j.images;delete j.textures;delete j.samplers;for(const m of j.materials||[]){for(const k of Object.keys(m))if(k.toLowerCase().includes('texture'))delete m[k];for(const k of Object.keys(m.pbrMetallicRoughness||{}))if(k.toLowerCase().includes('texture'))delete m.pbrMetallicRoughness[k];}
 const s=Buffer.from(JSON.stringify(j)),n=(s.length+3)&~3;const head=Buffer.alloc(20+n,32);raw.copy(head,0,0,20);head.writeUInt32LE(n,12);s.copy(head,20);const tail=raw.subarray(20+old),full=Buffer.concat([head,tail]);full.writeUInt32LE(full.length,8);return (await new GLTFLoader().parseAsync(full.buffer.slice(full.byteOffset,full.byteOffset+full.byteLength),'')).scene;
}

const scene=new T.Scene(),scenery=await clean('e05_reading'),dressing=await clean('e05_intake');scenery.add(dressing);scene.add(scenery);
const cast={};for(const [r,m] of Object.entries({denis:'actor01',vera:'actor02',archivist:'actor13'})){cast[r]=actorFrom(await clean(m),r,new T.Texture());dressVisible(cast[r],'patrol');scene.add(cast[r].group);}
const w={actors:cast,scenery,n:{},defaults:[]},cam=new T.PerspectiveCamera(36,16/9,.06,110);scene.add(cam);
const V=()=>new T.Vector3(),palm=(r,s)=>cast[r].bones['hand_'+s].getWorldPosition(V()).lerp(cast[r].bones['middle_01_'+s].getWorldPosition(V()),.68);
const prop=(n,v)=>scenery.getObjectByName(n).localToWorld(B(...v)),m={},
 sight=new T.Raycaster(),isDesc=(o,p)=>{for(;o;o=o.parent)if(o===p)return true;return false;};
for(const n of [1,2,3,4,5,6]){
 const id='e05_intake_p0'+n,clip=JSON.parse(fs.readFileSync(path.join(vs,'clips',id+'.json'))),c=readClip(clip,curve),hits=[],miss=[];
 const first=n<=2,middle=n===3||n===4,last=n>=5;
 for(const [role,a] of Object.entries(cast)){dressVisible(a,c.actors.get(role)?.costume==='everyday'?'everyday':'patrol');if(role!=='archivist')assert(Object.values(a.uniforms).flat().every(o=>!o.visible));}
 const ts=[...new Set([0,...Array.from({length:2*c.duration},(_,i)=>(i+1)/2),...(first?[6.65,7.72,8.42,9.07,13.89,14.22,14.35]:middle?[1.26,1.82,2.52,3.08,3.8,4.52,5.74,6.26,7.08,7.44,8.02,8.61,12.68,13.63,14.33]:[2.85,3.06,3.28,3.36,3.91,4.72,5.12,5.52,6.15,6.19,7.1])])].sort((a,b)=>a-b);
 for(const t of ts){
  for(const [role,a] of Object.entries(cast)){perform(a,block(c,role,t,footing,still),{speaker:null,mouth:0},t,t,'measured','base');a.group.updateMatrixWorld(true);}
  applyProps(w,c,t,T,B);frameCamera(cam,c,t,T,B);scene.updateMatrixWorld(true);
  if(first&&t<=14.35){const gap=palm('denis','r').distanceTo(prop('intake_cup',[.065,.004,.046]));m.cup=Math.max(m.cup||0,gap);if(gap>.015)miss.push(['cup',t,+gap.toFixed(3)]);}
  if(first&&t>=6.65&&t<=9.07){const gap=palm('archivist','l').distanceTo(prop('intake_gloves',[.010,-.028,.018]));m.gloves=Math.max(m.gloves||0,gap);if(gap>.015)miss.push(['gloves',t,+gap.toFixed(3)]);}
  if(middle){for(const [r,from,to,ofs,label] of [['archivist',1.26,3.8,[.009,-.028,.018],'pass'],['vera',3.08,18,[.016,.056,.017],'receive']]){
   if(t<from||t>to)continue;const gap=palm(r,'l').distanceTo(prop('intake_gloves',ofs));m[label]=Math.max(m[label]||0,gap);if(gap>.015)miss.push([label,t,+gap.toFixed(3)]);
  }}
  if(middle&&t>=6.26&&t<=8.61){const gap=palm('archivist','l').distanceTo(prop('intake_box_v',[.106,-.055,.115]));m.slide=Math.max(m.slide||0,gap);if(gap>.012)miss.push(['slide',t,+gap.toFixed(3)]);}
  if(last){for(const [r,side,id,from,ofs,key] of [
   ['denis','r','intake_box_d',3.06,[-.148,.008,.095],'dBoxR'],['denis','l','intake_box_d',3.06,[.148,.008,.095],'dBoxL'],
   ['vera','r','intake_box_v',5.12,[-.120,.005,.080],'vBoxR'],['vera','l','intake_box_v',5.12,[.120,.005,.080],'vBoxL'],
   ['archivist','r','intake_pen',2.85,[.010,-.002,.007],'pen']]){
   if(t<from)continue;const gap=palm(r,side).distanceTo(prop(id,ofs));m[key]=Math.max(m[key]||0,gap);if(gap>.012)miss.push([key,t,+gap.toFixed(3)]);
  }}

  // Resolve the intended surface from the real camera, not an approximate lens
  // vector. Actors and actual opaque scenery can block even a centred target.
  const goal=n===1&&t>=13.8?scenery.getObjectByName('intake_cup'):((n===2&&t>=7.4&&t<=9.25)||(middle&&t>=2&&t<=4.55))?scenery.getObjectByName('intake_gloves'):n===5&&t>=2.4&&t<=4.75?scenery.getObjectByName('intake_box_d'):n===6&&t>=3.28&&t<=6.16?scenery.getObjectByName('intake_box_v'):null;
  if(goal){
  for(const a of Object.values(cast))a.mesh.traverse(o=>{if(o.isSkinnedMesh&&o.visible){o.skeleton.update();o.computeBoundingSphere();if(o.boundingBox)o.computeBoundingBox();}});
   const xyz=goal===scenery.getObjectByName('intake_cup')?[0,0,.052]:n===5?[.132,-.035,.13]:n===6?[-.110,-.060,.047]:[.017,.020,.013],p=goal.localToWorld(B(...xyz)),uv=p.clone().project(cam),delta=p.clone().sub(cam.position);sight.set(cam.position,delta.clone().normalize());sight.near=cam.near;sight.far=delta.length()+.07;
   const hit=sight.intersectObjects([scenery,...Object.values(cast).map(a=>a.mesh)],true).find(h=>{for(let o=h.object;o;o=o.parent)if(!o.visible)return false;return !h.object.material?.transparent||h.object.material.opacity>.72;});
   hits.push([t,hit?.object?.name||null,isDesc(hit?.object,goal),+uv.x.toFixed(2),+uv.y.toFixed(2)]);}
 }
 const ms=first?['cup','gloves']:middle?['pass','receive','slide']:['dBoxR','dBoxL','vBoxR','vBoxL','pen'];
 assert(ms.every(k=>Number.isFinite(m[k])&&m[k]<.012),id+' hand drift '+JSON.stringify({m,miss}));
 assert(hits.length>=7&&hits.every(q=>q[2]&&Math.abs(q[3])<.80&&Math.abs(q[4])<.78),id+' key physical surface not clear in frame '+JSON.stringify(hits));
 console.log(id,ts.length+' posed samples, '+hits.length+' first-surface visibility checks, '+JSON.stringify(m));
}

// Returning the same live rig to a ranked shot restores all tier-specific layers.
// The card/save never loses the equipped rank just because a scene has plain clothes.
for(const a of [cast.denis,cast.vera]){assert.equal(a.worn,'everyday');dressVisible(a,'patrol');assert.equal(a.worn,'patrol');assert(a.uniforms.patrol.every(o=>o.visible));assert(a.carrier.every(o=>o.visible));}
