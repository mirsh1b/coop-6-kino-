// CPU geometry QC of the E08 courtyard. Not a substitute for in-motion two-client A/V signoff.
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

const initial=process.argv[2];if(initial){
 const old=fs.readFileSync(initial,'utf8'),now=fs.readFileSync('assets/visual/stage.mjs','utf8');
 const branch=now.match(/ if\(mood==='blackout_court'\)\{[\s\S]*?^ \}\n/m)?.[0];
 if(!branch||now.replace(branch,'')!==old)throw Error('existing location render code changed');
}
const cat=read('art/units/E08.json').shots,errs=[],summary=[],num=k=>Number(k.slice(-2));
for(const [id,g] of Object.entries(cat).filter(([id])=>/^E08\.S01\.P(01|02|03|04|90)$/.test(id))){
 const raw=read(g.clip),s=num(id),c=readClip(raw,curve),span=(s===1||s===2)?0:13,expected=(span?22:13);if(raw.duration!==expected||g.set!=='blackout_court')throw Error('wrong cut');
 const sc=(await geom(g.model)).clone(true),d=(await geom(g.dressing.model)).clone(true);sc.add(d);
 const cast={},scene=new T.Scene();scene.add(sc);for(const q of g.cast){cast[q.role]=actorFrom(await geom(q.model),q.role,null);dressVisible(cast[q.role],raw.actors[q.role].costume==='everyday'?'everyday':'patrol');scene.add(cast[q.role].group);}
 if(!!d.getObjectByName('night_nina_graph')!==[2,4].includes(s)||!!raw.props.night_nina_graph!==[2,4].includes(s))throw Error('cross-view drawing');
 const w={n:{},scenery:sc,actors:cast},cam=new T.PerspectiveCamera(42,16/9,.06,110);scene.add(cam);const ray=new T.Raycaster(),worst={},optics=[],keyTimes=[1,4,5.60,5.75,7.75,8.43,8.60,9.25,10,11,12.25,13,16,17.435,19,21,24,28,31.5,35],times=[...new Set([...Array.from({length:Math.round(expected*4)+1},(_,i)=>i/4),...keyTimes.filter(q=>q>=span&&q<=span+expected).map(t=>t-span)])].sort((a,b)=>a-b);
 let hands=0,floor=[],echo=[],illum=[];for(const t of times){for(const [r,a] of Object.entries(cast)){const st=block(c,r,t,footing,still);perform(a,st,{},t,t+span,'measured',null);a.group.updateMatrixWorld(true);
 for(const [side,h] of Object.entries(st.hands)){if(h.values[3]<.989)continue;const b=a.bones;const p=W(b['hand_'+side]).lerp(W(b['middle_01_'+side]),.68),gap=p.distanceTo(B(...h.values));const key=r+side;if(!worst[key]||gap>worst[key].m)worst[key]={m:round(gap),t:t+span};if(gap>.095)errs.push([id,t+span,key,round(gap)]);hands++;}}
 applyProps(w,c,t,T,B);frameCamera(cam,c,t,T,B);scene.updateMatrixWorld(true);
 const tt=t+span;
 for(const [tag,start,finish] of [['w',5.61,5.75],['e',8.43,8.60]]){const lt=sc.getObjectByName('night_window_'+tag),e=lt?.getObjectByProperty('isLight',true);if(!e)throw Error('no real practical');
 if(tt<start&&!lt.visible||tt>finish&&lt.visible)throw Error('incorrect practical replay');if([start,finish].includes(tt))illum.push({tag,t:tt,on:lt.visible});}
 if(keyTimes.some(k=>Math.abs(k-tt)<.00001)){
 const label= s===1&&tt>=5.6&&tt<=5.75?'night_window_w':s===1&&tt>=7?'night_white_track':s===2&&tt>=8.43&&tt<=8.6?'night_window_e':s===2&&tt>=9?'night_nina_page':s===3&&tt>=16&&tt<=21?'timur':s===4&&tt>=16&&tt<=21?'night_nina_page':s===90&&tt>=16&&tt<=24?'night_gate':null;
 if(label){const o=cast[label]?.group||sc.getObjectByName(label);if(!o)throw Error(label);let goal=label==='night_window_w'?B(-2.28,5.66,3.10):label==='night_window_e'?B(1.86,5.66,3.74):label==='night_white_track'?B(-3.41,3.229,.01):label==='night_gate'?B(4.41,2.50,1.465):label==='timur'?W(cast.timur.bones.head):o.localToWorld(B(0,0,.002));
 const uv=goal.clone().project(cam),delta=goal.clone().sub(cam.position);ray.set(cam.position,delta.clone().normalize());ray.near=cam.near;ray.far=delta.length()+.045;
 for(const a of Object.values(cast))a.mesh.traverse(o=>{if(o.isSkinnedMesh&&o.visible){o.skeleton.update();o.computeBoundingSphere();if(o.boundingBox)o.computeBoundingBox();}});
 let seen=null;for(const h of ray.intersectObjects([sc,...Object.values(cast).map(a=>a.mesh)],true)){let v=true,r=h.object.name;for(let obj=h.object;obj;obj=obj.parent){if(!obj.visible)v=false;else if(obj===o)r=label;else for(const [n,a] of Object.entries(cast))if(obj===a.group)r=n;}if(!v||h.object.material?.transparent&&h.object.material.opacity<.73)continue;seen=[r,round(delta.length()-h.distance)];break;}
 optics.push({label,t:tt,u:round(uv.x),v:round(uv.y),ray:seen});}}
 if(span===0&&[4,5.6,7.75,9.25,11].includes(tt)){
 for(const r of ['adulta','adultb']){const foot=block(c,r,t,footing,still).feet;for(const h of Object.values(foot))floor.push(h.y);}
 const wheel=sc.getObjectByName('night_side_fl');echo.push({t:tt,xy:W(wheel).toArray().map(round)});}
 }
 summary.push({id,hands,states:times.length,worst,optics,lowestFoot:floor.length?Math.min(...floor):null,wheel:echo,illum});
}
const find=(id,rule)=>summary.find(v=>v.id.endsWith(id)).optics.filter(rule).length;
const shot=(id,l)=>find(id,q=>q.label===l&&q.ray?.[0]===l&&Math.max(Math.abs(q.u),Math.abs(q.v))<.96);
const passed={west:shot('P01','night_window_w'),east:shot('P02','night_window_e'),paint:shot('P01','night_white_track'),page:shot('P04','night_nina_page')+shot('P02','night_nina_page'),crew:shot('P03','timur'),gate:shot('P90','night_gate')};
for(const [a,b] of [['01','03'],['02','04']]){
 const last=read(cat['E08.S01.P'+a].clip),first=read(cat['E08.S01.P'+b].clip);
 const delta=(i,j)=>Math.max(...i.slice(1).map((v,k)=>Math.abs(v-j[k+1])));
 if(delta(last.camera.at(-1),first.camera[0])>1e-5)throw Error('camera discontinuity');
 for(const r of Object.keys(last.actors))if(delta(last.actors[r].root.at(-1),first.actors[r].root[0])>1e-5)throw Error('actor discontinuity');
}
console.log(JSON.stringify({summary,badGrips:errs.length,visible:passed,errors:errs.slice(0,12)}));if(errs.length||Object.values(passed).some(x=>x<1))process.exitCode=2;
