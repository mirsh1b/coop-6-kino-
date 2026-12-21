// CPU projection of the two shipping lenses and actual posed GLB hands. Not an A/V acceptance.
import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';import {pathToFileURL} from 'node:url';
const root=path.resolve(process.argv[2]||'.'),vs=path.resolve(root,'assets/visual'),prefix=pathToFileURL(vs+'/').href,T=await import(prefix+'vendor/three.mjs'),{GLTFLoader}=await import(prefix+'vendor/gltf.mjs'),{readClip,block,applyProps,frameCamera}=await import(prefix+'motion.mjs');
const source=fs.readFileSync(path.join(vs,'stage.mjs'),'utf8').replace(/(['"])\.\//g,'$1'+prefix)+'\nexport {curve,footing,still,actorFrom,perform};';const {curve,footing,still,actorFrom,perform,attachDressing}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
async function clean(file){
 const raw=fs.readFileSync(path.join(root,file)),old=raw.readUInt32LE(12),j=JSON.parse(raw.subarray(20,20+old));delete j.images;delete j.textures;delete j.samplers;for(const m of j.materials||[])for(const v of [m,m.pbrMetallicRoughness||{}])for(const k of Object.keys(v))if(k.toLowerCase().includes('texture'))delete v[k];
 const s=Buffer.from(JSON.stringify(j)),n=(s.length+3)&~3,head=Buffer.alloc(20+n,32);raw.copy(head,0,0,20);head.writeUInt32LE(n,12);s.copy(head,20);const full=Buffer.concat([head,raw.subarray(20+old)]);full.writeUInt32LE(full.length,8);return (await new GLTFLoader().parseAsync(full.buffer.slice(full.byteOffset,full.byteOffset+full.byteLength),'')).scene;
}
const catalog=JSON.parse(fs.readFileSync(path.join(root,'art/units/E06.json'))).shots;
const B=(x,y,z)=>new T.Vector3(x,z,-y),w=b=>b.getWorldPosition(new T.Vector3());
for(const [i,tag] of [...'dv'].entries()){
 const g=catalog['E06.S02.P0'+(7+i)],names=Object.fromEntries(g.cast.map(a=>[a.role,a.model]));
 const scenery=await clean(g.model);attachDressing(scenery,await clean(g.dressing.model));const cast={anton:actorFrom(await clean(names.anton),'anton',new T.Texture())},an=cast.anton;
 const world={scenery,actors:cast,n:{}},scene=new T.Scene();scene.add(scenery,an.group);const camera=new T.PerspectiveCamera(35,16/9,.05,110),ray=new T.Raycaster();
 const inside={relief_worn_chock:0,relief_sleeve_dab:0};
 const clip=readClip(JSON.parse(fs.readFileSync(path.join(root,g.performances.B2.clip))),curve);
 for(const t of [5.4,6.6,8.2,9.7,10.75,12.3,14,16.4,19.5,22]){
  perform(an,block(clip,'anton',t,footing,still),{speaker:null,mouth:0},t,t,'measured','base');an.group.updateWorldMatrix(true,true);applyProps(world,clip,t,T,B);frameCamera(camera,clip,t,T,B);scene.updateMatrixWorld(true);camera.updateMatrixWorld(true);
  const target=t<11?'relief_worn_chock':'relief_sleeve_dab',obj=scenery.getObjectByName(target),p=new T.Box3().setFromObject(obj).getCenter(new T.Vector3()),uv=p.clone().project(camera),eye=w(camera),dir=p.clone().sub(eye);ray.set(eye,dir.clone().normalize());ray.near=.04;ray.far=dir.length()-.05;
  const seen=ray.intersectObjects(scenery.children,true).find(hit=>{for(let node=hit.object;node;node=node.parent)if(!node.visible||(node.userData?.stageGrantOnly===true&&!clip.props.has(node.name)))return false;return true;});
  if(!seen && Math.abs(uv.x)<.85 && Math.abs(uv.y)<.85)inside[target]++;
  let palm=w(an.bones.hand_r).lerp(w(an.bones.middle_01_r),.68),gap=palm.distanceTo(B(.87,3.02,.855));
  if(t>=10)assert(gap<.090,'right palm no longer holds the stationary handle: '+gap);
  if(process.env.P52_OPTICS)console.log(tag,t,target,[uv.x,uv.y].map(v=>+v.toFixed(2)),seen?.object?.name||'clear',gap.toFixed(3));
 }
 for(const [key,n] of Object.entries(inside))assert(n>=2,tag+': no unobstructed view of '+key);
}
