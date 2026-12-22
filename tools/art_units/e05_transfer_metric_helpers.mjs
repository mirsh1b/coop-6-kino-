// Numérical High production material check. Uses shipped GLBs and the exact IK, frame clock and lens code,
// without instantiating or competing with the two-client renderer. No audio or artistic certification.
import fs from 'node:fs'; import path from 'node:path'; import {pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';
export const root=path.resolve(process.argv[2]||'.'),vs=path.join(root,'assets/visual'),prefix=pathToFileURL(vs+'/').href,j=p=>JSON.parse(fs.readFileSync(path.join(root,p),'utf8'));
export const T=await import(prefix+'vendor/three.mjs'),{GLTFLoader}=await import(prefix+'vendor/gltf.mjs'),{readClip,block,applyProps,frameCamera,sample}=await import(prefix+'motion.mjs');
const source=fs.readFileSync(path.join(vs,'stage.mjs'),'utf8').replace(/(['"])\.\//g,'$1'+prefix)+'\nexport {curve,footing,still,actorFrom,perform,dressVisible,B};';
export const {curve,footing,still,actorFrom,perform,dressVisible,B,attachDressing}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
const {applyCourtPage}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
const cache=new Map();
async function model(p){if(!cache.has(p)){let b=fs.readFileSync(path.join(root,p)),n=b.readUInt32LE(12),doc=JSON.parse(b.subarray(20,20+n));
 delete doc.images;delete doc.textures;delete doc.samplers;
 for(const m of doc.materials||[])for(const md of [m,m.pbrMetallicRoughness||{}])for(const k of Object.keys(md))if(k.toLowerCase().includes('texture'))delete md[k];
 const js=Buffer.from(JSON.stringify(doc)),nl=(js.length+3)&~3,h=Buffer.alloc(20+nl,32);b.copy(h,0,0,20);h.writeUInt32LE(nl,12);js.copy(h,20);
 const out=Buffer.concat([h,b.subarray(20+n)]);out.writeUInt32LE(out.length,8);cache.set(p,(await new GLTFLoader().parseAsync(out.buffer.slice(out.byteOffset,out.byteOffset+out.byteLength),'')).scene);}
 return cache.get(p);}
export const world=n=>n.getWorldPosition(new T.Vector3()),bl=v=>[v.x,-v.z,v.y].map(x=>+x.toFixed(3)),round=x=>Math.round(x*1e4)/1e4;
export const palm=(a,s)=>world(a.bones['hand_'+s]).lerp(world(a.bones['middle_01_'+s]),.68);
export async function setup(sid){
 const row=j('art/units/E05.json').shots[sid],sc=(await model(row.model)).clone(true),actors={},scene=new T.Scene(),cam=new T.PerspectiveCamera(42,16/9,.06,110);scene.add(sc,cam);
 const raw=j(row.clip);for(const person of row.cast){actors[person.role]=actorFrom(await model(person.model),person.role,new T.Texture());dressVisible(actors[person.role],raw.actors[person.role]?.costume==='everyday'?'everyday':'trainee');scene.add(actors[person.role].group);}
 if(row.dressing)attachDressing(sc,await model(row.dressing.model));
 const c=readClip(raw,curve),ctx={scenery:sc,actors,n:{}},ray=new T.Raycaster();
 function present(t){for(const [role,a]of Object.entries(actors)){perform(a,block(c,role,t,footing,still),{speaker:null,mouth:0},t,t,'measured','base');a.group.updateMatrixWorld(true);}applyProps(ctx,c,t,T,B);frameCamera(cam,c,t,T,B);if(c.props.get('night_nina_page')?.courtEdge===true)applyCourtPage(actors,ctx.n.night_nina_page.o,t);scene.updateMatrixWorld(true);}
 function visible(obj){for(let o=obj;o;o=o.parent)if(!o.visible||(o.userData?.stageGrantOnly===true&&!c.props.has(o.name)))return false;return true;}
 function hit(f,expect,withActors=false){const vec=f.clone().sub(cam.position);ray.set(cam.position,vec.clone().normalize());ray.near=cam.near;ray.far=vec.length()-.013;
  const arr=[sc,...(withActors?Object.values(actors).map(a=>a.mesh):[])];
  const h=ray.intersectObjects(arr,true).find(h=>{if(!visible(h.object))return false;for(let p=h.object;p;p=p.parent)if(p===expect)return false;
  const m=Array.isArray(h.object.material)?h.object.material[h.face.materialIndex]:h.object.material;return !(m?.transparent&&m.opacity<.65);});return h?.object.name;}
 const obj=n=>{const q=sc.getObjectByName(n);assert(q,'missing measured object '+n);return q;};
 const pt=(n,x=0,y=0,z=0)=>obj(n).localToWorld(B(x,y,z));
 const read=(n,x,y,z,withActors=false)=>{const a=pt(n,x,y,z),uv=a.clone().project(cam);return [round(uv.x),round(uv.y),hit(a,obj(n),withActors)||''];};
 return{row,sc,actors,scene,cam,raw,c,ctx,present,hit,obj,pt,read};
}

