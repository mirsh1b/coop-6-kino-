// CPU-only sample of the production skinned cast/IK. No rendering, substituted rigs or story state.
import fs from 'node:fs'; import path from 'node:path'; import {pathToFileURL} from 'node:url';
const [root,clipPath,grantPath,...seats]=process.argv.slice(2);
const vs=path.resolve(root,'assets/visual'),prefix=pathToFileURL(vs+'/').href;
const T=await import(prefix+'vendor/three.mjs');const {GLTFLoader}=await import(prefix+'vendor/gltf.mjs');const {readClip,block,applyProps,frameCamera}=await import(prefix+'motion.mjs');
const source=fs.readFileSync(path.join(vs,'stage.mjs'),'utf8').replace(/(['"])\.\//g,'$1'+prefix)+'\nexport {curve,footing,still,actorFrom,perform};';const {curve,footing,still,actorFrom,perform,attachDressing}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
async function clean(file){
 const raw=fs.readFileSync(path.resolve(root,file)),old=raw.readUInt32LE(12),j=JSON.parse(raw.subarray(20,20+old));delete j.images;delete j.textures;delete j.samplers;for(const m of j.materials||[])for(const v of [m,m.pbrMetallicRoughness||{}])for(const k of Object.keys(v))if(k.toLowerCase().includes('texture'))delete v[k];
 const s=Buffer.from(JSON.stringify(j)),n=(s.length+3)&~3,head=Buffer.alloc(20+n,32);raw.copy(head,0,0,20);head.writeUInt32LE(n,12);s.copy(head,20);const full=Buffer.concat([head,raw.subarray(20+old)]);full.writeUInt32LE(full.length,8);return (await new GLTFLoader().parseAsync(full.buffer.slice(full.byteOffset,full.byteOffset+full.byteLength),'')).scene;
}
const raw=JSON.parse(fs.readFileSync(clipPath)),c=readClip(raw,curve),grant=JSON.parse(fs.readFileSync(grantPath)),models=Object.fromEntries(grant.cast.map(a=>[a.role,a.model])),result={};
const w=b=>b.getWorldPosition(new T.Vector3()),bl=v=>[v.x,-v.z,v.y].map(k=>+k.toFixed(5));
const samples=process.env.M5_TIMES?process.env.M5_TIMES.split(',').map(Number):[c.duration];
const cast={};for(const name of seats)cast[name]=actorFrom(await clean(models[name]),name,new T.Texture());
const optical=process.env.M5_OPTICAL==='1';let scenery,scene,camera,world,sling,web,ray,cloth,ring;const B=(x,y,z)=>new T.Vector3(x,z,-y);
if(optical){scenery=await clean(grant.model);attachDressing(scenery,await clean(grant.dressing.model));scene=new T.Scene();scene.add(scenery);for(const a of Object.values(cast))scene.add(a.group);
 camera=new T.PerspectiveCamera(35,16/9,.05,110);world={scenery,actors:cast,n:{}};ray=new T.Raycaster();sling=scenery.getObjectByName('relief_wet_sling');sling.traverse(o=>{if(o.isMesh&&o.material?.name==='wait_web')web=o;if(o.isMesh&&o.material?.name==='wait_canvas')cloth=o;});ring=scenery.getObjectByName('relief_ripple');if(!web||!cloth||!ring)throw Error('Missing compiled cloth/crease/ripple');result.optical=[];}
const seen=(hit)=>{for(let obj=hit.object;obj;obj=obj.parent)if(!obj.visible||(obj.userData?.stageGrantOnly===true&&!c.props.has(obj.name)))return false;return true;};
function nearest(o,anchor){let best=1e6,pick;const ix=o.geometry.index,visited=new Set();for(let j=0;j<ix.count;j++){const i=ix.getX(j);if(visited.has(i))continue;visited.add(i);const v=o.localToWorld(o.getVertexPosition(i,new T.Vector3())),dist=v.distanceTo(anchor);if(dist<best){best=dist;pick=v;}}return [best,pick];}
function aimPoint(p){const uv=p.clone().project(camera),v=camera.getWorldPosition(new T.Vector3()),d=p.clone().sub(v);ray.set(v,d.clone().normalize());ray.near=camera.near;ray.far=d.length()-.05;
 // scenery occlusion only: a local CPU check, not an actual presentation or audio review.
 const hit=ray.intersectObjects(scenery.children,true).find(seen);return {ndc:[uv.x,uv.y].map(k=>+k.toFixed(3)),occluder:hit?.object?.name||null};}
for(const t of samples){for(const [name,a] of Object.entries(cast)){const m=block(c,name,t,footing,still);perform(a,m,{speaker:null,mouth:0},t,t,'measured','base');a.group.updateWorldMatrix(true,true);const record={t,head:bl(w(a.bones.head))};for(const side of ['l','r']){record['shoulder_'+side]=bl(w(a.bones['upperarm_'+side]));record['palm_'+side]=bl(w(a.bones['hand_'+side]).lerp(w(a.bones['middle_01_'+side]),.68));}(result[name]||=[]).push(record);}
 if(optical){applyProps(world,c,t,T,B);frameCamera(camera,c,t,T,B);camera.updateMatrixWorld(true);scene.updateMatrixWorld(true);
  const a=result.anton.at(-1),helper=result.porterb.at(-1),hand=B(...a.palm_l),s=nearest(web,hand),fh=Object.keys(raw.actors.porterb.hands).find(x=>raw.actors.porterb.hands[x].pad==='palm_locked'),f=nearest(cloth,B(...helper['palm_'+fh])),props=raw.props,rail=B(props.shelter_folded_platform.transform[0][1]+.43,props.shelter_folded_platform.transform[0][2]-.37,.839);
  result.optical.push({t,freePalmWeb:+s[0].toFixed(4),helperPalmHem:+f[0].toFixed(4),heldPalmTarget:+B(...a.palm_r).distanceTo(B(...block(c,'anton',t,footing,still).hands.r.values.slice(0,3))).toFixed(4),cloth:aimPoint(s[1]),farEdge:aimPoint(f[1]),plate:aimPoint(B(raw.props.shelter_folded_platform.transform[0][1]+.37,raw.props.shelter_folded_platform.transform[0][2]+.165,.301)),ripple:aimPoint(ring.getWorldPosition(new T.Vector3())),mark:aimPoint(B(...raw.props.wash_mark.transform[0].slice(1,4)))});}}
console.log(JSON.stringify(result));
