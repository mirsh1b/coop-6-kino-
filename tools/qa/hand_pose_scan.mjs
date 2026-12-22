// Offline candidate finder, not a viewing, medical range, or proof of a defect.
// node tools/qa/hand_pose_scan.mjs <inputs.json> <output.json> [--step=2] [--scene=E10.S07] [--recipe=b]
import {createHash} from 'node:crypto';import fs from 'node:fs';import path from 'node:path';import {pathToFileURL,fileURLToPath} from 'node:url';
const args=process.argv.slice(2);
const option=k=>args.find(a=>a.startsWith('--'+k+'='))?.split('=')[1];
const root=path.resolve(option('root')||fileURLToPath(new URL('../../',import.meta.url))),prefix=pathToFileURL(root+'/assets/visual/').href;
if(args.length<2)throw Error('Usage: hand_pose_scan.mjs <inputs> <output> [--step=2] [--scene=E01.S01]');
const frequency=Number(option('step')||2);if(!(frequency>0))throw Error('step must be positive seconds');
const full=JSON.parse(fs.readFileSync(args[0])),T=await import(prefix+'vendor/three.mjs'),{GLTFLoader}=await import(prefix+'vendor/gltf.mjs');
const {block,readClip,trackTime,applyProps,frameCamera}=await import(prefix+'motion.mjs');
const stage=fs.readFileSync(path.join(root,'assets/visual/stage.mjs'),'utf8'),post=stage.includes('function refineReturnSheet(');
const code=stage.replace(/(['"])\.\//g,'$1'+prefix)+'\nexport {actorFrom,perform,motion,cameraFor,curve,footing,still,dressVisible,B'+(post?',refineReturnSheet':'')+'};';
const {actorFrom,perform,motion,cameraFor,curve,footing,still,dressVisible,B,attachDressing,refineReturnSheet}=await import('data:text/javascript;base64,'+Buffer.from(code).toString('base64'));
const fingerprints={};const fingerprint=(p,b)=>(fingerprints[p]??=createHash('sha256').update(b).digest('hex'));fingerprint('assets/visual/stage.mjs',stage);fingerprint('assets/visual/motion.mjs',fs.readFileSync(path.join(root,'assets/visual/motion.mjs')));
const read=p=>{if(typeof p!=='string'||!p.startsWith('assets/visual/')||p.includes('..'))throw Error('unexpected asset');const b=fs.readFileSync(path.join(root,p));fingerprint(p,b);return b;};
const models=new Map(),clips=new Map(),bodies=new Map(),props=new Map();
async function model(p){if(!models.has(p)){let a=read(p),n=a.readUInt32LE(12),doc=JSON.parse(a.subarray(20,20+n));
 delete doc.images;delete doc.textures;delete doc.samplers;for(const m of doc.materials||[])for(const field of [m,m.pbrMetallicRoughness||{}])for(const k of Object.keys(field))if(k.toLowerCase().includes('texture'))delete field[k];
 const j=Buffer.from(JSON.stringify(doc)),nl=(j.length+3)&~3,h=Buffer.alloc(20+nl,32);a.copy(h,0,0,20);h.writeUInt32LE(nl,12);j.copy(h,20);
 const o=Buffer.concat([h,a.subarray(20+n)]);o.writeUInt32LE(o.length,8);models.set(p,(await new GLTFLoader().parseAsync(o.buffer.slice(o.byteOffset,o.byteOffset+o.byteLength),'')).scene);}return models.get(p);}
const V=()=>new T.Vector3(),world=o=>o.getWorldPosition(V()),pos=(a,n)=>world(a.bones[n]),round=x=>Math.round(x*100)/100;
const DEG=180/Math.PI,angle=(a,b,c)=>a.clone().sub(b).negate().angleTo(c.clone().sub(b))*DEG;
const seg=(p,a,b)=>{let l=b.clone().sub(a);return p.distanceTo(a.clone().addScaledVector(l,T.MathUtils.clamp(p.clone().sub(a).dot(l)/(l.lengthSq()||1),0,1)));};
const geomCache=new WeakMap();function skinSites(m){
 if(geomCache.has(m.geometry))return geomCache.get(m.geometry);
 const a=m.geometry.attributes,sites={};if(!a.skinWeight)return {};
 for(let i=0;i<a.position.count;i++){let max=0,k='';for(let j=0;j<4;j++){let w=a.skinWeight.getComponent(i,j);if(w>max){max=w;k=m.skeleton.bones[a.skinIndex.getComponent(i,j)].name;}}
 if(max<.70||!/^((index|thumb|middle|pinky)_03|hand)_[lr]$/.test(k))continue;
 const pt=V().fromBufferAttribute(a.position,i),v=sites[k]||=([]);v.push([i,pt]);}
 // A deterministic distal surface probe and opposing extrema along two bind-space axes.
 const list=[];for(const [k,v]of Object.entries(sites)){let center=V();for(const [,p]of v)center.add(p);center.multiplyScalar(1/v.length);
 const chosen=new Set([v.reduce((m,p)=>p[1].distanceToSquared(center)>m[1].distanceToSquared(center)?p:m)[0]]);
 for(const axis of ['x','z'])for(const sign of [-1,1])chosen.add(v.reduce((m,p)=>sign*p[1][axis]>sign*m[1][axis]?p:m)[0]);
 for(const index of chosen)list.push({index,k});}geomCache.set(m.geometry,list);return list;}
async function actor(c){const key=c.role+'|'+c.modelUrl;
 if(!bodies.has(key)){const a=actorFrom(await model(c.modelUrl),c.role,null);a.probeMeshes=[];a.face=null;
 a.mesh.traverse(o=>{if(!o.isSkinnedMesh)return;if(/_face$/i.test(o.name))a.face=o;const points=skinSites(o);if(points.length)a.probeMeshes.push([o,points]);});bodies.set(key,a);}
 return bodies.get(key);}
function clip(p){if(p&&!clips.has(p))clips.set(p,readClip(JSON.parse(read(p)),curve));return clips.get(p);}
function visibleMesh(o){for(;o;o=o.parent)if(!o.visible)return false;return true;}
function ndc(p,cam){if(!cam)return null;const t=p.clone().project(cam);return [round(t.x),round(t.y),t.z>=-1&&t.z<=1&&Math.abs(t.x)<=1&&Math.abs(t.y)<=1];}
function landmarks(a){const b=a.bones,o={};for(const k of ['head','neck_01','spine_03','spine_01','pelvis','upperarm_l','upperarm_r','lowerarm_l','lowerarm_r','hand_l','hand_r'])if(b[k])o[k]=pos(a,k);
 o.scale=a.height/1.76;o.lateral=o.upperarm_l.clone().sub(o.upperarm_r).normalize();o.spine=o.neck_01.clone().sub(o.spine_01).normalize();o.forward=o.lateral.clone().cross(o.spine).normalize();
 o.center=o.head.clone().addScaledVector(o.spine,.062*o.scale);return o;}
function skinHand(a,side){let pts=[];for(const [m,marks]of a.probeMeshes)if(visibleMesh(m))for(const {index,k}of marks)if(k.endsWith('_'+side))pts.push([k,m.getVertexPosition(index,V()).applyMatrix4(m.matrixWorld)]);return pts;}
// Actual current deformed visible face shell. A lateral ray must enter and leave the
// *same skin* on BOTH sides of the probe, otherwise a surface touch is inconclusive.
// Open seams, hair, hats, frustum/occlusion and soft-tissue thickness limit this screen.
function faceDepth(o,pt){if(!o.a.face||!visibleMesh(o.a.face))return null;
 const f=o.a.face,dir=o.lateral;if(!o.tris){let g=f.geometry,idx=g.index,pts=[];for(let i=0;i<g.attributes.position.count;i++)pts.push(f.getVertexPosition(i,V()).applyMatrix4(f.matrixWorld));let tris=[];
 for(let i=0,n=idx?.count||pts.length;i+2<n;i+=3){let x=pts[idx?idx.getX(i):i],y=pts[idx?idx.getX(i+1):i+1],z=pts[idx?idx.getX(i+2):i+2];
 if(x.distanceToSquared(o.center)>.12&&y.distanceToSquared(o.center)>.12&&z.distanceToSquared(o.center)>.12)continue;tris.push([x,y,z]);}o.tris=tris;}
 const ray=new T.Ray(pt,dir),rev=new T.Ray(pt,dir.clone().negate()),hits=[[],[]],tmp=V();
 for(const tri of o.tris)for(const [i,r]of [[0,ray],[1,rev]])if(r.intersectTriangle(...tri,false,tmp))hits[i].push(tmp.distanceTo(pt));
 for(const distances of hits){distances.sort((a,b)=>a-b);for(let i=distances.length-1;i>0;i--)if(distances[i]-distances[i-1]<.0001)distances.splice(i,1);}
 return hits.every(h=>(h.length&1)===1)?Math.min(hits[0][0],hits[1][0]):null;}
function examine(a,o,s,others,cam,record){
 const S='_'+s,b=a.bones,p=k=>pos(a,k+S),sh=o['upperarm'+S],el=o['lowerarm'+S],wr=o['hand'+S],mid=p('middle_01'),palm=wr.clone().lerp(mid,.68),side=s==='l'?1:-1;
 const elbow=angle(sh,el,wr),wrist=angle(el,wr,mid),upper=el.clone().sub(sh).normalize(),raise=upper.angleTo(o.spine.clone().negate())*DEG;
 const line=wr.clone().sub(sh).normalize(),pole=el.clone().sub(sh);pole.addScaledVector(line,-pole.dot(line));const poleSide=side*pole.dot(o.lateral)*1000;
 const where=ndc(palm,cam),metric=(kind,val,limit,extra={})=>record(a.role,s,kind,val,val>limit,where,extra);
 metric('shoulderElevationDeg',raise,112);metric('elbowFlexDeg',elbow,149);metric('wristDeflectionDeg',wrist,82);
 metric('elbowMedialPoleMm',-poleSide,105,{shoulderElevationDeg:round(raise)}); // crossing is not automatically unnatural
 for(const f of ['thumb','index','middle','ring','pinky'])if(b[f+'_03'+S])metric(f+'FlexDeg',angle(p(f+'_01'),p(f+'_02'),p(f+'_03')),f==='thumb'?100:116);
 let skin;for(const q of others){
 const t=q.scale,broad=Math.min(seg(q.center,el,wr),q.center.distanceTo(palm),q.center.distanceTo(mid));
 if(broad<.245*t){skin??=skinHand(a,s);let best=0,site='',point=null;for(const [k,pt]of skin){if(pt.distanceTo(q.center)>.148*t)continue;const d=faceDepth(q,pt);if(d!==null&&d*1000>best){best=d*1000;site=k;point=pt;}}
 if(best>0)record(a.role,s,(q.a===a?'own':'other')+'FaceSkinMm',best,best>9,ndc(point,cam),{target:q.a.role,site});}
 // The shoulder and chest are centreline proxies, NOT a skinned collision test.
 const clav=seg(palm,q.upperarm_l,q.upperarm_r),chest=seg(palm,q.spine_03,q.spine_01);
 if(clav<.070*t)record(a.role,s,(q.a===a?'own':'other')+'ShoulderProxyMm',(.070*t-clav)*1000,true,where,{target:q.a.role});
 if(chest<.105*t)record(a.role,s,(q.a===a?'own':'other')+'ChestProxyMm',(.105*t-chest)*1000,true,where,{target:q.a.role});
 }}
const reports=[],errors=[];const rows=full.rows.filter(r=>(!option('scene')||r.scene===option('scene'))&&(!option('recipe')||r.recipe===option('recipe'))&&(!option('shot')||r.shot.id===option('shot')));const global={};let samples=0;
for(const r of rows){const {shot,visual:d}=r,actors={},entry={scene:r.scene,seat:r.seat,shot:shot.id,recipe:r.recipe,cut:r.cut,variant:shot.variant||'base',frames:0,visibleActorFrames:0,candidates:[],peaks:{}};reports.push(entry);
 try{if(shot.kind!=='stage'||!d.cast){entry.skipped='not a 3D performance';continue;}
 const cl=clip(d.clipUrl),pinches=cl?.props.get('sheet')?.edgePinch,cam=new T.PerspectiveCamera(42,16/9,.06,110);let w={actors,n:{}};
 for(const c of d.cast){let a=await actor(c);actors[c.role]=a;dressVisible(a,cl?.actors.get(a.role)?.costume==='everyday'?'everyday':c.uniformTier);}
 if(pinches){const k=d.modelUrl+'|'+d.dressing?.modelUrl;if(!props.has(k)){const sc=(await model(d.modelUrl)).clone(true);if(d.dressing)attachDressing(sc,await model(d.dressing.modelUrl));props.set(k,{scenery:sc,n:{}});}Object.assign(w,props.get(k));}
 const duration=shot.durationMs,ts=new Set([0,Math.floor(duration/2),Math.max(0,duration-1)]);for(let n=frequency*1000;n<duration;n+=frequency*1000)ts.add(Math.round(n));let best={};
 for(const local of [...ts].sort((a,b)=>a-b)){const scene=shot.atMs+local,take=(shot.frame==='archive'&&shot.sourceTakeId)?shot.sourceOffsetMs+local:(r.take.offsetMs||0)+scene;
 const ct=cl?trackTime(cl,local,{sceneTimeMs:scene,takeTimeMs:take}):0,t=local/1000,st=scene/1000,variant=shot.variant||'base';
 for(const a of Object.values(actors)){const m=(cl?block(cl,a.role,ct,footing,still):null)||motion(a.role,d.set,d.setup,t,st,variant);perform(a,m,{speaker:null,mouth:0},t,cl?.clock==='take'?ct:st,d.setup,variant);a.group.updateMatrixWorld(true);}
 if(pinches){applyProps(w,cl,ct,T,B);for(const p of pinches)if(actors[p.actor])refineReturnSheet(actors[p.actor],w.n.sheet.o,p.hand,p.x,ct);}
 if(cl)frameCamera(cam,cl,ct,T,B);else cameraFor(cam,w,{...d,shotId:shot.id,shotDurationMs:duration,role:r.seat,variant},t,st);cam.updateMatrixWorld(true);
 let active=Object.values(actors).filter(a=>a.group.visible).map(a=>{a.mesh.updateWorldMatrix(true,true);return {...landmarks(a),a};});entry.frames++;samples++;
 entry.visibleActorFrames+=active.length;for(const o of active)for(const side of ['l','r'])examine(o.a,o,side,active,cam,(role,hand,kind,value,flag,frame,extra)=>{
 if(!Number.isFinite(value))throw Error('nonfinite metric: '+kind);const e={actor:role,hand,kind,value:round(value),sceneMs:scene,localMs:local,inFrame:frame?.[2]??null,...extra};const key=[role,hand,kind,extra.target||''].join('/');if(!best[key]||value>best[key].value)best[key]={...e,flag};if(flag&&frame?.[2]){const k=key+'#insideFrustum';if(!best[k]||value>best[k].value)best[k]={...e,flag};}if(!entry.peaks[kind]||value>entry.peaks[kind].value)entry.peaks[kind]=e;
 });}
 entry.candidates=[...new Map(Object.values(best).filter(v=>v.flag).map(v=>[JSON.stringify(v),v])).values()];for(const [k,v]of Object.entries(entry.peaks))if(!global[k]||v.value>global[k].value)global[k]={...v,shot:shot.id,scene:r.scene,seat:r.seat};
 }catch(err){entry.error=String(err.message||err).slice(0,240);errors.push({scene:r.scene,shot:shot.id,seat:r.seat,error:entry.error});}
 if(reports.length%50===0)console.error(reports.length+'/'+rows.length,samples,'samples',errors.length,'errors');}
const out={sourceHashes:fingerprints,version:1,stepSeconds:frequency,warning:'Heuristic screening only; not a continuous viewing, an audible review or rig acceptance. In-frame is frustum only, without occlusion. Chest/shoulder are proxies, face is bidirectional skinned-shell parity. Not every possible story state is enumerated.',sceneIds:[...new Set(reports.map(t=>t.scene))],seatShots:reports.length,samples,errors,global,shots:reports};
fs.writeFileSync(args[1],JSON.stringify(out));console.log(JSON.stringify({scenes:out.sceneIds.length,seatShots:out.seatShots,samples,errors:errors.length}));
