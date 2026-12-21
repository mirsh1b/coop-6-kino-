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

const cat=read('art/units/E06.json').shots,errs=[],summary=[],num=k=>Number(k.slice(-2));
for(const [id,g] of Object.entries(cat).filter(([id])=>/^E06\.S03\.P(07|08|09|10|90)$/.test(id))){
 const raw=read(g.clip),s=num(id),c=readClip(raw,curve),span=(s===9||s===10)?15:0,expected=(s===90?26:s===7||s===8?15:11);if(raw.duration!==expected||raw.actors.anton)throw Error('wrong cut or unguarded survivor');
 const sc=(await geom(g.model)).clone(true),d=(await geom(g.dressing.model)).clone(true);sc.add(d);
 const cast={},scene=new T.Scene();scene.add(sc);for(const q of g.cast){cast[q.role]=actorFrom(await geom(q.model),q.role,null);dressVisible(cast[q.role],'patrol');scene.add(cast[q.role].group);}
 const privateBook=d.getObjectByName('relief_markbook');if(!!privateBook!==[7,9].includes(s)||!!raw.props.relief_markbook!==[7,9].includes(s)||g.cast.some(q=>q.role==='asya'&&q.when?.eq?.[0]!=='state.asya'))throw Error('wrong projection');
 const w={n:{},scenery:sc,actors:cast},cam=new T.PerspectiveCamera(42,16/9,.06,110);scene.add(cam);const ray=new T.Raycaster(),worst={},optics=[],keyTimes=[4,5.75,7,9.25,12.5,13.50,16.75,19,21.5,23,24.75,26],times=Array.from({length:Math.round(expected*4)+1},(_,i)=>i/4);
 let hands=0;for(const t of times){for(const [r,a] of Object.entries(cast)){const st=block(c,r,t,footing,still);perform(a,st,{},t,t+span,'measured',null);a.group.updateMatrixWorld(true);
 for(const [side,h] of Object.entries(st.hands)){if(h.values[3]<.989)continue;const b=a.bones;const p=W(b['hand_'+side]).lerp(W(b['middle_01_'+side]),.68),gap=p.distanceTo(B(...h.values));const key=r+side;if(!worst[key]||gap>worst[key].m)worst[key]={m:round(gap),t:t+span};if(gap>.095)errs.push([id,t+span,key,round(gap)]);hands++;}}
 applyProps(w,c,t,T,B);frameCamera(cam,c,t,T,B);scene.updateMatrixWorld(true);
 if(keyTimes.includes(t+span)){
 const label= s===8&&t<=15?(t<6||t>12?'shelter_folded_platform':'wool_bundle_a'):s===7&&t<=7?'relief_markbook':s===9&&t>4?'handoff_surface':(s===10&&t>3?'handoff_dolly':s===90&&t>=9&&t<=14?'relief_team_throw':null);
 if(label){const o=sc.getObjectByName(label);if(!o)throw Error(label);let goal=label==='handoff_surface'?B(-1.68,4.59,.02):label==='shelter_folded_platform'?o.localToWorld(B(.10,-.04,.298)):label==='wool_bundle_a'?o.localToWorld(B(0,0,.088)):label==='handoff_dolly'?o.localToWorld(B(.12,.285,1.04)):o.localToWorld(B(0,0,.002));
 const uv=goal.clone().project(cam),delta=goal.clone().sub(cam.position);ray.set(cam.position,delta.clone().normalize());ray.near=cam.near;ray.far=delta.length()+.045;
 for(const a of Object.values(cast))a.mesh.traverse(o=>{if(o.isSkinnedMesh&&o.visible){o.skeleton.update();o.computeBoundingSphere();if(o.boundingBox)o.computeBoundingBox();}});
 let seen=null;for(const h of ray.intersectObjects([sc,...Object.values(cast).map(a=>a.mesh)],true)){let v=true,r=h.object.name;for(let obj=h.object;obj;obj=obj.parent){if(!obj.visible)v=false;else if(obj===o)r=label;else for(const [n,a] of Object.entries(cast))if(obj===a.group)r=n;}if(!v||h.object.material?.transparent&&h.object.material.opacity<.73)continue;seen=[r,round(delta.length()-h.distance)];break;}
 optics.push({label,t:t+span,u:round(uv.x),v:round(uv.y),ray:seen});}}
 }
 summary.push({id,hands,states:times.length,worst,optics});
}
const cuts=Object.fromEntries(summary.map(row=>[row.id,row]));const check=(n,tag)=>cuts['E06.S03.P'+n].optics.filter(q=>q.label===tag&&q.ray?.[0]===tag&&Math.max(Math.abs(q.u),Math.abs(q.v))<.96).length;
const visible={notebook:check('07','relief_markbook'),edge:check('09','handoff_surface'),wait:check('10','handoff_dolly'),blanket:check('90','relief_team_throw'),east:check('08','shelter_folded_platform'),west:check('08','wool_bundle_a')};
const last=(id,path)=>{let o=read(cat['E06.S03.P'+id].clip);for(const k of path)o=o[k];return o.at(-1).slice(1);};
const endpoint=last('09',['props','handoff_dolly','transform']).slice(0,3);if(endpoint.some((x,i)=>Math.abs(x-[-2.10,4.90,0][i])>.0001))throw Error('next cart discontinuity');
console.log(JSON.stringify({summary,badGrips:errs.length,visible,endCart:endpoint,errors:errs.slice(0,12)}));if(errs.length||Object.values(visible).some(x=>x<1))process.exitCode=2;
