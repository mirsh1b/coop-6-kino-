import assert from 'node:assert/strict';import fs from 'node:fs'; import path from 'node:path'; import {pathToFileURL} from 'node:url';
const vs=path.resolve('assets/visual'),prefix=pathToFileURL(vs+'/').href;
const T=await import(prefix+'vendor/three.mjs');const {GLTFLoader}=await import(prefix+'vendor/gltf.mjs');const {readClip,block,applyProps,frameCamera}=await import(prefix+'motion.mjs');
const source=fs.readFileSync(path.join(vs,'stage.mjs'),'utf8').replace(/(['"])\.\//g,'$1'+prefix)+'\nexport {curve,footing,still,actorFrom,perform,B,dressVisible};';const {curve,footing,still,actorFrom,perform,B,dressVisible}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
async function clean(name){
 const raw=fs.readFileSync(path.join(vs,name+'.glb'));const old=raw.readUInt32LE(12);const j=JSON.parse(raw.subarray(20,20+old));delete j.images;delete j.textures;delete j.samplers;for(const m of j.materials||[]){for(const k of Object.keys(m))if(k.toLowerCase().includes('texture'))delete m[k];for(const k of Object.keys(m.pbrMetallicRoughness||{}))if(k.toLowerCase().includes('texture'))delete m.pbrMetallicRoughness[k];}
 const s=Buffer.from(JSON.stringify(j)),n=(s.length+3)&~3;const head=Buffer.alloc(20+n,32);raw.copy(head,0,0,20);head.writeUInt32LE(n,12);s.copy(head,20);const tail=raw.subarray(20+old),full=Buffer.concat([head,tail]);full.writeUInt32LE(full.length,8);return (await new GLTFLoader().parseAsync(full.buffer.slice(full.byteOffset,full.byteOffset+full.byteLength),'')).scene;
}
// Use the original posed, opaque GLBs and real lens. Texture bytes alone are stripped for Node.
const cam=new T.PerspectiveCamera(36,16/9,.06,110),ray=new T.Raycaster(),v=()=>new T.Vector3(),inside=(a,g)=>{for(;a;a=a.parent)if(a===g)return true;return false;};
for(const role of ['denis','vera']){
 const scene=new T.Scene(),scenery=await clean('e09_printworks');scenery.add(await clean('e09_print_'+role));scene.add(scenery,cam);const a={};for(const [r,m] of Object.entries({lida:'actor06',denis:'actor01',vera:'actor02'})){a[r]=actorFrom(await clean(m),r,new T.Texture());dressVisible(a[r],r==='lida'?null:'elite');scene.add(a[r].group);}
 const raw=JSON.parse(fs.readFileSync(path.join(vs,'clips','e09_print_'+role+'_01.json'))),c=readClip(raw,curve),w={scenery,actors:a,n:{}},hits=[],contact={r:0,l:0};
 for(const t of [0,.55,1.10,2.1,2.65,3.34,3.55,4.30,5.15,6.16,6.41,7.53,8.03,8.5,9.0,9.5,10]){
  for(const [r,x] of Object.entries(a)){perform(x,block(c,r,t,footing,still),{speaker:'lida',mouth:.27},t,t,'measured','base');x.group.updateMatrixWorld(true);}
  applyProps(w,c,t,T,B);frameCamera(cam,c,t,T,B);scene.updateMatrixWorld(true);
  for(const [side,node,last,ofs] of [['r','p09_headset',3.55,[0,.066,.016]],['l','p09_plan',6.41,[.095,-.011,.006]]])if(t<=last){const palm=a.lida.bones['hand_'+side].getWorldPosition(v()).lerp(a.lida.bones['middle_01_'+side].getWorldPosition(v()),.68),pt=scenery.getObjectByName(node).localToWorld(B(...ofs));contact[side]=Math.max(contact[side],palm.distanceTo(pt));}
  if(t<8.03)continue;for(const x of Object.values(a))x.mesh.traverse(o=>{if(o.isSkinnedMesh&&o.visible){o.skeleton.update();o.computeBoundingSphere();if(o.boundingBox)o.computeBoundingBox();}});
  const goal=scenery.getObjectByName(role==='denis'?'p09_gauge':'p09_paper'),pt=B(...(role==='denis'?[-2.51,-.059,.61]:[.88,.542,.905])),uv=pt.clone().project(cam),delta=pt.clone().sub(cam.position);ray.set(cam.position,delta.clone().normalize());ray.near=cam.near;ray.far=delta.length()+.045;
  const h=ray.intersectObjects([scenery,...Object.values(a).map(x=>x.mesh)],true).find(h=>{for(let o=h.object;o;o=o.parent)if(!o.visible)return false;return !h.object.material?.transparent||h.object.material.opacity>.72});hits.push([t,h?.object.name,inside(h?.object,goal),+uv.x.toFixed(2),+uv.y.toFixed(2)]);
 }
 console.log(role,JSON.stringify({contact,hits}));assert(hits.length>=4&&hits.every(x=>x[2]&&Math.abs(x[3])<.80&&Math.abs(x[4])<.78));assert(contact.r<.020&&contact.l<.020);
}
