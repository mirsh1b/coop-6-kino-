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

const cat=read('art/units/E10.json').shots,errs=[],summary=[],num=k=>Number(k.slice(-2)),prior=process.argv[2];
const total=new Set(['01','02','03','04','05','06']);
for(const [id,g] of Object.entries(cat).filter(([id])=>id.startsWith('E10.S04.P')&&total.has(id.slice(-2)))){
 const raw=read(g.clip),s=num(id),c=readClip(raw,curve),span=(s<=2?0:s<=4?12:30),expected=(s<=2?12:s<=4?18:14.5);if(raw.duration!==expected)throw Error('wrong cut');
 const sc=(await geom(g.model)).clone(true),d=g.dressing?(await geom(g.dressing.model)).clone(true):null;if(d)sc.add(d);
 const cast={},scene=new T.Scene();scene.add(sc);for(const q of g.cast){cast[q.role]=actorFrom(await geom(q.model),q.role,null);dressVisible(cast[q.role],raw.actors[q.role].costume==='everyday'?'everyday':'elite');scene.add(cast[q.role].group);}
 if(g.portraits||raw.props.call_number||raw.props.call_recipient||!g.familyCallCut||(d&&!d.getObjectByName('call_phone_receiver')))throw Error('wrong public object scope');
 if(!d&&!Object.values(raw.actors).every(a=>a.visible?.every(q=>q[1]===0)))throw Error('a family face was made visible');
 const w={n:{},scenery:sc,actors:cast},cam=new T.PerspectiveCamera(42,16/9,.06,110);scene.add(cam);const ray=new T.Raycaster(),worst={},optics=[],keyTimes=[1,3.8,6.3,8.2,9.3,10.5,12,12.45,14.2,16.3,19.36,20.6,22.3,25.4,28.15,30,31.7,33.1,36.3,37.7,40.5,42.1,43.2,44.5],times=[...new Set([...Array.from({length:Math.round(expected*4)+1},(_,i)=>i/4),...keyTimes.filter(q=>q>=span&&q<=span+expected).map(t=>t-span)])].sort((a,b)=>a-b);
 let hands=0,floor=[];for(const t of times){for(const [r,a] of Object.entries(cast)){const st=block(c,r,t,footing,still);perform(a,st,{},t,t+span,'measured',null);a.group.updateMatrixWorld(true);
 for(const [side,h] of Object.entries(st.hands)){if(h.values[3]<.989)continue;const b=a.bones;const p=W(b['hand_'+side]).lerp(W(b['middle_01_'+side]),.68),gap=p.distanceTo(B(...h.values));const key=r+side;if(!worst[key]||gap>worst[key].m)worst[key]={m:round(gap),t:t+span};if(gap>.095)errs.push([id,t+span,key,round(gap)]);hands++;}}
 applyProps(w,c,t,T,B);frameCamera(cam,c,t,T,B);scene.updateMatrixWorld(true);
 const tt=t+span;
 if(keyTimes.some(k=>Math.abs(k-tt)<.00001)){
 const label=s===3||s===4?'home_bridge':'call_phone_receiver';
 if(label){const o=cast[label]?.group||sc.getObjectByName(label);if(!o)throw Error(label);let goal=label==='home_bridge'?o.localToWorld(B(.021,.305,1.017)):o.localToWorld(B(0,.009,.019));
 const uv=goal.clone().project(cam),delta=goal.clone().sub(cam.position);ray.set(cam.position,delta.clone().normalize());ray.near=cam.near;ray.far=delta.length()+.045;
 for(const a of Object.values(cast))a.mesh.traverse(o=>{if(o.isSkinnedMesh&&o.visible){o.skeleton.update();o.computeBoundingSphere();if(o.boundingBox)o.computeBoundingBox();}});
 let seen=null;for(const h of ray.intersectObjects([sc,...Object.values(cast).map(a=>a.mesh)],true)){let v=true,r=h.object.name;for(let obj=h.object;obj;obj=obj.parent){if(!obj.visible)v=false;else if(obj===o)r=label;else for(const [n,a] of Object.entries(cast))if(obj===a.group)r=n;}if(!v||h.object.material?.transparent&&h.object.material.opacity<.73)continue;seen=[r,round(delta.length()-h.distance)];break;}
 optics.push({label,t:tt,u:round(uv.x),v:round(uv.y),ray:seen});}}
 if(d){
 const receiver=sc.getObjectByName('call_phone_receiver'),first=sc.getObjectByName('call_cable_0');
 if(!receiver||!first)throw Error('missing real cable');
 const exposed=(tt>=9.05&&tt<=43.36);
 if(exposed&&!first.visible)throw Error('broken cable after lift');
 if(first.visible){
  const tail=sc.getObjectByName('call_cable_15');const end=tail.localToWorld(new T.Vector3(0,tail.geometry?.boundingBox?.max.y||1,0));const expect=receiver.localToWorld(B(.108,.004,-.019));
  let seam=0;
  for(let i=0;i<15;i++){const u=sc.getObjectByName('call_cable_'+i),v=sc.getObjectByName('call_cable_'+(i+1));seam=Math.max(seam,u.localToWorld(new T.Vector3(0,1,0)).distanceTo(W(v)));}
  floor.push({t:tt,tailToReceiver:round(end.distanceTo(expect)),seam:round(seam)});
 }
}
 }
 summary.push({id,hands,states:times.length,worst,optics,seat:floor});
}
const find=(id,rule)=>summary.find(v=>v.id.endsWith(id)).optics.filter(rule).length;
const shot=(id,l)=>find(id,q=>q.label===l&&q.ray?.[0]===l&&Math.max(Math.abs(q.u),Math.abs(q.v))<.96);
const passed={liftD:shot('P01','call_phone_receiver'),liftV:shot('P02','call_phone_receiver'),bridgeD:shot('P03','home_bridge'),bridgeV:shot('P04','home_bridge'),returnD:shot('P05','call_phone_receiver'),returnV:shot('P06','call_phone_receiver')};
const delta=(i,j)=>Math.max(...i.slice(1).map((v,k)=>Math.abs(v-j[k+1])));
for(const [a,b] of [['05','01'],['06','02']]){
 const last=read(cat['E10.S03.P'+a].clip),first=read(cat['E10.S04.P'+b].clip);
 if(delta(last.camera.at(-1),first.camera[0])>1e-5)throw Error('previous scene camera discontinuity');
 for(const r of Object.keys(last.actors))if(first.actors[r]&&delta(last.actors[r].root.at(-1),first.actors[r].root[0])>1e-5)throw Error('previous scene actor discontinuity');
}
console.log(JSON.stringify({summary,badGrips:errs.length,visible:passed,errors:errs.slice(0,12)}));if(errs.length||Object.values(passed).some(x=>x<1)||summary.some(s=>s.seat.some(q=>q.tailToReceiver>.025||q.seam>.021)))process.exitCode=2;
