// Role clip regression fixture. Only the pixel images are stripped for Node.
// The production set mesh, pose, joint winding, camera, receiver and skin are unchanged.
import fs from 'node:fs'; import path from 'node:path'; import {pathToFileURL} from 'node:url';
const vs=path.resolve('assets/visual'),prefix=pathToFileURL(vs+'/').href;
const T=await import(prefix+'vendor/three.mjs');const {GLTFLoader}=await import(prefix+'vendor/gltf.mjs');const {readClip,block,applyProps,frameCamera}=await import(prefix+'motion.mjs');
const source=fs.readFileSync(path.join(vs,'stage.mjs'),'utf8').replace(/(['"])\.\//g,'$1'+prefix)+'\nexport {curve,footing,still,actorFrom,perform,B,dressVisible};';const {curve,footing,still,actorFrom,perform,B,dressVisible}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
async function clean(name){
 const raw=fs.readFileSync(path.join(vs,name+'.glb'));const old=raw.readUInt32LE(12);const j=JSON.parse(raw.subarray(20,20+old));delete j.images;delete j.textures;delete j.samplers;for(const m of j.materials||[]){for(const k of Object.keys(m))if(k.toLowerCase().includes('texture'))delete m[k];for(const k of Object.keys(m.pbrMetallicRoughness||{}))if(k.toLowerCase().includes('texture'))delete m.pbrMetallicRoughness[k];}
 const s=Buffer.from(JSON.stringify(j)),n=(s.length+3)&~3;const head=Buffer.alloc(20+n,32);raw.copy(head,0,0,20);head.writeUInt32LE(n,12);s.copy(head,20);const tail=raw.subarray(20+old),full=Buffer.concat([head,tail]);full.writeUInt32LE(full.length,8);return (await new GLTFLoader().parseAsync(full.buffer.slice(full.byteOffset,full.byteOffset+full.byteLength),'')).scene;
}


export async function makeDesk(name){
 const scene=new T.Scene(),scenery=await clean('e05_reading'),dressing=await clean(name);scenery.add(dressing);scene.add(scenery);
 const cast={};for(const [r,m] of Object.entries({denis:'actor01',vera:'actor02',archivist:'actor13'})){cast[r]=actorFrom(await clean(m),r,new T.Texture());scene.add(cast[r].group);}
 const w={actors:cast,scenery,n:{},defaults:[]},cam=new T.PerspectiveCamera(36,16/9,.06,110);scene.add(cam);const V=()=>new T.Vector3(),sight=new T.Raycaster();
 const point=(id,v)=>{const o=scenery.getObjectByName(id);if(!o)throw Error('missing '+id);return o.localToWorld(B(...v));};let refreshed=false;
 return {
  scene,scenery,cast,cam,point,
  clip(id){const c=readClip(JSON.parse(fs.readFileSync(path.join(vs,'clips',id+'.json'))),curve);for(const [r,a] of Object.entries(cast))dressVisible(a,c.actors.get(r)?.costume==='everyday'?'everyday':'patrol');return c;},
  pose(c,t){for(const [r,a] of Object.entries(cast)){perform(a,block(c,r,t,footing,still),{speaker:null,mouth:0},t,t,'measured','base');a.group.updateMatrixWorld(true);}applyProps(w,c,t,T,B);frameCamera(cam,c,t,T,B);scene.updateMatrixWorld(true);refreshed=false;},
  gap(r,s,id,v){const b=cast[r].bones,p=b['hand_'+s].getWorldPosition(V()).lerp(b['middle_01_'+s].getWorldPosition(V()),.68);return p.distanceTo(point(id,v));},
  ray(id,v){
   if(!refreshed){for(const a of Object.values(cast))a.mesh.traverse(o=>{if(o.isSkinnedMesh&&o.visible){o.skeleton.update();o.computeBoundingSphere();if(o.boundingBox)o.computeBoundingBox();}});refreshed=true;}
   const goal=scenery.getObjectByName(id),p=point(id,v),uv=p.clone().project(cam),delta=p.clone().sub(cam.position);sight.set(cam.position,delta.clone().normalize());sight.near=cam.near;sight.far=delta.length()+.045;
   const hit=sight.intersectObjects([scenery,...Object.values(cast).map(a=>a.mesh)],true).find(h=>{for(let o=h.object;o;o=o.parent)if(!o.visible)return false;return !h.object.material?.transparent||h.object.material.opacity>.72;});
   let on=false;for(let o=hit?.object;o;o=o.parent)if(o===goal){on=true;break;}
   return [on,+uv.x.toFixed(3),+uv.y.toFixed(3),hit?.object?.name||'none',hit?.object?.material?.name||'none'];}
 };
}
