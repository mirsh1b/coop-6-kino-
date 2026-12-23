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

const cat=read('art/units/E09.json').shots,errs=[],summary=[],num=k=>Number(k.slice(-2)),iv=process.argv.includes('--iv'),prior=process.argv.slice(2).find(a=>a!=='--iv');
const pair={3:2,4:1,7:6,8:5,11:10,12:9};
const total=new Set(iv?['03','04','07','08','11','12']:['01','02','05','06','09','10']);
for(const [id,g] of Object.entries(cat).filter(([id])=>id.startsWith('E09.S03.P')&&total.has(id.slice(-2)))){
 const raw=read(g.clip),s=iv?pair[num(id)]:num(id),c=readClip(raw,curve),span=(s<=2?0:s<=6?18:38),expected=(s<=2?18:s<=6?20:12);if(raw.duration!==expected||g.set!=='print_canopy')throw Error('wrong cut');
 const sc=(await geom(g.model)).clone(true),d=(await geom(g.dressing.model)).clone(true);sc.add(d);
 const cast={},scene=new T.Scene();scene.add(sc);for(const q of g.cast){cast[q.role]=actorFrom(await geom(q.model),q.role,null);dressVisible(cast[q.role],raw.actors[q.role].costume==='everyday'?'everyday':'elite');scene.add(cast[q.role].group);}
 const secret=s%2===1?'p09_inner_ack':'p09_outside_sheet',cannot=s%2===1?'p09_outside_sheet':'p09_inner_ack';
 if(!d.getObjectByName(secret)||d.getObjectByName(cannot)||raw.props[cannot]||s%2===1&&g.portraits)throw Error('cross-view document');
 const w={n:{},scenery:sc,actors:cast},cam=new T.PerspectiveCamera(42,16/9,.06,110);scene.add(cam);const ray=new T.Raycaster(),worst={},optics=[],keyTimes=[1.25,2.50,3.5,4.75,7.25,9.25,13,16,18.6,20.45,25.9,29.3,31,34.8,37.9,39.75,40.5,41.5,43.25,45,46.6,47.7,49.5],times=[...new Set([...Array.from({length:Math.round(expected*4)+1},(_,i)=>i/4),...keyTimes.filter(q=>q>=span&&q<=span+expected).map(t=>t-span)])].sort((a,b)=>a-b);
 let hands=0,floor=[];for(const t of times){for(const [r,a] of Object.entries(cast)){const st=block(c,r,t,footing,still);perform(a,st,{},t,t+span,'measured',null);a.group.updateMatrixWorld(true);
 for(const [side,h] of Object.entries(st.hands)){if(h.values[3]<.989)continue;const b=a.bones;const p=W(b['hand_'+side]).lerp(W(b['middle_01_'+side]),.68),gap=p.distanceTo(B(...h.values));const key=r+side;if(!worst[key]||gap>worst[key].m)worst[key]={m:round(gap),t:t+span};if(gap>.095)errs.push([id,t+span,key,round(gap)]);hands++;}}
 applyProps(w,c,t,T,B);frameCamera(cam,c,t,T,B);scene.updateMatrixWorld(true);
 const tt=t+span;
 if(keyTimes.some(k=>Math.abs(k-tt)<.00001)){
 const label= s===1&&tt<5?'p09_inner_ack':s===1&&tt>=7?'older':s===2&&tt<5?'p09_outside_sheet':s===2&&tt<10?'p09_mark_wall':s===5?'p09_inside_book':s===6&&tt<26?(iv?'adulta':'marina'):s===6?'p09_outside_sheet':s===9?'older':s===10&&tt>=41.5&&tt<=46.1?'p09_timestamp_card':s===10?'p09_loose_mark':null;
 if(label){const o=cast[label]?.group||sc.getObjectByName(label);if(!o)throw Error(label);let goal=label==='p09_mark_wall'?B(4.202,-1.130,.962):label==='p09_loose_mark'?o.localToWorld(B(-.018,0,.033)):cast[label]?W(cast[label].bones.head):o.localToWorld(B(0,0,label==='p09_inner_ack'?.014:.006));
 const uv=goal.clone().project(cam),delta=goal.clone().sub(cam.position);ray.set(cam.position,delta.clone().normalize());ray.near=cam.near;ray.far=delta.length()+.045;
 for(const a of Object.values(cast))a.mesh.traverse(o=>{if(o.isSkinnedMesh&&o.visible){o.skeleton.update();o.computeBoundingSphere();if(o.boundingBox)o.computeBoundingBox();}});
 let seen=null;for(const h of ray.intersectObjects([sc,...Object.values(cast).map(a=>a.mesh)],true)){let v=true,r=h.object.name;for(let obj=h.object;obj;obj=obj.parent){if(!obj.visible)v=false;else if(obj===o)r=label;else for(const [n,a] of Object.entries(cast))if(obj===a.group)r=n;}if(!v||h.object.material?.transparent&&h.object.material.opacity<.73)continue;seen=[r,round(delta.length()-h.distance)];break;}
 optics.push({label,t:tt,u:round(uv.x),v:round(uv.y),ray:seen});}}
 if(s%2===1&&[9.25,13,25.9,43.25].includes(tt)){
 const deck=.421,temp=new T.Vector3(),a=cast.older;let closest=Infinity,minY=Infinity,covered=0;const bq={};
 a.mesh.traverse(o=>{if(!o.isSkinnedMesh||!o.visible)return;o.skeleton.update();const geom=o.geometry,p=geom.getAttribute('position'),ix=geom.getAttribute('skinIndex'),wi=geom.getAttribute('skinWeight');if(!p||!ix||!wi)return;
 for(let i=0;i<p.count;i++){
 if(!['getX','getY','getZ','getW'].some(g=>wi[g](i)>.35&&/pelvis|thigh|hips/.test(o.skeleton.bones[ix[g](i)].name)))continue;o.getVertexPosition(i,temp).applyMatrix4(o.matrixWorld);
 const cell=Math.floor((-temp.z+2.65)*10);if(Math.abs(temp.x-3.83)<.185)bq[cell]=Math.min(bq[cell]??Infinity,round(temp.y));if(Math.abs(temp.x-3.83)>.174||Math.abs(-temp.z+2.30)>.080)continue;covered++;closest=Math.min(closest,Math.abs(temp.y-deck));minY=Math.min(minY,temp.y);
 }});
 floor.push({t:tt,deck,covered,absGap:round(closest),z:round(minY),samples:bq});
 }
 }
 summary.push({id:'E09.S03.P'+String(s).padStart(2,'0'),stagedId:id,hands,states:times.length,worst,optics,seat:floor});
}
const find=(id,rule)=>summary.find(v=>v.id.endsWith(id)).optics.filter(rule).length;
const shot=(id,l)=>find(id,q=>q.label===l&&q.ray?.[0]===l&&Math.max(Math.abs(q.u),Math.abs(q.v))<.96);
const passed={receiver:shot('P01','p09_inner_ack'),list:shot('P02','p09_outside_sheet'),maker:shot('P01','older')+shot('P09','older'),book:shot('P05','p09_inside_book'),radioListener:shot('P06',iv?'adulta':'marina'),card:shot('P10','p09_timestamp_card'),mark:shot('P10','p09_loose_mark')};
const delta=(i,j)=>Math.max(...i.slice(1).map((v,k)=>Math.abs(v-j[k+1])));
for(const [a,b] of (iv?[['03','07'],['04','08'],['07','11'],['08','12']]:[['01','05'],['02','06'],['05','09'],['06','10']])){
 const last=read(cat['E09.S03.P'+a].clip),first=read(cat['E09.S03.P'+b].clip);
 if(delta(last.camera.at(-1),first.camera[0])>1e-5)throw Error('camera discontinuity');
 for(const r of Object.keys(last.actors))if(delta(last.actors[r].root.at(-1),first.actors[r].root[0])>1e-5)throw Error('actor discontinuity');
}
if(iv){
 // The rerouted spectator must be uncovered in every designated speaking
 // beat, not merely one lucky instant between people on the other station.
 if(passed.radioListener!==3)throw Error('reversed spectator obscured: '+passed.radioListener+'/3');
 // S02V reverses station assignments, not bodies. Compare the exact reference
 // exit and the new cut, and also the real previous IV cut when it exists.
 for(const [prev,current,normal] of [['05','03','06'],['06','04','05']]){
  const n=read(cat['E09.S02D.P'+normal].clip),x=read(cat['E09.S03.P'+current].clip);
  const check=(last,swapped)=>{
   if(delta(last.camera.at(-1),x.camera[0])>1e-5)throw Error('reversed camera cut '+current);
   for(const [name,a] of Object.entries(last.actors)){
    const r=swapped&&name==='vera'?'denis':swapped&&name==='denis'?'vera':name;
    if(delta(a.root.at(-1),x.actors[r].root[0])>1e-5)throw Error('reversed actor cut '+current+':'+r);
   }
  };
  check(n,true); const v=cat['E09.S02V.P'+prev];if(v)check(read(v.clip),false);
 }
}
if(prior&&!iv)for(const [a,b] of [['05','01'],['06','02']]){
 const last=read(path.join(prior,'assets/visual/clips/ce09s02dp'+a+'.json')),first=read(cat['E09.S03.P'+b].clip);
 if(delta(last.camera.at(-1),first.camera[0])>1e-5)throw Error('previous scene camera discontinuity');
 for(const r of Object.keys(last.actors))if(delta(last.actors[r].root.at(-1),first.actors[r].root[0])>1e-5)throw Error('previous scene actor discontinuity');
}
console.log(JSON.stringify({summary,badGrips:errs.length,visible:passed,errors:errs.slice(0,12)}));if(errs.length||Object.values(passed).some(x=>x<1))process.exitCode=2;
