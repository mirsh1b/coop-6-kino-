// CPU geometry QC for a narrow R1 route, never a substitute for in-motion two-client A/V signoff.
import fs from 'node:fs'; import path from 'node:path'; import {pathToFileURL} from 'node:url';
const root=process.cwd(),vs=path.resolve('assets/visual'),prefix=pathToFileURL(vs+'/').href;
const T=await import(prefix+'vendor/three.mjs');const {GLTFLoader}=await import(prefix+'vendor/gltf.mjs');const {readClip,block,applyProps,frameCamera,sample}=await import(prefix+'motion.mjs');
const source=fs.readFileSync(path.join(vs,'stage.mjs'),'utf8').replace(/(['"])\.\//g,'$1'+prefix)+'\nexport {curve,footing,still,actorFrom,perform,B,dressVisible};';const {curve,footing,still,actorFrom,perform,B,dressVisible}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
const read=p=>JSON.parse(fs.readFileSync(p)),cache=new Map(),W=o=>o.getWorldPosition(new T.Vector3()),round=v=>Math.round(v*1000)/1000,results=[];
async function geom(name){
 if(cache.has(name))return cache.get(name);const raw=fs.readFileSync(name),n=raw.readUInt32LE(12);const j=JSON.parse(raw.subarray(20,20+n));
 delete j.images;delete j.textures;delete j.samplers;for(const m of j.materials||[])for(const v of [m,m.pbrMetallicRoughness||{}])for(const k of Object.keys(v))if(k.toLowerCase().includes('texture'))delete v[k];
 const s=Buffer.from(JSON.stringify(j)),head=Buffer.alloc(20+((s.length+3)&~3),32);raw.copy(head,0,0,20);head.writeUInt32LE(head.length-20,12);s.copy(head,20);
 const full=Buffer.concat([head,raw.subarray(20+n)]);full.writeUInt32LE(full.length,8);const scene=(await new GLTFLoader().parseAsync(full.buffer.slice(full.byteOffset,full.byteOffset+full.byteLength),'')).scene;cache.set(name,scene);return scene;
}
const catalog=read('art/units/E06.json').shots,brief=process.argv[2]?read(process.argv[2]):null;
const roles=['d','v'],bad=[];for(const [i,s] of roles.entries()){
 const ass=brief?.[s]||catalog['E06.S03.P0'+(i+1)],raw=read(ass.clip),clip=readClip(raw,curve);const scene=new T.Scene(),sc=(await geom(ass.model)).clone(true),d=(await geom(ass.dressing.model)).clone(true);sc.add(d);scene.add(sc);
 const cast={};for(const db of ass.cast){cast[db.role]=actorFrom(await geom(db.model),db.role,null);dressVisible(cast[db.role],'patrol');scene.add(cast[db.role].group);}
 const w={n:{},scenery:sc,actors:cast},cam=new T.PerspectiveCamera(42,16/9,.06,110);scene.add(cam);const cloth=sc.getObjectByName('relief_blue_kerchief'),cart=sc.getObjectByName('shelter_folded_platform');if(!cloth||!cart||!sc.getObjectByName('relief_transfer_seat'))throw Error('missing props');
 const shots=[...new Set([...Array.from({length:109},(_,k)=>k/4),7.4,8.45,8.58,10.05,17.35,18.1,19.5,20.15,23.7,24.75])].sort((a,b)=>a-b);
 const rr={s,states:0,hands:0,worst:{},optics:[],clearance:[],fullContacts:0};const ray=new T.Raycaster();
 const charOf=h=>{for(let obj=h.object;obj;obj=obj.parent){if(!obj.visible)return null;if(obj===cloth)return 'cloth';for(const [r,a] of Object.entries(cast))if(obj===a.group)return r;}return h.object.material?.transparent&&h.object.material.opacity<.73?null:'set';};
 for(const t of shots){
  for(const [r,a] of Object.entries(cast)){const m=block(clip,r,t,footing,still);perform(a,m,{},t,t,'measured',null);a.group.updateMatrixWorld(true);}
  applyProps(w,clip,t,T,B);frameCamera(cam,clip,t,T,B);scene.updateMatrixWorld(true);
  for(const [r,side] of [['anton','l'],['anton','r'],['asya','r'],['timur','l'],['porterb','r']]){
   const k=raw.actors[r].hands[side];if(!k)continue;const q=sample(k.keys,t);if(q[3]<.989)continue;const b=cast[r].bones,p=W(b['hand_'+side]).lerp(W(b['middle_01_'+side]),.68),err=p.distanceTo(B(...q));const id=r+side;if(!rr.worst[id]||rr.worst[id].m<err)rr.worst[id]={m:round(err),at:t};rr.hands++;if(err>.095)bad.push([s,t,id,round(err)]);if(err<.095)rr.fullContacts++;
  }
  if([7.4,8.45].includes(t)){
   const box=W(cart),rrt=sample(raw.actors.anton.root,t);let low=Infinity,closest=Infinity,sampled=0;const tmp=new T.Vector3(),bb=cast.anton.bones;const list=Object.keys(bb).filter(k=>k.match(/pelvis|thigh|hips/));
   cast.anton.mesh.traverse(o=>{if(!o.isSkinnedMesh||!o.visible)return;o.skeleton.update();const g=o.geometry,ps=g.getAttribute('position'),si=g.getAttribute('skinIndex'),sw=g.getAttribute('skinWeight');if(!si||!sw)return;const getters=['getX','getY','getZ','getW'];
    for(let i=0;i<ps.count;i++){if(!getters.some(get=>sw[get](i)>.35&&list.includes(o.skeleton.bones[si[get](i)].name)))continue;o.getVertexPosition(i,tmp).applyMatrix4(o.matrixWorld);
     if(Math.abs(tmp.x-rrt[0])>.21)continue;const dy=-tmp.z+box.z;if(dy<-.275||dy>.20)continue;sampled++;low=Math.min(low,tmp.y);closest=Math.min(closest,Math.abs(tmp.y-.295));}
   });rr.clearance.push({t,sampled,low:round(low),deck:.295,closest:round(closest)});
  }
  if([9.25,10,10.75,11.25,18.1,19.5,20.15,23.7,24.75].includes(t)){
   const who=t<12?'heel':t<21?'cloth':'greeting';
   const goal=who==='cloth'?cloth.localToWorld(new T.Vector3(0,-.091,.016)):W(cast.anton.bones[who==='heel'?'foot_l':'middle_01_r']);
   const uv=goal.clone().project(cam),delta=goal.clone().sub(cam.position);ray.set(cam.position,delta.clone().normalize());ray.near=cam.near;ray.far=delta.length()+.045;
   for(const a of Object.values(cast))a.mesh.traverse(o=>{if(o.isSkinnedMesh&&o.visible){o.skeleton.update();o.computeBoundingSphere();if(o.boundingBox)o.computeBoundingBox();}});
   const hits=ray.intersectObjects([sc,...Object.values(cast).map(a=>a.mesh)],true);let first=null;
   for(const h of hits){const type=charOf(h);if(type){first=[type,h.object.name,h.distance];break;}}
   const intended=who==='cloth'?['cloth','anton','asya']:['anton'];const sight=!!first&&intended.includes(first[0])&&first[2]>delta.length()-(who==='heel'?.17:.12);
   rr.optics.push({t,who,u:round(uv.x),v:round(uv.y),gap:first?round(delta.length()-first[2]):null,hit:first?.slice(0,2),sight});
  }
  rr.states++;
 }results.push(rr);
}
console.log(JSON.stringify({geometry:results,badGrips:bad.length},null,1));
if(!brief&&(bad.length||!results.every(r=>['cloth','greeting'].every(w=>r.optics.some(o=>o.who===w&&o.sight&&Math.abs(o.u)<=.95&&Math.abs(o.v)<=.95)))))process.exitCode=2;
