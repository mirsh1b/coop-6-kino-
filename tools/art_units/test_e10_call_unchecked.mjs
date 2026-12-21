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


const u=read('art/units/E10.json').shots,errs=[],summary=[];
for(const [n,old,tail,prev] of [['03','01','05','13'],['04','02','06','14']]){
 const spec=u['E10.S03.P'+n],r=read(spec.clip),a=read(u['E10.S03.P'+old].clip),b=read(u['E10.S03.P'+tail].clip),p=read(u['E10.S02.P'+prev].clip),c=readClip(r,curve);
 if(r.duration!==13||JSON.stringify(r.camera)===JSON.stringify(a.camera))throw Error('wrong duration or copied camera');
 const same=(x,y)=>Math.abs(x-y)<1e-5;
 const track=(x,y,m,k)=>{if(!x.length||x.length!==y.length||x.slice(1).some((z,i)=>!same(z,y[i+1])))throw Error(m+' '+k)};
 track(r.camera[0],p.camera.at(-1),n,'before lens');track(r.camera.at(-1),b.camera[0],n,'after lens');
 for(const k of Object.keys(r.actors)){
  const here=r.actors[k],prev=p.actors[k],after=b.actors[k],before=a.actors[k];
  track(here.root[0],prev.root.at(-1),n,k+' before root');track(here.root.at(-1),after.root[0],n,k+' after root');
  for(const s of ['l','r']){track(here.feet[s][0],prev.feet[s].at(-1),n,k+s+' before feet');track(here.feet[s].at(-1),after.feet[s][0],n,k+s+' after feet');}
  for(const k of ['neck','spine','drop']){track(here[k][0],before[k][0],n,k+' before pose');track(here[k].at(-1),after[k][0],n,k+' after pose');}
  for(const [s,v] of Object.entries(after.hands||{}))track(here.hands[s].keys.at(-1),v.keys[0],n,k+s+' after hand');
 }
 for(const k of ['call_ledger','call_phone_base','call_phone_receiver','call_phone_coil','call_archive_folder','call_clip','call_wait_chair','call_officer_cap','call_visitor_device'])
  track(r.props[k].transform.at(-1),b.props[k].transform[0],n,k+' shared object');
 const raw=fs.readFileSync(spec.dressing.model),json=raw.subarray(20,20+raw.readUInt32LE(12)).toString();
 if(json.includes('call_archive_still_safe')||json.includes('call_verified_marker'))throw Error('checked graphic leaked into alternate take');
 const sc=(await geom(spec.model)).clone(true),d=(await geom(spec.dressing.model)).clone(true),scene=new T.Scene();sc.add(d);scene.add(sc);
 const cast={};for(const db of spec.cast){cast[db.role]=actorFrom(await geom(db.model),db.role,null);dressVisible(cast[db.role],r.actors[db.role].costume==='everyday'?'everyday':'elite');scene.add(cast[db.role].group);}
 const w={n:{},scenery:sc,actors:cast},cam=new T.PerspectiveCamera(42,16/9,.06,110);scene.add(cam);const ray=new T.Raycaster(),worst={},optics=[],keyTimes=[2.75,3.8,4.35,5.1,5.8,7.8,8.35,9.3,10.25,10.9,11.3],times=[...new Set([...Array.from({length:105},(_,i)=>i/8),...keyTimes])].sort((a,b)=>a-b);
 let count=0;for(const t of times){for(const [r,a] of Object.entries(cast)){const st=block(c,r,t,footing,still);perform(a,st,{},t,t,'measured',null);a.group.updateMatrixWorld(true);
 for(const [side,h] of Object.entries(st.hands)){if(h.values[3]<.989)continue;const b=a.bones;const p=W(b['hand_'+side]).lerp(W(b['middle_01_'+side]),.68),gap=p.distanceTo(B(...h.values));const key=r+side;if(!worst[key]||gap>worst[key].m)worst[key]={m:round(gap),t};if(gap>.095)errs.push([n,t,key,round(gap)]);count++;}}
 applyProps(w,c,t,T,B);frameCamera(cam,c,t,T,B);scene.updateMatrixWorld(true);
 if(!keyTimes.includes(t))continue;
 const target=n==='03'&&t<7?'call_reply_fold':n==='04'&&t>=7.8&&t<10.9?'call_photo_back':n==='04'&&t>=10.9?'call_photo_sleeve':null;
 if(!target)continue;
 const o=sc.getObjectByName(target),points=target==='call_reply_fold'?[[0,.054,.003],[.06,.039,.003],[-.04,.086,.004]]:target==='call_photo_back'?[[0,0,.002],[.035,.035,.002],[-.031,-.018,.002]]:[[.059,-.012,-.0005],[-.065,.024,.004]];
 for(const a of Object.values(cast))a.mesh.traverse(o=>{if(o.isSkinnedMesh&&o.visible){o.skeleton.update();o.computeBoundingSphere();if(o.boundingBox)o.computeBoundingBox();}});
 for(const q of points){const p=o.localToWorld(B(...q)),delta=p.clone().sub(cam.position);const z=p.clone().project(cam);ray.set(cam.position,delta.clone().normalize());ray.near=cam.near;ray.far=delta.length()+.045;
  let hit=null;for(const h of ray.intersectObjects([sc,...Object.values(cast).map(a=>a.mesh)],true)){let v=true,f=false;for(let obj=h.object;obj;obj=obj.parent){if(!obj.visible)v=false;else if(obj===o)f=true;}if(!v||h.object.material?.transparent&&h.object.material.opacity<.73)continue;hit=[f,h.object.name];break;}
  optics.push([t,target,Math.abs(z.x)<.96&&Math.abs(z.y)<.96&&!!hit?.[0],round(z.x),round(z.y),hit?.[1]]);}
 }
 const pass={};for(const [t,k,yes] of optics)if(yes)pass[k]=(pass[k]||0)+1;
 summary.push({n,poses:times.length,hands:count,worst,pass,optics});
}
console.log(JSON.stringify({summary,badGrips:errs.length,errors:errs.slice(0,30)}));
if(process.argv[2]!=='--measure'&&(errs.length||summary.some(q=>!(q.n==='03'?q.pass.call_reply_fold:q.pass.call_photo_back&&q.pass.call_photo_sleeve))))process.exitCode=2;
