// Offline optical regression: only material textures are removed from the decoder.
// The production set mesh, pose, joint winding, camera, receiver and skin are unchanged.
import assert from 'node:assert/strict';import fs from 'node:fs'; import path from 'node:path'; import {pathToFileURL} from 'node:url';
const vs=path.resolve('assets/visual'),prefix=pathToFileURL(vs+'/').href;
const T=await import(prefix+'vendor/three.mjs');const {GLTFLoader}=await import(prefix+'vendor/gltf.mjs');const {readClip,block,applyProps,frameCamera}=await import(prefix+'motion.mjs');
const source=fs.readFileSync(path.join(vs,'stage.mjs'),'utf8').replace(/(['"])\.\//g,'$1'+prefix)+'\nexport {curve,footing,still,actorFrom,perform,B};';const {curve,footing,still,actorFrom,perform,B}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
async function clean(name){
 const raw=fs.readFileSync(path.join(vs,name+'.glb'));const old=raw.readUInt32LE(12);const j=JSON.parse(raw.subarray(20,20+old));delete j.images;delete j.textures;delete j.samplers;for(const m of j.materials||[]){for(const k of Object.keys(m))if(k.toLowerCase().includes('texture'))delete m[k];for(const k of Object.keys(m.pbrMetallicRoughness||{}))if(k.toLowerCase().includes('texture'))delete m.pbrMetallicRoughness[k];}
 const s=Buffer.from(JSON.stringify(j)),n=(s.length+3)&~3;const head=Buffer.alloc(20+n,32);raw.copy(head,0,0,20);head.writeUInt32LE(n,12);s.copy(head,20);const tail=raw.subarray(20+old),full=Buffer.concat([head,tail]);full.writeUInt32LE(full.length,8);return (await new GLTFLoader().parseAsync(full.buffer.slice(full.byteOffset,full.byteOffset+full.byteLength),'')).scene;
}
const scene=new T.Scene(),scenery=await clean('e04_road'),cast={};scene.add(scenery);const loaders={denis:'actor01',vera:'actor02',older:'actor12'};for(const [r,v] of Object.entries(loaders)){cast[r]=actorFrom(await clean(v),r,new T.Texture());scene.add(cast[r].group);}
const w={actors:cast,scenery,n:{},defaults:[]};const camera=new T.PerspectiveCamera(36,16/9,.06,110);scene.add(camera);const pos=o=>o.getWorldPosition(new T.Vector3()),bl=v=>[v.x,-v.z,v.y].map(q=>+q.toFixed(3));
function earOf(a){const eye=a.mesh.getObjectByName('actor01_eyes'),face=a.mesh.getObjectByName('actor01_face');if(!eye||!face)return null;const p=new T.Vector3(),v=new T.Vector3(),b=new T.Box3();
 for(let i=0;i<eye.geometry.attributes.position.count;i++){eye.getVertexPosition(i,v);a.group.worldToLocal(eye.localToWorld(v));b.expandByPoint(v);}
 const ctr=b.getCenter(p);let pts=[];for(let i=0;i<face.geometry.attributes.position.count;i++){{const si=face.geometry.attributes.skinIndex,sw=face.geometry.attributes.skinWeight;let hw=0;for(let j=0;j<4;j++)if(face.skeleton.bones[si.getComponent(i,j)]?.name==='head')hw+=sw.getComponent(i,j);if(hw<.72)continue;}face.getVertexPosition(i,v);a.group.worldToLocal(face.localToWorld(v));if(v.x<ctr.x-.04&&v.y>=ctr.y-.050&&v.y<ctr.y+.010&&v.z<ctr.z-.035&&v.z>ctr.z-.155)pts.push(v.clone());}
 if(!pts.length)return null;pts.sort((l,r)=>l.x-r.x);const n=Math.max(2,Math.round(pts.length*.09)),me=new T.Vector3();for(const k of pts.slice(0,n))me.add(k);me.divideScalar(n);return [bl(a.group.localToWorld(me)),bl(a.group.localToWorld(ctr))];}
// Eye vertices are shared triangle borders. Test the interior of actual forward
// triangles, not a head bone or a point at a floating, unposed eyeball centre.
const eyes=cast.denis.mesh.getObjectByName('actor01_eyes'),eyeAttr=eyes.geometry.attributes.position,eyeIndex=eyes.geometry.index;
const eyeTriangles=[];
for(let j=0;j<eyeIndex.count;j+=3){
 const ix=[0,1,2].map(k=>eyeIndex.getX(j+k));eyeTriangles.push({ix,x:ix.reduce((v,i)=>v+eyeAttr.getX(i),0),z:ix.reduce((v,i)=>v+eyeAttr.getZ(i),0)});
}
const eyeFront=[-1,1].flatMap(side=>eyeTriangles.filter(q=>q.x*side>0).sort((a,b)=>b.z-a.z).slice(0,32)).sort((a,b)=>b.z-a.z);
function firstSurface(origin,point,clip,objects){
 const delta=point.clone().sub(origin);sights.set(origin,delta.clone().normalize());sights.near=camera.near;sights.far=delta.length()+.045;
 return sights.intersectObjects(objects,true).find(h=>{
  for(let o=h.object;o;o=o.parent)if(!o.visible||(o.userData?.stageGrantOnly===true&&!clip.props.has(o.name)))return false;
  const m=Array.isArray(h.object.material)?h.object.material[h.face.materialIndex]:h.object.material;
  return !m.transparent||m.opacity>.72;
 })?.object;
}
function hasAncestor(o,parent){for(;o;o=o.parent)if(o===parent)return true;return false;}
let heldSamples=0;
let samples=0;const sights=new T.Raycaster();
for(const stem of ['p01','p03','p05','p06']){
 const clip=JSON.parse(fs.readFileSync(path.join(vs,'clips/e04_e04_s01_'+stem+'.json')));
 const c=readClip(clip,curve),focus=stem==='p06'?'older':'denis';
 for(let i=0;i<=Math.round(c.duration*2);i++){const t=i*.5;
  for(const [role,a] of Object.entries(cast)){if(!c.actors.has(role))continue;perform(a,block(c,role,t,footing,still),{speaker:null,mouth:0},t,t,'measured','base');a.group.updateMatrixWorld(true);a.mesh.traverse(o=>{if(o.isSkinnedMesh)o.skeleton.update();});}
  applyProps(w,c,t,T,B);frameCamera(camera,c,t,T,B);scene.updateMatrixWorld(true);
  const head=pos(cast[focus].bones.head),cameraPos=pos(camera),d=head.clone().sub(cameraPos);sights.set(cameraPos,d.clone().normalize());sights.near=camera.near;sights.far=d.length()-.09;
  const obstruct=sights.intersectObjects(scenery.children,true).find(h=>{for(let obj=h.object;obj;obj=obj.parent)if(!obj.visible||(obj.userData?.stageGrantOnly===true&&!c.props.has(obj.name)))return false;return !h.object.material?.transparent||h.object.material.opacity>.72;});
  assert.equal(obstruct?.object?.name,undefined,stem+' '+t+' scenery blocks subject');const uv=head.clone().project(camera);assert(Math.abs(uv.x)<.80&&Math.abs(uv.y)<.78,stem+' '+t+' head center outside protected visual frame');
  if(stem==='p01'){
   const den=cast.denis,obstacles=[scenery,den.mesh],phone=scenery.getObjectByName('e04_receiver');
   // The production renderer does not cull animated meshes. Raycaster does,
   // so refresh the posed bounds rather than substituting the bind-pose shell.
   den.mesh.traverse(o=>{if(o.isSkinnedMesh&&o.visible){o.computeBoundingSphere();if(o.boundingBox)o.computeBoundingBox();}});
   const nearEye=eyeFront.some(({ix})=>{const p=new T.Vector3();for(const i of ix)p.add(eyes.getVertexPosition(i,new T.Vector3()));eyes.localToWorld(p.divideScalar(3));const uv=p.clone().project(camera);
    return Math.abs(uv.x)<.80&&Math.abs(uv.y)<.79&&firstSurface(cameraPos,p,c,obstacles)===eyes;});
   assert(nearEye,'p01 '+t+' neither eye is actually visible inside frame');
   // Before 2.5s it is being lifted from the dock. Once held, sample the
   // centreline of five different bands, not the buried grille/ear contact.
   if(t>=2.5){let visible=0;for(const z of [-.055,-.025,.01,.042,.063]){
    const p=phone.localToWorld(B(0,0,z)),uv=p.clone().project(camera);
    if(Math.abs(uv.x)<.88&&Math.abs(uv.y)<.88&&hasAncestor(firstSurface(cameraPos,p,c,obstacles),phone))visible++;
   }assert(visible>=3,'p01 '+t+' only '+visible+'/5 device bands are visible past posed skin/set');heldSamples++;}
  }
  if(focus==='older'){assert(cameraPos.distanceTo(pos(cast.vera.bones.head))>1.3,'camera occupies the near performer');}
  else if(stem!=='p01'||t>=3){const ear=earOf(cast.denis);assert(ear,'no actual head-bound ear surface');const grille=scenery.getObjectByName('e04_receiver').localToWorld(B(0,-.025,.044));assert(grille.distanceTo(B(...ear[0]))<.024,stem+' '+t+' receiver misses the ear');}
  samples++;
 }}
assert.equal(samples,126);assert.equal(heldSamples,26);console.log('126 half-second camera/performer samples, including 31 actual eye sightlines and 26 held-device poses; not an artistic review.');
