import {attachStationCopyAnnex,releaseStationCopyAnnex} from './station_copy_annex.mjs';
import {configureReadingBox} from './reading_box_surface.mjs';
import {syncSubmittedPose} from './pose_palette.mjs';
import {instanceE02PublicFacade} from './e02_public_facade.mjs';
import {bindCrowdFrusta} from './skin_frusta.mjs';
import {attachRainShop} from './rain_shop.mjs';
import {archiveSurface} from "./portrait_atlas.mjs";
// Patrol 52: the same metre-space actors and clocks feed both lenses. Blender assets
// are granted per shot by the host. This module has no campaign graph or private text.
import * as T from './vendor/three.mjs';
import {makeServicePassage} from './e01_passage.mjs';
import {GLTFLoader} from './vendor/gltf.mjs';
import {clone as skinClone} from './vendor/skeleton.mjs';
import {readClip,trackTime,block,applyProps,frameCamera} from './motion.mjs';
import {lightProbe,finishMaterial,officeWindowMap,finishCoverMaterial,rockerLight,isInteriorSet,lightReturnRoom} from './look.mjs';
// Production shot dressing is one optional, explicitly granted High GLB.
// A world instance is not reusable across different authorized dressing.
// Shared geometry caches still use the server's role-local stable keys.
const modelCacheKey=x=>x?.modelKey||x?.modelUrl;
// An authored object-only insert can have no on-screen performers. It must still
// have its own geometry and measured camera; a missing ticket is never a stage.
export function validateStageTicket(d){
 if(!d?.modelUrl||!Array.isArray(d.cast)||(!d.cast.length&&(d.setup!=='measured'||typeof d.clipUrl!=='string'||!d.clipUrl)))throw Error('Не опубликована геометрия для выбранного плана.');
}
export function worldKey(s){
 if(s.dressing!=null&&(!s.dressing||typeof s.dressing.modelUrl!=='string'||!s.dressing.modelUrl))throw Error('Для плана не опубликована дополнительная декорация.');
 if(s.surround!=null && (!s.dressing||!s.surround?.modelUrl))throw Error('Для улицы не опубликован дальний план.');
 return JSON.stringify([modelCacheKey(s),s.dressing?modelCacheKey(s.dressing):null,s.surround?modelCacheKey(s.surround):null,(s.cast||[]).map(x=>[x.role,modelCacheKey(x)])]);
}
export function attachDressing(scenery,source,name='shot_dressing'){
 if(!source)return;
 const extra=source.clone(true),existing=new Set();scenery.traverse(n=>{if(n!==scenery&&n.name)existing.add(n.name);});
 extra.traverse(n=>{if(n!==extra&&n.name&&existing.has(n.name))throw Error('Повторяется узел постановочной декорации.');});
 extra.name=name;scenery.add(extra);
 instanceE02PublicFacade(scenery,extra); // P52-E02: finite already-granted exterior shell.
 attachRainShop(scenery,extra);
 attachStationCopyAnnex(scenery,extra);
}
const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z),B=(x=0,y=0,z=0)=>V(x,z,-y);
const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v));
const H=(t,a,b)=>{let v=clamp((t-a)/(b-a));return v*v*(3-2*v);};
const mix=(a,b,t)=>a+(b-a)*t,PI=Math.PI;
const world=(node)=>node.getWorldPosition(V());
const frame=(node)=>node.getWorldQuaternion(new T.Quaternion());
function safeURL(raw){if(!raw)throw Error('Для плана не опубликован ресурс.');const u=new URL(raw,location.href);
 if(u.origin!==location.origin||u.username||u.password||!['http:','https:'].includes(u.protocol))throw Error('Недопустимый адрес сцены.');return u.href}
function spotTexture(){const c=document.createElement('canvas');c.width=c.height=64;const ctx=c.getContext('2d');const g=ctx.createRadialGradient(32,32,1,32,32,32);g.addColorStop(0,'rgba(17,26,23,.85)');g.addColorStop(.33,'rgba(19,28,23,.52)');g.addColorStop(1,'rgba(22,28,21,0)');ctx.fillStyle=g;ctx.fillRect(0,0,64,64);const tex=new T.CanvasTexture(c);tex.colorSpace=T.SRGBColorSpace;return tex;}
function addLight(parent,kind,color,intensity,pos,target){
 const light=kind==='dir'?new T.DirectionalLight(color,intensity):new T.PointLight(color,intensity,9,2);
 light.position.copy(B(...pos));parent.add(light);
 if(light.isDirectionalLight){light.target.position.copy(B(...target));parent.add(light.target);}
 return light;
}
function sceneLights(scene,ext,environment,mood){
 if(mood==='inquiry'){lightReturnRoom(scene,environment);return;}
 if(mood==='blackout_court'){
  // Window/gate practicals are world-space KHR nodes in the authored High geometry.
  // Their visibility is evaluated from the film clock before every rendered frame.
  scene.background=new T.Color('#1b242c');scene.fog=new T.FogExp2('#33414b',.024);
  if(environment){scene.environment=environment;scene.environmentIntensity=.23;}
  scene.add(new T.HemisphereLight(0xbbd2e6,0x776b5b,.57));
  const dusk=addLight(scene,'dir',0xb7d2ed,.62,[-2.8,-4.9,8.5],[.6,4.35,1.05]);
  dusk.castShadow=true;dusk.shadow.mapSize.set(1536,1536);Object.assign(dusk.shadow.camera,{left:-8,right:8,top:7,bottom:-7,near:.18,far:23});dusk.shadow.normalBias=.007;dusk.shadow.bias=-.00015;
  return {update(w){
   const lamp=w.n.night_hand_lamp?.o,page=w.n.night_nina_page?.o,marks=w.n.night_nina_graph?.o;
   if(lamp)lamp.visible=!!w.actors.asya?.group.visible;
   if(page)page.visible=!!w.actors.nina?.group.visible;
   if(marks)marks.visible=!!w.actors.nina?.group.visible;
  }};
 }
 if(mood==='e07_garage'){
  scene.background=new T.Color('#595e54');scene.fog=null;if(environment){scene.environment=environment;scene.environmentIntensity=.37;}
  scene.add(new T.HemisphereLight(0xc5d5e0,0x939181,.40));
  for(const [x,y] of [[-2.29,-3.95],[1.71,-.66],[-2.29,2.52],[1.71,5.86]]){
   const f=new T.SpotLight(0xebf0dd,30,9,.81,.62,2);f.position.copy(B(x,y,3.07));f.target.position.copy(B(x*.18,y,.02));scene.add(f,f.target);
  }
  const sky=addLight(scene,'dir',0xd1dfef,.93,[-1.11,-7.3,3.06],[.24,2.08,.72]);sky.castShadow=true;sky.shadow.mapSize.set(1536,1536);
  Object.assign(sky.shadow.camera,{left:-5.5,right:5.5,top:7,bottom:-7,near:.12,far:16});sky.shadow.normalBias=.008;sky.shadow.bias=-.0002;
  return;
 }
 if(mood==='e07_training'){
  scene.background=new T.Color('#505a52');scene.fog=null;if(environment){scene.environment=environment;scene.environmentIntensity=.25;}
  scene.add(new T.HemisphereLight(0xbad2e0,0x897260,.42));
  addLight(scene,'point',0xffd5a4,9.0,[-2.25,.25,2.77]);
  addLight(scene,'point',0xffdec0,6.1,[2.24,2.76,2.74]);
  const daylight=addLight(scene,'dir',0xc6deec,1.28,[4.17,-1,2.65],[-1.2,2.2,1.36]);daylight.castShadow=true;daylight.shadow.mapSize.set(1536,1536);
  Object.assign(daylight.shadow.camera,{left:-4.4,right:4.4,top:4.4,bottom:-4.4,near:.1,far:14});daylight.shadow.normalBias=.008;daylight.shadow.bias=-.0002;
  const spill=new T.SpotLight(0xdce9e7,18,8,.35,.55,2);spill.position.copy(B(0,-1.46,2.61));spill.target.position.copy(B(0,4.07,1.97));scene.add(spill,spill.target);
  return;
 }
 if(mood==='contest_hall'){
  scene.background=new T.Color('#72796d');scene.fog=null;if(environment){scene.environment=environment;scene.environmentIntensity=.27;}
  scene.add(new T.HemisphereLight(0xc8d7e1,0x939177,.47));
  const rain=addLight(scene,'dir',0xc5deed,1.12,[6.81,-2.61,3.11],[-1.4,1.6,.81]);rain.castShadow=true;rain.shadow.mapSize.set(2048,2048);
  Object.assign(rain.shadow.camera,{left:-7.9,right:7.9,top:6.8,bottom:-7.1,near:.13,far:23});rain.shadow.normalBias=.008;rain.shadow.bias=-.0002;
  const front=new T.SpotLight(0xffe6bc,27,11,.70,.65,2);front.position.copy(B(.04,3.16,3.24));front.target.position.copy(B(0,5.01,1.17));scene.add(front,front.target);
  return;
 }
 if(mood==='reading_hall'){
  // Actual M1 east aperture lies at X=4.22. The stage must not inherit the
  // street fog, daylight horizon probe or head-mounted/camera-following lamps.
  scene.background=new T.Color('#65716d');scene.fog=null;if(environment){scene.environment=environment;scene.environmentIntensity=.30;}
  scene.add(new T.HemisphereLight(0xc5deea,0x897150,.45));
  const sun=addLight(scene,'dir',0xd6e8ed,1.20,[4.62,.73,3.8],[0,0,1.05]);
  sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);Object.assign(sun.shadow.camera,{left:-5.5,right:5.5,top:4.7,bottom:-4.7,near:.20,far:16});sun.shadow.normalBias=.007;sun.shadow.bias=-.00015;
  addLight(scene,'point',0xffc48b,7.7,[-2.83,-1.48,2.77]);addLight(scene,'point',0xffdaa4,6.1,[-2.56,2.04,2.72]);
  const slot=new T.SpotLight(0xc5e1f4,27.0,12,.73,.60,2);slot.position.copy(B(4.62,.48,2.21));slot.target.position.copy(B(-.30,-.60,.79));scene.add(slot,slot.target);
  return;
 }
 if(mood==='night_duty'){
  scene.background=new T.Color('#19272c');if(environment){scene.environment=environment;scene.environmentIntensity=.17;}
  scene.add(new T.HemisphereLight(0x9eb8cf,0x645443,.26));
  const practicals=[];
  const mount=(colour,intens,pos,targ,spread=.55)=>{
   const spot=new T.SpotLight(colour,intens,8,spread,.64,2);spot.position.copy(B(...pos));spot.target.position.copy(B(...targ));
   spot.castShadow=true;spot.shadow.mapSize.set(1024,1024);spot.shadow.bias=-.00015;spot.shadow.normalBias=.003;spot.shadow.camera.near=.04;spot.shadow.camera.far=8;scene.add(spot,spot.target);practicals.push([spot,intens]);return spot;
  };
  mount(0xffbb78,9.1,[-3.13,2.53,1.22],[-2.08,3.37,.67]);
  mount(0xffd8a2,7.3,[-1.27,2.02,1.46],[-2.02,3.42,.74]);
  const ceiling=addLight(scene,'point',0xffd3a5,12,[-.62,.12,2.76]);practicals.push([ceiling,12]);const hall=addLight(scene,'point',0xb7d2c7,2.9,[2.40,5.51,2.13]);practicals.push([hall,2.9]);
  // The travelling glass reflects the exterior regardless of the switch.
  addLight(scene,'dir',0xa8c5dd,.42,[-2.35,5.05,3.1],[-1.3,1.40,1.1]);
  return {update(w){const rocker=w.n.e04_duty_switch?.o;if(!rocker)return;const amount=rockerLight(rocker.rotation.x);for(const [l,base] of practicals)l.intensity=base*amount;}};
 }
 if(mood==='rain_cabin'){
  // Seen from strictly inside the same parked car: warm near-field ceiling
  // practical, cool side-window transmission and a subdued dashboard bounce.
  scene.background=new T.Color('#25323b');scene.fog=new T.FogExp2('#40515c',.030);
  if(environment){scene.environment=environment;scene.environmentIntensity=.22;}
  scene.add(new T.HemisphereLight(0xb7d3e1,0x726050,.39));
  addLight(scene,'point',0xffd5a1,.60,[-4.42,-3.03,1.30]);
  addLight(scene,'point',0xa2c7dc,2.4,[-4.02,-4.22,1.66]);
  addLight(scene,'point',0xffca91,4.6,[-4.30,-1.05,1.82]);
  addLight(scene,'point',0xb7d9d4,.13,[-3.97,-3.34,.86]);
  return;
 }
 if(mood==='rain_street'){
  // One continuous world: cool reflected wet street, warm pharmacy and canopy.
  // Local lamps have finite range; nothing is attached to either film camera.
  scene.background=new T.Color('#293742');scene.fog=new T.FogExp2('#485964',.024);
  if(environment){scene.environment=environment;scene.environmentIntensity=.23;}
  scene.add(new T.HemisphereLight(0xc1d4e6,0x645e51,.68));
  const night=addLight(scene,'dir',0xb6cfe1,1.04,[.2,-4.7,7.8],[-1.85,1.90,1.15]);
  {night.castShadow=true;night.shadow.mapSize.set(1536,1536);Object.assign(night.shadow.camera,{left:-7,right:7,top:6,bottom:-6,near:.18,far:23});night.shadow.normalBias=.008;night.shadow.bias=-.00015;}
  addLight(scene,'point',0xffc28c,34,[-4.34,4.59,2.77]);
  addLight(scene,'point',0xffd69a,27,[-5.48,2.88,2.94]);
  addLight(scene,'point',0xb5dde4,21,[4.96,-2.36,3.54]);
  addLight(scene,'point',0xffdeac,5.1,[-4.00,-3.12,1.79]);
  return;
 }


 scene.background=new T.Color(ext?'#a8b8ba':'#556362');scene.fog=ext?new T.FogExp2('#bdc4bd',.018):null;
 if(environment){scene.environment=environment;scene.environmentIntensity=ext?.58:.39;}
 // Distinct soft sources: amber front key, cold upper window, warm practical and
 // a long cool rim. Enough fill to see dark cloth without flattening eyelids.
 const sky=new T.HemisphereLight(ext?0xbcd8ea:0xc9dce6,ext?0x8c7968:0x695a4d,ext?.84:.33);scene.add(sky);
 const key=addLight(scene,'dir',ext?0xffdcaf:0xf7e9dd,ext?2.35:1.36,ext?[-5.8,-2.5,6.1]:[-3.17,1.56,3.42],[0,1.52,1.06]);
 {key.castShadow=true;key.shadow.mapSize.set(2048,2048);Object.assign(key.shadow.camera,{left:-4.8,right:4.8,top:4.5,bottom:-4.5,near:.15,far:23});key.shadow.normalBias=.009;key.shadow.bias=-.00016;key.shadow.radius=2.;}
 addLight(scene,'dir',ext?0xd4e7ef:0xcce7ff,ext?.76:.68,ext?[3.5,3.1,4.7]:[-.65,3.45,3.12],[0,1.28,1.18]);
 if(!ext){
  // The actual three-bay window is at y=3.58. Keep an unpatterned soft fill
  // for faces, and let this cooler source put locally motivated light beyond it.
  const source=new T.SpotLight(0xc6deff,47.0,11,0.70,.47,2);
  source.name='office-window-transmission';source.position.copy(B(-2.01,4.35,2.77));
  source.target.position.copy(B(-.65,.43,.73));source.map=officeWindowMap();
  scene.add(source,source.target);
 }
 if(!ext){addLight(scene,'point',0xffcc95,8.25,[2.52,5.63,2.1]);addLight(scene,'point',0xffe7c7,3.85,[1.95,-.53,2.73]);}
}

function aim(parent,child,dir){let boneDir=world(child).sub(world(parent)).normalize();
 if(dir.lengthSq()<1e-10)return;
 const q=new T.Quaternion().setFromUnitVectors(boneDir,dir.clone().normalize());
 const target=q.multiply(frame(parent));
 parent.quaternion.copy(frame(parent.parent).invert().multiply(target));parent.updateWorldMatrix(true,true);
}
// Analytic constrained two-bone reach. Pole is a point, not a local rotation;
// contacts are sampled from shared world coordinates, independent of render FPS.
function solve(a,k,e,target,pole){
 let A=world(a),K=world(k),E=world(e),ab=A.distanceTo(K),bc=K.distanceTo(E);
 const line=target.clone().sub(A),n=line.clone().normalize(),d=clamp(line.length(),Math.abs(ab-bc)+.0001,ab+bc-.0001);
 let side=pole.clone().sub(A);side.addScaledVector(n,-side.dot(n));if(side.lengthSq()<.0001)side.set(0,0,1);side.normalize();
 const x=(ab*ab-bc*bc+d*d)/(2*d),h=Math.sqrt(Math.max(0,ab*ab-x*x));
 const bend=A.clone().addScaledVector(n,x).addScaledVector(side,h);aim(a,k,bend.sub(A));aim(k,e,A.clone().addScaledVector(n,d).sub(world(k)));
}
function actorFrom(source,role,shadowTexture){
 const group=new T.Group();group.name='performer-'+role;const mesh=skinClone(source);group.add(mesh);
 const bones={},rests={},shape=[],optics=[],mounted=[],uniforms={},carrier=[],tips={},skinGroups=new Map(),palettes=new Set();
 mesh.traverse(o=>{if(o.isMesh){const sel=/^Kit_(trainee|patrol|elite)_/.exec(o.name);if(sel)(uniforms[sel[1]]??=[]).push(o);else if(/^(Carrier_|Webbing_)/.test(o.name))carrier.push(o);}
 if(o.isBone){bones[o.name]=o;rests[o.name]=o.quaternion.clone();}if(role==='vera'&&o.isMesh&&/^Radio_/.test(o.name))mounted.push(o);if(o.isSkinnedMesh){
  // SkeletonUtils duplicates a complete 53-matrix texture for EVERY hat/button/coat.
  // Our exporter emits a single bound skin. Preserve bindTransform while sharing one
  // palette among the primitives of that exact cloned performer, never across actors.
  const key=o.skeleton.bones.map(b=>b.uuid).join(':'),prior=skinGroups.get(key);
  if(prior&&prior.boneInverses.every((m,i)=>m.equals(o.skeleton.boneInverses[i])))o.skeleton=prior;else skinGroups.set(key,o.skeleton);
  palettes.add(o.skeleton);
 }if(o.isMesh){o.castShadow=true;o.receiveShadow=true;o.frustumCulled=false;if(o.morphTargetDictionary?.jawOpen!==undefined)shape.push(o);if(o.morphTargetDictionary?.lookLeft!==undefined)optics.push(o);}});
 if(!bones.head||!bones.hand_l||!bones.calf_r)throw Error('В модели отсутствует рабочий скелет.');
 mesh.updateMatrixWorld(true);
 for(const side of ['l','r'])for(const finger of ['index','middle','ring','pinky','thumb']){const k=finger+'_03_'+side,b=bones[k],parent=bones[finger+'_02_'+side];if(b&&parent)tips[k]=world(b).sub(world(parent)).normalize().applyQuaternion(frame(b).invert());}
 const height={denis:1.80,vera:1.70,anton:1.79,worker:1.73,major:1.79,lida:1.64,timur:1.83,asya:1.68,nina:1.74,marina:1.77,gleb:1.89,older:1.73,archivist:1.66,adulta:1.69,adultb:1.58,portera:1.77,porterb:1.75,porterc:1.86,porterd:1.65,portere:1.72,hall_lev:1.76,hall_zoya:1.62,hall_miron:1.85}[role]||1.74,unscaled=world(bones.head).y+.167;
 const k=height/unscaled;mesh.scale.setScalar(k);mesh.updateMatrixWorld(true);
 // One cheap transparent draw per actor contains a body penumbra and two
 // sole-shaped contact cores. They track the actual solved feet, including lift.
 const sg=new T.BufferGeometry(),xy=new Float32Array(36),rgb=new Float32Array(48).fill(1),uv=new Float32Array(24);
 const ind=[];for(let i=0;i<3;i++){uv.set([0,0,1,0,1,1,0,1],i*8);ind.push(4*i,4*i+2,4*i+1,4*i,4*i+3,4*i+2);}
 sg.setIndex(ind);sg.setAttribute('position',new T.BufferAttribute(xy,3).setUsage(T.DynamicDrawUsage));sg.setAttribute('uv',new T.BufferAttribute(uv,2));sg.setAttribute('color',new T.BufferAttribute(rgb,4).setUsage(T.DynamicDrawUsage));
 const shadow=new T.Mesh(sg,new T.MeshBasicMaterial({map:shadowTexture,vertexColors:true,transparent:true,opacity:1,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-1,side:T.DoubleSide}));
 shadow.frustumCulled=false;group.add(shadow);
 const radio=new T.Group();radio.visible=false;group.add(radio);
 if(role==='vera'){const casing=new T.Mesh(new T.BoxGeometry(.028,.092,.057),new T.MeshLambertMaterial({color:0x263334}));radio.add(casing);
 const antenna=new T.Mesh(new T.CylinderGeometry(.003,.003,.055,5),casing.material);antenna.position.set(0,.068,-.018);radio.add(antenna);
 const grille=new T.Mesh(new T.BoxGeometry(.003,.031,.037),new T.MeshLambertMaterial({color:0x676f69}));grille.position.set(.015,.015,.003);radio.add(grille);}
 return {role,group,mesh,bones,rests,shape,optics,height,scale:k,shadow,radio,mounted,uniforms,carrier,tips,palettes:[...palettes]};
}
function dressVisible(a,tier){if(!Object.keys(a.uniforms).length)return;const name=tier==='everyday'?tier:Object.hasOwn(a.uniforms,tier)?tier:'trainee';if(a.worn===name)return;a.worn=name;
 for(const [k,meshes] of Object.entries(a.uniforms))for(const o of meshes)o.visible=k===name;
 for(const o of a.carrier)o.visible=name==='patrol';}
const legNames=['l','r']; 
function curve(points){
 const pts=points.map(p=>B(p[0],p[1],0)),c=new T.CatmullRomCurve3(pts,false,'centripetal');const len=c.getLength();
 return {len,at:s=>c.getPointAt(clamp(s/len)),forward:s=>c.getTangentAt(clamp(s/len)).normalize()};
}
const paths={
 entryD:curve([[-2.67,1.33],[-2.10,1.22],[-1.85,1.14],[-1.69,1.11]]),
 exitD:curve([[-1.69,1.11],[-1.14,.99],[-.05,.94],[.85,1.44],[1.75,2.36],[2.30,3.55],[2.35,4.18]]),
 exitV:curve([[.30,2.35],[.65,2.66],[.98,2.91],[1.25,3.16]]),
 passV:curve([[1.25,3.16],[1.55,3.27],[1.98,3.32],[2.40,3.67],[2.60,4.30]]),
 yardA:curve([[-.10,2.14],[-.30,1.97],[-.44,1.80]]),yardC:curve([[-.44,1.80],[.38,2.04],[1.35,2.10],[2.24,1.91],[2.67,1.41],[3.02,1.17]]),yardD:curve([[-.84,1.46],[-1.40,1.62],[-2.11,1.70],[-2.37,1.94]]),dragD:curve([[-2.37,1.94],[-2.65,1.96],[-3.02,1.98]]),
};
function footing(path,p){
 const s=clamp(p)*path.len,pos=path.at(s),forward=path.forward(s);let yaw=Math.atan2(forward.x,forward.z);
 const stride=.93; const feet={};
 for(let i=0;i<2;i++){
  const side=i===0?'l':'r',phase=i===0?.0:.5;
  const n=s/stride+phase,idx=Math.floor(n),f=n-idx,t=clamp((f-.52)/.48),soft=t*t*(3-2*t);
  // Station stays fixed during support. A free foot travels to the next mark.
  const station=clamp(((idx-phase+.22)+soft)*stride,0,path.len);
  const a=path.at(station),dir=path.forward(station);const lateral=V(dir.z,0,-dir.x).multiplyScalar((i===0?1:-1)*.142);
  feet[side]=a.add(lateral);feet[side].y=.074+.075*Math.sin(PI*t);
 }
 return {pos,yaw,feet,travel:s,pelvis:.019*Math.sin((s/stride)*4*PI-.7)};
}
function still(x,y,yaw){return {pos:B(x,y,0),yaw,travel:0,pelvis:0};}
// Two office turns at an existing stop, not a new walk or a root path.
// The next stance owns its old exact marks. Bring each foot to it while
// the opposite foot bears weight, with the original shot clock untouched.
function plantedTurn(from,to,t,start,finish,feet){
 const turn=H(t,start,finish),ag=from.yaw+Math.atan2(Math.sin(to.yaw-from.yaw),Math.cos(to.yaw-from.yaw))*turn;
 const mark=(m,k)=>m.feet?.[k]||m.pos.clone().add(V(k==='l'?.139:-.139,.075,k==='l'?-.035:.035).applyAxisAngle(V(0,1,0),m.yaw));
 const steps={};
 for(const [k,lo,hi,lift] of feet){
  const u=clamp((t-lo)/(hi-lo)),stride=u*u*(3-2*u);
  const a=mark(from,k).lerp(mark(to,k),stride);a.y+=lift*Math.sin(Math.PI*u)**1.5;steps[k]=a;
 }
 return {pos:from.pos,yaw:ag,feet:steps,pelvis:mix(from.pelvis,to.pelvis,turn),
  turnArm:mix(Math.sin(from.travel/.93*2*PI),Math.sin(to.travel/.93*2*PI),turn)};
}
// Only the photographed A exit. The handle is already part of set01's moving
// leaf: local centre (-1.07,-.078,.96) from the authored right-side hinge.
// A real pull takes the latch off the stop; the leaf coasts after the release.
const exitAApproach=curve([[.30,2.35],[.78,2.58],[1.24,2.89],[1.40,3.04],[1.61,3.26]]);
const exitAYield=curve([[1.61,3.26],[1.51,3.02],[1.55,2.77],[1.80,2.51],[2.13,2.30],[2.51,2.13],[2.84,2.04]]);
const exitAFollow=curve([[2.84,2.04],[2.63,2.22],[2.51,2.45],[2.49,2.90],[2.54,3.30],[2.60,3.78],[2.65,4.34]]);
const exitATravel=(t,a,b)=>{const u=clamp((t-a)/(b-a)),r=.16;return u<r?u*u/(2*r*(1-r)):u>1-r?1-(1-u)*(1-u)/(2*r*(1-r)):(u-r/2)/(1-r);};
const exitAClear=curve([[-1.69,1.11],[-1.14,.99],[-.05,.94],[.85,1.44],[1.75,2.36],[2.30,3.55],[2.31,4.19],[2.17,4.79],[2.13,5.18]]);
function aDoorSwing(t){return H(t,1.6,3.6)*(1-H(t,9.45,10.6))*1.47;}
function exitA(role,t){
 if(role==='denis'){
  const start=still(-1.69,1.11,.12);if(t<.35)return start;
  if(t<1.46)return plantedTurn(start,footing(exitAClear,0),t,.35,1.46,[['l',.37,.85,.034],['r',.88,1.43,.037]]);
  return footing(exitAClear,H(t,2.12,9.35));
 }
 if(role!=='vera')return null;
 const approach=()=>footing(exitAApproach,1), yieldStart=()=>footing(exitAYield,0);
 const m=t<.40?plantedTurn(still(.30,2.35,-.63),footing(exitAApproach,0),t,0,.4,[['r',.008,.18,.022],['l',.19,.395,.029]]):
  t<1.6?footing(exitAApproach,exitATravel(t,.40,1.60)):
  t<2.62?plantedTurn(approach(),yieldStart(),t,1.99,2.62,[['r',2.00,2.27,.030],['l',2.30,2.60,.035]]):
  t<4.71?footing(exitAYield,exitATravel(t,2.62,4.71)):
  t<6.28?plantedTurn(footing(exitAYield,1),footing(exitAFollow,0),t,4.71,6.28,[['r',4.73,5.35,.034],['l',5.38,6.24,.042]]):footing(exitAFollow,H(t,6.92,10.15));
 const hold=H(t,.86,1.53)*(1-H(t,2.43,2.84));
 if(hold>0){const release=H(t,2.02,2.43),rad=aDoorSwing(t),pivot=B(3.02,3.67,0);
  const at=(x,y,z)=>B(x,y,z).applyAxisAngle(V(0,1,0),rad).add(pivot);
  const v=at(-1.125-.47*release,-.112-.12*release,.972-.07*release);
  m.elbows={l:at(-1.54,-.27,1.02)};m.drop=-.070*hold;m.spine=[.093*hold,0,0];
  m.hands={l:{space:'world',values:[v.x,-v.z,v.y,hold],pad:'palm_locked',grip:hold*.58*(1-release)}};}
 return m;
}
function motion(role,set,setup,t,st,variant){
 if(set==='office'){
  if(setup==='exit'){
   if(variant==='A'||variant==='B'){const authored=exitA(role,t);if(authored)return authored;}
   if(role==='denis')return footing(paths.exitD,H(t,2.2,8.0));
   if(role==='vera'){
    if(t<3.70)return footing(paths.exitV,H(t,.25,3.7));
    if(t<4.76)return plantedTurn(footing(paths.exitV,1),footing(paths.passV,0),t,3.70,4.76,
     [['r',3.71,4.04,.029],['l',4.08,4.70,.052]]);
    return footing(paths.passV,H(t,6.80,10.15));
   }
  }
  if(role==='denis'){
    if(setup==='printer'){
     if(st<4.90)return footing(paths.entryD,H(st,.4,4.9));
     if(st<5.84)return plantedTurn(footing(paths.entryD,1),still(-1.69,1.11,.12),st,4.90,5.84,
      [['l',4.93,5.30,.036],['r',5.35,5.77,.048]]);
    }
    return still(-1.69,1.11,.12);
  }
  if(role==='vera')return still(.30,2.35,-.63);
 }else{
  const west=['A','C'].includes(variant);
  if(role==='denis')return still(west?.37:.16,west?1.87:1.91,west?-.68:-.15);
  if(role==='vera')return still(west?1.1:.88,west?2.73:1.88,west?-1.31:-.22);
  if(role==='anton'){
    if(variant==='C'){const m=footing(paths.yardC,H(t,.45,6.20));m.yaw=mix(mix(m.yaw,2.90,H(t,4.2,6.85)),5.11,H(t,9.25,12.25));return m;}
    if(variant==='D'){const m=footing(t<7.05?paths.yardD:paths.dragD,t<7.05?H(t,.35,6.6):H(t,8.35,12.95));m.yaw=mix(m.yaw,2.85,H(t,3.9,6.5));if(t>=7.05){const foot=(side,a,b)=>{const shift=.325*a+.325*b;return B(-2.37+(side==='l'?-.135:.135)-shift,1.94+(side==='l'?.045:-.035)+.04*shift/.65,.074+.043*(Math.sin(PI*a)+Math.sin(PI*b)));};m.feet={l:foot('l',H(t,8.31,9.75),H(t,10.95,12.12)),r:foot('r',H(t,9.61,10.94),H(t,12.06,13.07))};}
    m.drop=-.205*H(t,4.6,6.95);m.spine=[.20*H(t,4.6,6.95),0,0];return m;}
    return still(west?-.37:-.56,west?1.45:1.90,west?.54:-.15);
  }
 }
 return still(0,0,0);
}
// Build an orthonormal rest-to-grip frame from the actual wrist and knuckles.
function grip(a,w){
 if(w<=0)return;const b=a.bones,hand=b.hand_l;
 const qBasis=(u,v)=>{u.normalize();v.addScaledVector(u,-v.dot(u)).normalize();return new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(u,v,u.clone().cross(v)));};
 const gl=frame(a.group),up=V(-.22,.16,1).normalize().applyQuaternion(gl),side=V(-.06,.99,-.10).normalize().applyQuaternion(gl);
 const cur=qBasis(world(b.middle_01_l).sub(world(hand)),world(b.index_01_l).sub(world(b.pinky_01_l)));
 const desired=qBasis(up,side),hq=frame(hand),next=hq.clone().slerp(desired.multiply(cur.invert()).multiply(hq),w);
 hand.quaternion.copy(frame(hand.parent).invert().multiply(next));hand.updateWorldMatrix(true,true);
 for(const name of ['index','middle','ring','pinky'])for(let j=1;j<=2;j++){
    const u=b[name+'_0'+j+'_l'],v=b[name+'_0'+(j+1)+'_l'];const d=world(v).sub(world(u)).normalize(),aimed=(j===1?V(-.81,.06,.58):V(-.7,-.06,-.70)).normalize().applyQuaternion(gl);
    aim(u,v,d.lerp(aimed,w));}
}
// The sheet and the wrist share one physical contact socket. Only the role
// granted a printed face can see its texture. A blank reverse is real geometry.
const printYaw=138*PI/180,printFeed=B(Math.sin(printYaw),-Math.cos(printYaw),0);
function basis(u,v){u=u.clone().normalize();v=v.clone().addScaledVector(u,-v.dot(u)).normalize();return new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(u,v,u.clone().cross(v)));}
function sheetFrame(st){
 const lift=H(st,7.72,10.48),turn=H(st,9.1,12.0),glance=H(st,17.1,20.0);
 const start=B(-1.85,.34,.938).addScaledVector(printFeed,.213+.134*H(st,.3,4.35));
 const U=B(Math.cos(printYaw),Math.sin(printYaw),0),V0=B(-Math.sin(printYaw),Math.cos(printYaw),0);
 const q0=basis(U,V0),q1=basis(B(-.975,.207,.033),B(.053,-.28,.96));const q=q0.slerp(q1,lift);
 const target=B(-1.69+.043*turn,.738+.041*glance,1.336+.045*turn-.036*glance),origin=start.lerp(target,lift);
 const u=V(1,0,0).applyQuaternion(q),v=V(0,1,0).applyQuaternion(q),n=V(0,0,1).applyQuaternion(q);
 const contact=origin.clone().addScaledVector(u,-.111).addScaledVector(v,-.077);
 const wrist=contact.clone().addScaledVector(u,-.125).addScaledVector(v,-.035).addScaledVector(n,.020);
 return {origin,u,v,n,q,contact,wrist};
}
function turnTip(a,n,dir,w=1){const bone=a.bones[n],axis=a.tips[n];if(!bone||!axis)return;const q=frame(bone),now=axis.clone().applyQuaternion(q),target=now.clone().lerp(dir.clone().normalize(),w).normalize();
 const result=new T.Quaternion().setFromUnitVectors(now,target).multiply(q);bone.quaternion.copy(frame(bone.parent).invert().multiply(result));bone.updateWorldMatrix(true,true);}
function paperGrip(a,p,w,handSide='l'){
 if(w<=0)return;const b=a.bones,sideSuffix='_'+handSide,h=b['hand'+sideSuffix];
 const current=basis(world(b['middle_01'+sideSuffix]).sub(world(h)),world(b['index_01'+sideSuffix]).sub(world(b['pinky_01'+sideSuffix])));
 const desired=basis(p.u.clone().addScaledVector(p.v,.23),p.v.clone().addScaledVector(p.n,-.37));
 const currQ=frame(h),next=currQ.clone().slerp(desired.multiply(current.invert()).multiply(currQ),w);
 h.quaternion.copy(frame(h.parent).invert().multiply(next));h.updateWorldMatrix(true,true);
 for(const [name,side] of [['index',1],['thumb',-1]]){
  const one=b[name+'_01'+sideSuffix],two=b[name+'_02'+sideSuffix],three=b[name+'_03'+sideSuffix];if(!one||!two||!three)continue;
  const knuckleTarget=p.contact.clone().addScaledVector(p.n,side*.008).addScaledVector(p.u,-.011).addScaledVector(p.v,side*.003);
  const target=world(three).lerp(knuckleTarget,w),pole=world(one).addScaledVector(p.n,side*.078).addScaledVector(p.v,side*.023);
  solve(one,two,three,target,pole);turnTip(a,name+'_03'+sideSuffix,p.u.clone().multiplyScalar(.53).addScaledVector(p.n,-side*.82).addScaledVector(p.v,.14),w);
 }
 for(const [i,name] of ['middle','ring','pinky'].entries()){
  const a1=b[name+'_01'+sideSuffix],a2=b[name+'_02'+sideSuffix],a3=b[name+'_03'+sideSuffix];if(!a1||!a2||!a3)continue;
  const kn=world(a1),d=p.u.clone().multiplyScalar(.015-i*.003).addScaledVector(p.n,-.031-i*.003).addScaledVector(p.v,-.004-i*.002);
  solve(a1,a2,a3,world(a3).lerp(kn.clone().add(d),w),kn.clone().addScaledVector(p.n,-.080).addScaledVector(p.v,-.035));turnTip(a,name+'_03'+sideSuffix,p.u.clone().multiplyScalar(-.79).addScaledVector(p.n,.50),w);
 }
}
// The last shift repeats the locked camera. Bring the fingers to the real leaf,
// not the leaf to the camera. All inputs are current posed world-space values.
function refineReturnSheet(a,leaf,side,x,t){
 const blend=H(t,3.8,5.15);if(blend<=0)return;
 const approach=1-H(t,5.60,7.70);
 const at=(u,h,v)=>leaf.localToWorld(new T.Vector3(u,h,v));
 const origin=at(x,0,.135+approach*.085),pt=(u,h,v)=>at(x+u,h,.135+approach*.085+v);
 const dir=(u,h,v)=>pt(u,h,v).sub(origin).normalize();
 const inward=dir(0,0,-1),n=dir(0,1,0),across=dir(side==='l'?1:-1,0,0);
 const b=a.bones,su='_'+side,w=b['hand'+su],arm=b['upperarm'+su],elbow=b['lowerarm'+su],sgn=side==='l'?1:-1;
 const q=frame(w),current=basis(world(b['middle_01'+su]).sub(world(w)),world(b['index_01'+su]).sub(world(b['pinky_01'+su])));
 const orient=basis(inward.clone().addScaledVector(n,-.13),across.clone().addScaledVector(n,side==='l'?.406:.38)).multiply(current.invert()).multiply(q);
 const wrist=side==='l'?pt(-.0094,.0007,.1345):pt(.0433,-.0327,.080);
 const pole=world(elbow).lerp(wrist.clone().addScaledVector(inward,-.31).addScaledVector(n,-.055).addScaledVector(across,-.025),blend);
 solve(arm,elbow,w,world(w).lerp(wrist,blend),pole);
 w.quaternion.copy(frame(w.parent).invert().multiply(q.slerp(orient,blend)));w.updateWorldMatrix(true,true);
 for(const [finger,k,above]of [['thumb',0,1],['index',1,-1],['middle',2,-1],['ring',3,-1],['pinky',4,-1]]){
  const one=b[finger+'_01'+su],two=b[finger+'_02'+su],three=b[finger+'_03'+su];
  // Opposing soft pads share the same contact patch. The remaining fingers
  // follow the underside, progressively nearer the outside edge.
  const fingerOff=[0,0,-.019,-.036,-.052][k]*sgn;
  const tip=pt(fingerOff,k===0?(side==='l'?.01315:.01014):above*(k===1?.0045:.007),k>1?(k-1)*.006:0);
  const towards=inward.clone().addScaledVector(n,-above*.48).addScaledVector(across,k===0?-.3:.04).normalize();
  const length=(side==='l'?[.0303,.0272,.0265,.023,.020]:[.027,.0245,.0233,.021,.018])[k];
  const first=world(one),mid=world(two),last=world(three),reach=first.distanceTo(mid)+mid.distanceTo(last);
  // Only thumb and index pinch. Free supporting fingers stay long and relaxed,
  // rather than being pulled back into their own knuckles to hit the same mark.
  const target=k<2?tip.clone().addScaledVector(towards,-length):first.clone().addScaledVector(inward,reach*.82).addScaledVector(n,-.018).addScaledVector(across,.003*(k-2));
  const pole=first.clone().addScaledVector(n,above*.080).addScaledVector(across,k===0?.025:-.007);
  solve(one,two,three,world(three).lerp(target,blend),pole);
  turnTip(a,finger+'_03'+su,towards,blend);
 }
}

function blueFrame(t){
 const release=H(t,7.79,9.09),show=H(t,9.10,11.86),start=B(3.40,1.601,1.409),pulled=B(3.28,1.39,1.50),end=B(2.71,.89,1.36);
 const origin=start.lerp(pulled,release).lerp(end,show),q=basis(B(1,0,0),B(0,0,1)).slerp(basis(B(.96,.22,.02),B(.05,-.21,.97)),show);
 const u=V(1,0,0).applyQuaternion(q),v=V(0,1,0).applyQuaternion(q),n=V(0,0,1).applyQuaternion(q),contact=origin.clone().addScaledVector(u,-.089).addScaledVector(v,-.025);
 const wrist=contact.clone().addScaledVector(u,-.115).addScaledVector(v,-.025).addScaledVector(n,.025);return {origin,q,u,v,n,contact,wrist};}
function yardHands(role,variant,t,s){
 if(variant==='C'&&role==='anton'&&s==='r')return [blueFrame(t).wrist,H(t,5.75,7.65)];
 if(variant==='D'&&role==='anton'&&s==='l'){const m=H(t,8.35,12.95);return [B(-2.53-.65*m,2.29+.04*m,.724),H(t,5,7.9)];}
 if((variant==='D'&&['denis','vera'].includes(role))||(variant==='B'&&['anton','vera'].includes(role))){
  const x={denis:.22,vera:.88,anton:-.41}[role]+(s==='l'?.13:-.13),hl=H(t,.15,2.15),lift=.83*H(t,2.40,8.05),loose=(variant==='D'?.59:.15)*H(t,8.2,12.7);
  let u=(x+1.15)/3.1;for(let i=0;i<3;i++){const w=Math.pow(Math.max(0,Math.sin(PI*u)),.65);u=clamp((x+1.15-.13*w*(lift-.52*loose))/3.1);}
  const w=Math.pow(Math.max(0,Math.sin(PI*u)),.65),base=.045+.03*Math.sin(u*PI*5+1),top=base+w*(.48+.34*Math.sin(2.4*PI))*(lift+.52*loose);
  return [B(x,1.728,top+.035),hl];}
 return null;}
function handsetGrip(a,s,w){
 const b=a.bones,su='_'+s,hand=b['hand'+su],sgn=s==='r'?1:-1,g=frame(a.group),hq=frame(hand);
 const cur=basis(world(b['middle_01'+su]).sub(world(hand)),world(b['index_01'+su]).sub(world(b['pinky_01'+su])));
 const desired=basis(V(.91*sgn,.31,.12).applyQuaternion(g),V(-.10*sgn,.96,.08).applyQuaternion(g));
 hand.quaternion.copy(frame(hand.parent).invert().multiply(hq.clone().slerp(desired.multiply(cur.invert()).multiply(hq),w)));hand.updateWorldMatrix(true,true);
 for(const [i,n] of ['index','middle','ring','pinky'].entries()){
  const a1=b[n+'_01'+su],a2=b[n+'_02'+su],a3=b[n+'_03'+su],p=world(a1);
  const target=p.clone().add(V((.029-i*.002)*sgn,.003-i*.003,-.032).applyQuaternion(g));
  solve(a1,a2,a3,world(a3).lerp(target,w),p.clone().add(V(.06*sgn,.01,.02).applyQuaternion(g)));turnTip(a,n+'_03'+su,V(-.88*sgn,.08,-.32).applyQuaternion(g),w);
 }
 const thumb=b['thumb_01'+su],mid=b['thumb_02'+su],last=b['thumb_03'+su],p=world(hand).lerp(world(b['middle_01'+su]),.75).add(V(.016*sgn,.051,-.015).applyQuaternion(g));
 solve(thumb,mid,last,world(last).lerp(p,w),world(thumb).add(V(.02*sgn,.07,-.04).applyQuaternion(g)));turnTip(a,'thumb_03'+su,V(.70*sgn,.5,0).applyQuaternion(g),w);
}
function soleContact(a){const geom=a.shadow.geometry,pos=geom.attributes.position,col=geom.attributes.color;
 const write=(slot,x,z,sx,sz,opacity,y)=>{const axy=[[-sx,-sz],[sx,-sz],[sx,sz],[-sx,sz]];for(let i=0;i<4;i++){const j=slot*4+i;pos.setXYZ(j,x+axy[i][0],y,z+axy[i][1]);col.setW(j,opacity);}};
 write(0,0,.02,.51,.37,.33,.021);
 for(let i=0;i<2;i++){const foot=world(a.bones['foot_'+(i?'r':'l')]),rise=Math.max(0,foot.y-.076),v=a.group.worldToLocal(foot);
  write(i+1,v.x,v.z+.049,.094+rise*.16,.169+rise*.14,Math.max(.18,.93-rise*5.7),.024);}
 pos.needsUpdate=true;col.needsUpdate=true;}
function blink(clock,phase){const c=(clock+phase)%4.63;return Math.exp(-Math.pow((c-.67)/.054,2))+.64*Math.exp(-Math.pow((c-.90)/.05,2));}
function perform(a,m,ctx,t,st,setup,variant){
 const {bones:b,rests:r,mesh,group,role,height}=a;const inYard=setup==='square-left'||setup==='square-right',fabric=inYard&&((variant==='D'&&['denis','vera'].includes(role))||(variant==='B'&&['anton','vera'].includes(role)));if(fabric){m.drop=-.28*H(t,.35,2.3)+.19*H(t,3.9,8.9);m.spine=[.32*H(t,.3,2.4)-.15*H(t,5,9),0,0];}
 group.visible=m.visible!==false;group.position.copy(m.pos);group.position.y+=m.elevation||0;if(m.elevation&&m.feet&&!m.fixedFeet){for(const foot of Object.values(m.feet))foot.y+=m.elevation;}group.rotation.y=m.yaw;group.updateMatrixWorld(true);
 // Reset any previous authored post-IK tilt before sampling again (including backward seek).
 if(a.tableauBase){mesh.quaternion.copy(a.tableauBase);a.tableauBase=null;}
 if(m.heldPhase!==undefined){st=m.heldPhase;t=m.heldPhase;ctx={...ctx,waiting:false,speaker:null,mouth:0};}
 const idle=ctx.waiting?(ctx.idleMs||0)/1000:0,clock=st+idle,ph=role==='denis'?1.2:role==='vera'?2.9:4.7;
 const breathing=.011*Math.sin(clock*1.72+ph);for(const n of Object.keys(r))b[n].quaternion.copy(r[n]);
 mesh.position.y=(m.pelvis||0)+(m.drop||0)+.0018*Math.sin(1.7*clock+ph);
 b.spine_02.rotateX(breathing);b.head.rotateY(.044*Math.sin(clock*.41+ph));
 b.neck_01.rotateX(.035*Math.sin(clock*.47+ph));b.head.rotateZ(.019*Math.sin(clock*.62+ph));
 // Look before the reaching hand moves.
 if(role==='denis' && ['record','partner','radio','printer'].includes(setup)){
  b.neck_01.rotateX(.13*H(st,3.4,6));b.head.rotateX(.15*(1-H(st,18.3,20)));b.head.rotateY(-.21*H(st,15.2,18.1));
 }else if(role==='vera' && ['record','partner','radio','printer'].includes(setup)){b.head.rotateY(.19*H(st,6.1,8.1)-.13*H(st,9.3,11.9)-.31*H(st,14.7,17.1));b.neck_01.rotateX(.046*H(st,6.6,8.6)-.066*H(st,12.0,13.7));}
 if(m.spine){b.spine_02.rotateX(m.spine[0]);b.spine_02.rotateY(m.spine[1]);b.spine_02.rotateZ(m.spine[2]);}
 if(m.neck){b.neck_01.rotateX(m.neck[0]);b.head.rotateY(m.neck[1]);b.head.rotateZ(m.neck[2]);}
 // The witness recognises the signature, then asks to see its reverse. One
 // physical performance for both lenses: glance leads the hand; neither grasps paper.
 const hisCopy=inYard&&role==='anton'&&variant==='A';
 const own=hisCopy?H(t,2.95,3.98)*(1-H(t,4.52,5.75)):0;
 const ask=hisCopy?H(t,5.95,7.36)*(1-H(t,8.48,10.05)):0;
 const listen=hisCopy?H(t,8.42,10.08)*(1-H(t,11.50,13.65)):0;
 if(hisCopy){
  b.head.rotateX(.075*H(t,2.57,3.1)*(1-H(t,3.86,4.52))+.08*H(t,5.50,6.12)*(1-H(t,7.15,7.84)));
  b.head.rotateY(.135*H(t,3.65,4.53)*(1-H(t,8.45,9.78)));
 }
 const upper=(role==='anton'&&['A','B','D'].includes(variant));if(upper)b.spine_02.rotateX(.17*H(t,.2,2.4));
 mesh.updateWorldMatrix(true,true);
 const local=(x,y,z)=>group.localToWorld(V(x,y,z));
 const usePaper=role==='denis'&&['record','partner','radio','printer'].includes(setup);const recordFrame=usePaper?sheetFrame(st):null;
 const useRadio=a.worn!=='everyday'&&role==='vera'&&['record','partner','radio','printer'].includes(setup);
 const dock=world(b.spine_03).add(V(.108,.089,.111).multiplyScalar(a.scale).applyQuaternion(frame(group)));
 const attachment=useRadio?H(st,4.35,6.20)*(1-H(st,16.75,18.05)):0;
 const liftRadio=useRadio?H(st,6.20,8.35)*(1-H(st,14.20,16.65)):0;
 for(let i=0;i<2;i++){
  const s=legNames[i],sign=i===0?1:-1;
  let to=m.feet?.[s]||local(sign*.139,.075,.035*(i===0?-1:1));
  const baseline=frame(b['foot_'+s]);solve(b['thigh_'+s],b['calf_'+s],b['foot_'+s],to,local(sign*.16,.53,.45));
  b['foot_'+s].quaternion.copy(frame(b['foot_'+s].parent).invert().multiply(baseline));b['foot_'+s].updateWorldMatrix(true,true);
 }
 const gait=m.turnArm??(m.travel?Math.sin(m.travel/.93*2*PI):0);
 for(let i=0;i<2;i++){
  const s=legNames[i],sign=i===0?1:-1;
  let target=local(sign*(role==='anton'?.245:.232),height*.465+.009*Math.sin(clock*.73+ph+i),.075+sign*.095*gait);
  let pole=local(sign*.49,height*.58,-.16);
  if(usePaper&&s==='l'){target.lerp(recordFrame.wrist,H(st,4.22,7.42));pole=local(.43,height*.56,.075);}
  if(role==='vera'&&s==='l'&&['record','partner','radio','printer'].includes(setup)){
    const gripPoint=dock.clone().add(V(.033,-.027,-.038).applyQuaternion(frame(group)));
    target.lerp(gripPoint,attachment);target.lerp(local(.172,height*.846,.080),liftRadio);pole=local(.49,height*.54,.043);
  }
  if(setup==='exit'&&role==='denis'&&s==='l'&&['A','B'].includes(variant))target=local(.19,height*.65,.22);
  if(upper&&s==='r'){target.lerp(local(-.155,.85,.39),H(t,.2,2.6));pole=local(-.42,1.03,-.08);}
  if(hisCopy&&s==='r'){target.lerp(local(-.13,1.19,.206),own).lerp(local(-.26,1.04,.436),ask).lerp(local(-.245,.84,.13),listen);}
  const contact=inYard?yardHands(role,variant,t,s):null;if(contact)target.lerp(contact[0],contact[1]);
  // Optional measured elbow pole for seated performers: a wrist target alone cannot tell whether the elbow rests beside the ribs or points horizontally across a face.
  if(m.elbows?.[s])pole=m.elbows[s];
  if(m.hands?.[s]){const hand=m.hands[s],v=hand.values,q=hand.space==='world'?B(v[0],v[1],v[2]):local(v[0],v[2],-v[1]);target.lerp(q,clamp(v[3]));}
  solve(b['upperarm_'+s],b['lowerarm_'+s],b['hand_'+s],target,pole);
  const hh=m.hands?.[s];if(hh?.pad==='palm'||hh?.pad==='palm_locked'){const bone=b['hand_'+s];const palm=world(bone).lerp(world(b['middle_01_'+s]),.68);const wgt=clamp(hh.values[3]);if(wgt>0)solve(b['upperarm_'+s],b['lowerarm_'+s],bone,target.clone().sub(palm.sub(world(bone)).multiplyScalar(wgt)),pole);}
  // Relax finger knuckles slightly rather than leaving an outstretched star pose.
  for(const finger of ['index','middle','ring','pinky'])for(let j=1;j<=2;j++){
    const bone=b[finger+'_0'+j+'_'+s];if(bone)bone.rotateX(.19+(i*.024));}
 }
 for(const side of ['l','r'])if(m.hands?.[side]?.grip)handsetGrip(a,side,m.hands[side].grip);
 // A dressed wrist can rotate after the first IK pass. Preserve that actual
 // grip orientation, then place the anatomical palm (not its wrist joint) at
 // its measured contact. Only shots explicitly requesting this mode use it.
 for(const side of ['l','r']){const h=m.hands?.[side];if(h?.pad!=='palm_locked')continue;
  const [x,y,z,weight]=h.values,blend=clamp(weight);if(blend<=0)continue;
  const end=b['hand_'+side],kn=b['middle_01_'+side],q=frame(end),now=world(end),palm=now.clone().lerp(world(kn),.68);
  const target=palm.clone().lerp(h.space==='world'?B(x,y,z):local(x,z,-y),blend);
  const pole=m.elbows?.[side]||local((side==='l'?1:-1)*.49,height*.58,-.16);
  solve(b['upperarm_'+side],b['lowerarm_'+side],end,target.sub(palm.sub(now)),pole);
  end.quaternion.copy(frame(end.parent).invert().multiply(q));end.updateWorldMatrix(true,true);
  // The thumb opposes the curled fingers on a wheel rim; a handset curl alone
  // cannot do that. The hand, wrist and elbow stay at the solved contact.
  if(h.digitPose?.weight>0){const k=h.digitPose.weight*Math.PI/180;
   for(const [name,v] of Object.entries(h.digitPose.joints)){const joint=b[name+'_'+side];if(!joint)continue;
    if(v[0])joint.rotateX(k*v[0]);if(v[1])joint.rotateY(k*v[1]);if(v[2])joint.rotateZ(k*v[2]);joint.updateWorldMatrix(true,true);}}
 }
 if(inYard&&variant==='C'&&role==='anton')paperGrip(a,blueFrame(t),H(t,6.95,7.90),'r');
 if(usePaper)paperGrip(a,recordFrame,H(st,6.55,7.70));
 a.radio.visible=useRadio;for(const m of a.mounted)m.visible=!useRadio&&a.worn!=='everyday';
 if(useRadio){
   grip(a,attachment);const palm=world(b.hand_l).lerp(world(b.middle_01_l),.62);
   const p=group.worldToLocal(palm).add(V(-.018,.006,.003)),dockLocal=group.worldToLocal(dock);
   const ratio=H(st,6.18,6.52)*(1-H(st,16.5,16.77));
   a.radio.position.copy(dockLocal).lerp(p,ratio);
   a.radio.rotation.set(-.05*ratio,.17+.16*ratio,-.055*ratio);
 }
 for(const o of a.shape){const ids=o.morphTargetDictionary,x=o.morphTargetInfluences,val=ctx.speaker===role?clamp(ctx.mouth||0):0;
   x[ids.jawOpen]=.48*val;x[ids.lipRound]=.24*val*(.5+.5*Math.sin(st*21+ph));const attention=role==='vera'?.045*H(st,6.1,10.2):0;
   x[ids.blinkL]=clamp(.295+attention+.69*blink(clock,ph));x[ids.blinkR]=clamp(.265+attention+.73*blink(clock+.014,ph));x[ids.brow]=.024+.13*val;
   if(ids.lipPress!==undefined){x[ids.lipPress]=(.09+.065*(1+Math.sin(clock*.49+ph)))*(1-val);x[ids.corner]=.042+.025*Math.sin(clock*.91+ph);x[ids.outerBrow]=.048+.073*(1+Math.sin(clock*.52+ph))+.09*val;}}
 // The eye shifts happen ahead of a turn, then hold instead of following a sine.
 if(a.optics?.length){const v=role==='vera',work=['record','printer','partner','radio'].includes(setup);
  const sx=work?(v?-.22+.88*H(st,6.10,6.30)-.43*H(st,10.0,10.21)-.86*H(st,14.46,14.65):.16-.48*H(st,5.48,5.69)+.62*H(st,14.26,14.48)+.22*H(st,18.3,18.51)):(v?-.26:.21);
  const sy=work?(v?.06+.32*H(st,6.05,6.25)-.48*H(st,13.4,13.6):.19+.65*H(st,5.56,5.79)-.86*H(st,14.36,14.57)):.07;
  for(const eye of a.optics){const e=eye.morphTargetInfluences,j=eye.morphTargetDictionary;e[j.lookLeft]=Math.max(0,sx);e[j.lookRight]=Math.max(0,-sx);e[j.lookDown]=Math.max(0,sy);e[j.lookUp]=Math.max(0,-sy);}}
 // Apply body roll to the posed figure, not the whole scene or its ground-contact shadow.
 if(m.tableau){a.tableauBase=mesh.quaternion.clone();mesh.rotateZ(m.tableau[0]*Math.PI/180);mesh.position.y+=m.tableau[1];}
 mesh.updateWorldMatrix(true,true);soleContact(a); 
}
function setupWorld(setSource,sources,d,shadowTex,environment,dressing=null,surround=null){
 const scene=new T.Scene(),ext=d.set!=='office';
 const lightRig=sceneLights(scene,ext,environment,d.set);const scenery=setSource.clone(true);attachDressing(scenery,dressing);attachDressing(scenery,surround,'public_surround');scenery.traverse(o=>{if(o.isMesh){const opaque=o.name!=='e07_projector_haze'&&o.parent?.name!=='e07_projector_haze';o.receiveShadow=opaque;o.castShadow=opaque&&o.name!=='e04_shop_glazing'&&o.parent?.name!=='e04_shop_glazing'&&o.name!=='glazing_return'&&o.parent?.name!=='glazing_return'&&o.name!=='court_glazing'&&o.parent?.name!=='court_glazing';}});
 scene.add(scenery);
 const defaults=[];const conditional=new Set(['actform','chalk','ribbon_tip','waterdrop','oldboard','flask_label','gate_tie']);
 scenery.traverse(o=>{if(conditional.has(o.name)||o.userData?.stageGrantOnly===true)o.visible=false;if(o.name&&!o.name.startsWith('set_')&&(o.isMesh||o.isGroup))defaults.push([o,o.position.clone(),o.quaternion.clone(),o.scale.clone(),o.visible,o.morphTargetInfluences?.slice()]);});
 const actors={};for(const [role,source] of sources){actors[role]=actorFrom(source,role,shadowTex);dressVisible(actors[role],d.cast?.find(c=>c.role===role)?.uniformTier);scene.add(actors[role].group);}
 // Three updates the entire world matrix tree before onBeforeRender, then
 // checks this bounded skin independently in the colour and shadow passes.
 const boundCrowd=bindCrowdFrusta(T,Object.values(actors));if(boundCrowd)scene.onBeforeRender=boundCrowd;
 const n={};for(const k of ['door','sheet','rail','pool_cover','bluecopy','reel','reelfill','reelhandle']){let o=scenery.getObjectByName(k);if(o)n[k]={o,p:o.position.clone(),q:o.quaternion.clone()};}
 const paper=new T.Mesh(new T.PlaneGeometry(.215,.284),new T.MeshStandardMaterial({color:0xece7c9,roughness:.89,side:T.FrontSide}));
 const reverse=new T.Mesh(paper.geometry,new T.MeshStandardMaterial({color:0xe9e1c4,roughness:.89,side:T.BackSide}));paper.add(reverse);
 paper.visible=false;paper.castShadow=true;scene.add(paper);
 return {scene,scenery,actors,n,paper,d,defaults,lightRig,portraitSurfaces:new Map()};
}
// A real return on this photographed leaf, not a painted line on its face.
// The two links are rigid fixed-length bars in the horizontal plane. The
// elbow follows the hinge movement; neither bar stretches on a seek/replay.
function makeExitAFitting(door,stage){
 const group=new T.Group(),leaf=new T.Group(),fixed=new T.Group();
 group.name='e01_a_closer_links';leaf.name='e01_a_closer_case';fixed.name='e01_a_closer_shoe';
 stage.add(group,fixed);door.add(leaf);
 const zinc=new T.MeshStandardMaterial({color:0x626664,metalness:.70,roughness:.36});
 const enamel=new T.MeshStandardMaterial({color:0x363d3e,metalness:.48,roughness:.47});
 const grey=new T.MeshStandardMaterial({color:0xb0aaa0,metalness:.78,roughness:.36});
 const stock=new T.BoxGeometry(1,1,1),round=new T.CylinderGeometry(1,1,1,12),unit=V(0,1,0);
 const item=(parent,name,g,mat)=>{const n=new T.Mesh(g,mat);n.name=name;n.castShadow=n.receiveShadow=true;parent.add(n);return n;};
 const box=(parent,name,p,size,mat)=>{const n=item(parent,name,stock,mat);n.position.copy(B(...p));n.scale.set(size[0],size[2],size[1]);return n;};
 // The existing set's lever stays the only working grip. These two collars
 // seat its spindle against the leaf instead of adding a second handle.
 box(leaf,'e01_a_escutcheon',[-1.012,-.041,.957],[.054,.012,.124],zinc);
 box(leaf,'e01_a_spindle',[-1.012,-.057,.960],[.041,.039,.037],grey);
 box(leaf,'e01_a_closer_body',[-.372,-.065,2.018],[.254,.075,.079],enamel);
 box(leaf,'e01_a_closer_plate',[-.373,-.041,2.013],[.292,.014,.101],zinc);
 box(fixed,'e01_a_frame_bracket',[3.163,3.555,2.165],[.174,.070,.034],zinc);
 const shoulder=item(group,'e01_a_closer_arm',stock,zinc),returnArm=item(group,'e01_a_closer_return',stock,grey),knuckle=item(group,'e01_a_closer_joint',round,enamel),pivot=item(group,'e01_a_closer_pin',round,grey);
 const spindle=B(-.312,-.109,2.085),shoe=B(3.163,3.543,2.142), a=V(),b=V(),q=V(),u=V(),p=V(),axis=V();
 const hinge=(n,from,to,w,h)=>{axis.subVectors(to,from);n.position.copy(from).lerp(to,.5);const length=axis.length();n.quaternion.setFromUnitVectors(unit,axis.multiplyScalar(1/length));n.scale.set(w,length,h);};
 return {show(on){group.visible=leaf.visible=fixed.visible=on;if(!on)return;
  a.copy(spindle);door.localToWorld(a);stage.worldToLocal(a);b.copy(shoe);
  // The drop at the frame shoe belongs to the socket, not to the swinging links.
  b.y=a.y;u.subVectors(b,a);const d=u.length();u.multiplyScalar(1/d);const L=.255,R=.300;
  const t=(L*L-R*R+d*d)/(2*d);p.set(-u.z,0,u.x);q.copy(a).addScaledVector(u,t).addScaledVector(p,Math.sqrt(Math.max(0,L*L-t*t)));
  hinge(shoulder,a,q,.020,.013);hinge(returnArm,q,b,.016,.010);
  knuckle.position.copy(q);knuckle.scale.set(.020,.024,.020);pivot.position.copy(b);pivot.position.y=(a.y+shoe.y)/2;pivot.scale.set(.012,shoe.y-a.y,.012);
 },dispose(){stock.dispose();round.dispose();for(const m of [zinc,enamel,grey])m.dispose();}};
}

function paperAndProps(w,d,t,st){
 const o=w.n;
 // A measured last-shift take moves the actual printer leaf itself. E01's fallback handoff must not spawn a duplicate sheet.
 const objectOnlyReturn=d.setup==='measured'&&d.cast?.length===0&&d.clipUrl&&/^E10\.PR\.HH[ABCD]$/.test(d.shotId);
 if(d.set==='office'&&(d.setup==='return-printer'||objectOnlyReturn)){w.paper.visible=false;return;}
 if(o.bluecopy){o.bluecopy.o.visible=d.variant==='C';if(o.bluecopy.o.visible){const f=blueFrame(t);o.bluecopy.o.position.copy(f.origin);o.bluecopy.o.quaternion.copy(f.q).multiply(o.bluecopy.q);}}
 if(o.reel){const v=d.variant==='D'?H(t,8.35,12.95):0;o.reel.o.position.copy(o.reel.p).add(B(-.65*v,.04*v,0));o.reel.o.quaternion.setFromAxisAngle(B(0,1,0),-1.60*v).multiply(o.reel.q);if(o.reelhandle)o.reelhandle.o.position.copy(o.reelhandle.p).add(B(-.65*v,.04*v,0));}
 if(o.reelfill)o.reelfill.o.visible=d.variant!=='D';
 if(o.door){const active=d.set==='office'&&d.setup==='exit'&&d.shotId==='E01.S01.P05'&&d.variant==='A';
  o.door.o.quaternion.copy(o.door.q);o.door.o.rotateY(d.setup==='exit'?aDoorSwing(t):0);
  if(active&&!w.aFitting)w.aFitting=makeExitAFitting(o.door.o,w.scenery);
  w.aFitting?.show(active);
  const passage=d.set==='office'&&d.setup==='exit'&&d.shotId==='E01.S01.P05'&&d.variant==='B';
  if(passage&&!w.serviceB)w.serviceB=makeServicePassage(T,w.scenery,o.door.o);
  w.serviceB?.show(passage);
 }
 if(o.rail){o.rail.o.quaternion.copy(o.rail.q);}
 if(o.pool_cover){o.pool_cover.o.traverse(m=>{const map=m.morphTargetDictionary;if(map?.lift!==undefined){const held=['B','D'].includes(d.variant),amount=held?H(t,2.40,8.05):H(t,.6,3.95);m.morphTargetInfluences[map.lift]=amount*(held?.83:.28);m.morphTargetInfluences[map.loose]=(held?H(t,8.2,12.7):H(t,5,8))*(['D','C'].includes(d.variant)?.59:.15);}});}
 const office=d.set==='office',handover=st>=7.8&&d.setup!=='exit',kept=['A','B'].includes(d.variant),transfer=d.setup==='exit'&&(kept||t<1.6);
 if(o.sheet){o.sheet.o.position.copy(o.sheet.p);o.sheet.o.position.addScaledVector(printFeed,.134*H(st,.3,4.35));o.sheet.o.visible=!(handover||transfer||d.setup==='exit');
  if(d.setup==='exit'&&!kept&&t>=1.6){o.sheet.o.visible=true;o.sheet.o.position.copy(B(-.78,.29,.834));}}
 w.paper.visible=(office&&(handover||transfer))||(!office&&kept&&['square-left','square-right'].includes(d.setup));
 if(w.paper.visible&&office&&d.setup!=='exit'){const f=sheetFrame(st);w.paper.position.copy(f.origin);w.paper.quaternion.copy(f.q);}
 else if(w.paper.visible&&w.actors.denis){
    const x=w.actors.denis,hand=world(x.bones.hand_l);w.paper.position.copy(hand).add(V(.014,.073,.013));
    w.paper.quaternion.setFromEuler(new T.Euler(-.26,x.group.rotation.y+.04,-.075,'YXZ'));
 }
}
function cameraFor(cam,w,d,t,st){
 let pos,target,lens=40;const ext=d.set!=='office',role=d.role;
 const head=id=>w.actors[id]?world(w.actors[id].bones.head).add(V(0,.075,.024)):B(0,1,1.6);
 // The first shared yard shot is trimmed by the E07 archive edit. Keep its original camera rate.
 const sourceDuration=d.shotId==='E01.S01.P06'||d.shotId==='E01.S01.P07'?14400:d.shotDurationMs;
 const ease=H(t,0,Math.max(1,(sourceDuration||7000)/1000));
 if(d.setup==='printer'){
  pos=B(-3.06,-2.47,1.16);target=B(-.93,1.34,1.10);lens=40;
 }else if(d.setup==='record'){
  const f=sheetFrame(st);pos=B(-.92-.105*H(t,1.8,6.5),1.27+.16*H(t,1.8,6.5),1.91-.27*H(t,1.8,6.5));target=f.origin.clone().addScaledVector(f.v,.018);lens=52;
 }else if(d.setup==='partner'){
  target=head('denis').lerp(world(w.actors.denis.bones.hand_l),.26*(1-H(t,1.8,4.2)));pos=target.clone().add(V(.54,.075,1.36));lens=50;
 }else if(d.setup==='radio'){
  target=head('vera').sub(V(0,.11,0));pos=target.clone().add(V(-.67,.08,1.57));target.add(V(-.045,0,0));lens=51;
 }else if(d.setup==='exit'){
  if(d.variant==='A'){
   const dv=head('denis'),vv=head('vera'),cross=H(t,2.2,8.35);
   pos=role==='denis'?B(-2.05,-1.55,1.43).lerp(B(1.25,-.72,1.62),cross):B(3.16,-1.17,1.54).lerp(B(3.14,.11,1.62),cross).lerp(B(1.94,.56,1.68),H(t,5.50,8.52));
   target=role==='denis'?dv.clone().lerp(vv,.56):vv.clone().lerp(dv,.42);
   target.y-=role==='denis'?.36:.32;lens=role==='denis'?32:mix(30,35,H(t,5.80,8.45));
  }else{
  pos=role==='denis'?B(-1.36,-.45,1.57):B(3.00,-.41,1.53);
  target=B(mix(.09,2.35,H(t,.4,7.6)),mix(1.84,3.71,H(t,.8,8.0)),1.18);lens=role==='denis'?32:27;
  }
 }else if(ext){
  if(d.variant==='C'){
   const f=blueFrame(t),worker=head('anton'),close=H(t,4.6,7.8),late=H(t,9.35,12.55);
   if(role==='denis'){pos=B(-1.72,.87,1.47).lerp(B(2.04,1.69,1.79),H(t,.2,6.75));target=worker.clone().lerp(f.origin,.18+.65*close-.26*late);lens=mix(38,51,close);}
   else{pos=B(.37,-.84,1.47).lerp(B(3.87,.35,1.66),H(t,.35,6.75));target=worker.clone().lerp(f.origin,.19+.56*close-.20*late);lens=mix(36,47,close);}
  }else if(d.variant==='D'){
   const worker=head('anton'),pull=H(t,3.5,8.6);
   pos=role==='denis'?B(-.88,-1.20,1.43).lerp(B(-4.34,.13,1.21),pull):B(1.41,-.24,1.54).lerp(B(.68,.57,1.58),pull);
   target=role==='denis'?B(.29,1.58,.95).lerp(B(-2.77-.65*H(t,8.35,12.95),2.33,.80),pull):B(.37,1.58,.95).lerp(B(-.75,1.93,.89),pull*.63);lens=role==='denis'?32:32;
  }else{let A=w.actors.anton?head('anton'):B(.3,1.1,1.56);target=A.clone().lerp(B(.18,.62,.48),.41);
  pos=role==='denis'?B(-2.91,-2.14,1.55):B(2.42,-.75,1.54);lens=role==='denis'?38:35;
  pos.x+=mix(0,.13,ease);target.y+=.035*ease;}
 }else{throw Error('Для плана не задана постановка.');}
 cam.position.copy(pos);cam.fov=T.MathUtils.radToDeg(2*Math.atan((36/(16/9))/(2*lens)));cam.lookAt(target);cam.updateProjectionMatrix(); 
}
export async function createStage(canvas){
 if(!(canvas instanceof HTMLCanvasElement))throw TypeError('ожидался игровой canvas');
 // One real context for this canvas. The adapter label is diagnostic only;
 // even a software adapter renders full materials, shadows, meshes and native pixels.
 let renderer;
 try{renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:false,powerPreference:'high-performance',stencil:false});}
 catch(cause){throw Object.assign(Error('WebGL 2 недоступен.',{cause}),{code:'high-context'});}
 const gl=renderer.getContext(),inf=gl.getExtension('WEBGL_debug_renderer_info'),gpu=inf?gl.getParameter(inf.UNMASKED_RENDERER_WEBGL):'';
 const software=/swiftshader|llvmpipe|softpipe|software renderer|microsoft basic render driver/i.test(gpu);
 renderer.outputColorSpace=T.SRGBColorSpace;renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.03;
 renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;
 let camera=new T.PerspectiveCamera(32,16/9,.045,110),active=null,closed=false,serial=0;
 const loader=new GLTFLoader(),shadowTex=spotTexture(),worlds=new Map(),assets=new Map(),cards=new Map(),clips=new Map(),environments=new Map();
 let lastSize='',lastPose=-Infinity,previousWall=-Infinity,previousClip=null,frameCount=0;
 canvas.dataset.stageBackend=software?'software':'hardware';canvas.dataset.stageQuality='high';const qa=canvas.dataset.stageProfile==='1';let diagWall=-Infinity,poseMax=0,sendMax=0,pCt=0;
 function resize(){const w=Math.max(16,Math.round(canvas.clientWidth||canvas.width||1280)),h=Math.max(9,Math.round(canvas.clientHeight||canvas.height||720));const k=w+','+h;if(k===lastSize)return;lastSize=k;renderer.setPixelRatio(1);renderer.setSize(w,h,false);canvas.dataset.stageBuffer=canvas.width+'x'+canvas.height;camera.aspect=w/h;camera.updateProjectionMatrix();}
 function asset(raw,cacheKey){const url=safeURL(raw);const k=cacheKey||url;if(!assets.has(k)){
  const promise=fetch(url,{credentials:'same-origin',cache:'default'}).then(async r=>{if(!r.ok)throw Error('Не загружена геометрия: '+r.status);const data=await r.arrayBuffer();
  const g=await loader.parseAsync(data,'');
  function material(m){if(m.transparent&&m.name!=='clear_glass'){m.alphaTest=.31;m.transparent=false;m.depthWrite=true;}if(m.map)m.map.anisotropy=Math.min(8,renderer.capabilities.getMaxAnisotropy());return finishMaterial(m,true);}
  g.scene.traverse(n=>{if(n.isMesh){const convert=m=>{const out=material(m);return n.name==='pool_cover'||n.parent?.name==='pool_cover'?finishCoverMaterial(out):out;};n.material=Array.isArray(n.material)?n.material.map(convert):convert(n.material);}});return g.scene;}).catch(e=>{assets.delete(k);throw e;});
  assets.set(k,promise);} return assets.get(k);}
 async function card(raw){const u=safeURL(raw);if(!cards.has(u))cards.set(u,new T.TextureLoader().loadAsync(u).then(t=>{t.colorSpace=T.SRGBColorSpace;t.anisotropy=4;return t;}));return cards.get(u);}
 async function readTrack(raw,key){const u=safeURL(raw);key=key||u;if(!clips.has(key))clips.set(key,fetch(u,{credentials:'same-origin'}).then(async r=>{if(!r.ok)throw Error('Не загружена траектория: '+r.status);return readClip(await r.json(),curve);}).catch(e=>{clips.delete(key);throw e;}));return clips.get(key);}
 async function load(d){if(closed)throw Error('Постановка закрыта.');validateStageTicket(d);
 const key=worldKey(d);
 const setURL=d.modelUrl,setKey=d.modelKey;
 const actorAsset=x=>asset(x.modelUrl,x.modelKey);
 if(!worlds.has(key)){
  const promise=Promise.all([asset(setURL,setKey),d.dressing?actorAsset(d.dressing):null,d.surround?actorAsset(d.surround):null,...d.cast.map(actorAsset)]).then(([sc,dress,surround,...objs])=>{
    if(closed)throw Error('Постановка закрыта.');
    const outside=!isInteriorSet(d.set);if(!environments.has(outside))environments.set(outside,lightProbe(renderer,outside));
    const w=setupWorld(sc,objs.map((obj,i)=>[d.cast[i].role,obj]),d,shadowTex,environments.get(outside)?.texture,dress,surround);
    renderer.compile(w.scene,camera);return w;}).catch(e=>{worlds.delete(key);throw e;});
  worlds.set(key,promise);}
 const [w,c,clip,portraits]=await Promise.all([worlds.get(key),d.cardUrl?card(d.cardUrl):null,d.clipUrl?readTrack(d.clipUrl,d.clipKey):null,Promise.all((d.portraits||[]).map(async p=>[p.node,await card(p.photoUrl),p.atlas]))]);return [w,c,clip,portraits];}
 function draw(ms,ctx={}){if(!active||closed)return false;if(gl.isContextLost())throw Object.assign(Error('Потерян контекст WebGL 2.'),{code:'high-context-lost'});const {w,d,cardMap,clip}=active;let t=ms/1000,st=(ctx.sceneTimeMs??ms)/1000;const ct=clip?trackTime(clip,ms,ctx):0;
 // Animation keeps its authored cadence; the full-size frame is never silently downscaled.
 const stamp=ctx.waiting?ms+(ctx.idleMs||0):ms,wall=performance.now(),step=1000/30;
 if(!ctx.finalFrame&&previousClip===d&&stamp>=lastPose&&stamp-lastPose<step-.7&&wall-previousWall<250)return false;
 previousClip=d;lastPose=stamp;previousWall=wall;
 const pinches=clip?.props.get('sheet')?.edgePinch;
 const qaStart=qa?performance.now():0;resize();for(const a of Object.values(w.actors)){const m=(clip?block(clip,a.role,ct,footing,still):null)||motion(a.role,d.set,d.setup,t,st,d.variant);perform(a,m,ctx,t,clip?.clock==='take'?ct:st,d.setup,d.variant);if(!pinches)syncSubmittedPose(a);}
 if(w.paper.material.map!==cardMap){w.paper.material.map=cardMap;w.paper.material.color.set(cardMap?0xffffff:0xece7c9);w.paper.material.needsUpdate=true;}
 for(const it of w.portraitSurfaces.values())if(it.atlas&&it.atlas.refresh(ms))it.frame.map.needsUpdate=true;
 paperAndProps(w,d,t,st);if(clip){applyProps(w,clip,ct,T,B);
  if(pinches){const o=w.n.sheet.o;for(const p of pinches)refineReturnSheet(w.actors[p.actor],o,p.hand,p.x,ct);for(const a of Object.values(w.actors))syncSubmittedPose(a);}
  frameCamera(camera,clip,ct,T,B);}else cameraFor(camera,w,d,t,st);w.lightRig?.update(w);const beforeSubmit=qa?performance.now():0;renderer.render(w.scene,camera);if(gl.isContextLost())throw Object.assign(Error('Потерян контекст WebGL 2.'),{code:'high-context-lost'});if(qa){const ended=performance.now();poseMax=Math.max(poseMax,beforeSubmit-qaStart);sendMax=Math.max(sendMax,ended-beforeSubmit);pCt++;if(ended-diagWall>=2000){canvas.dataset.stagePoseMaxMs=poseMax.toFixed(2);canvas.dataset.stageSubmitMaxMs=sendMax.toFixed(2);canvas.dataset.stageSampleCount=String(pCt);diagWall=ended;poseMax=0;sendMax=0;pCt=0;}}frameCount++;if(frameCount===1||frameCount%10===0){canvas.dataset.stageFrameCount=String(frameCount);canvas.dataset.stageCalls=String(renderer.info.render.calls);canvas.dataset.stageTriangles=String(renderer.info.render.triangles);}return true;}
 return {contextLost:()=>!closed&&gl.isContextLost(),canRetainFrame:()=>!closed&&!gl.isContextLost()&&gl.drawingBufferWidth>0&&gl.drawingBufferHeight>0,preload:async d=>{await load(d);},prepare:async d=>{const token=++serial;const [w,cardMap,clip,portraits]=await load(d);if(token!==serial||closed)return;
 if(w.readingBox||d.set==='reading_hall')configureReadingBox(w,d.shotId);
 for(const [o,pos,q,sz,visible,m] of w.defaults){o.position.copy(pos);o.quaternion.copy(q);o.scale.copy(sz);o.visible=visible;if(m)for(let i=0;i<m.length;i++)o.morphTargetInfluences[i]=m[i];}
 // Shared geometry retains dark display material when a different shot/seat has
 // no authorisation. Only the selected screen is cloned; cached photo assets do
 // not themselves attach to world instances or get assigned in preload.
 for(const item of w.portraitSurfaces.values()){item.mesh.material=item.blank;item.atlas=null;if(item.frame){item.frame.dispose();item.frame=null;}}
 for(const [name,map,atlas] of portraits){if(!/^[a-z][a-z0-9_]{0,32}$/.test(name))throw Error('Неверная поверхность вставки.');
  let item=w.portraitSurfaces.get(name);if(!item){const o=w.scenery.getObjectByName(name);if(!o||!o.isMesh||Array.isArray(o.material))throw Error('Нет поверхности разрешённого портрета.');item={mesh:o,blank:o.material,frame:null};w.portraitSurfaces.set(name,item);}
  let c;if(atlas){item.atlas=archiveSurface(map.image,atlas);c=item.atlas.canvas;}
  else{c=document.createElement('canvas');c.width=640;c.height=400;const g=c.getContext('2d');g.fillStyle='#182328';g.fillRect(0,0,c.width,c.height);
   const a=map.image;const scale=Math.min((c.width-12)/a.width,(c.height-8)/a.height),wi=a.width*scale,hi=a.height*scale;g.drawImage(a,(c.width-wi)/2,(c.height-hi)/2,wi,hi);}
  const tex=new T.CanvasTexture(c);tex.flipY=false;tex.colorSpace=T.SRGBColorSpace;tex.anisotropy=4;item.frame=new T.MeshBasicMaterial({map:tex,color:0xe9efeb,toneMapped:!atlas});item.frame.addEventListener('dispose',()=>tex.dispose());item.mesh.material=item.frame;
 }
 for(const c of d.cast||[])if(w.actors[c.role])dressVisible(w.actors[c.role],clip?.actors.get(c.role)?.costume==='everyday'?'everyday':c.uniformTier);active={w,d,cardMap,clip};},draw,
 dispose(){closed=true;serial++;for(const p of worlds.values())p.then(w=>{releaseStationCopyAnnex(w.scenery);w.scene.getObjectByName('office-window-transmission')?.map?.dispose();for(const it of w.portraitSurfaces.values())it.frame?.dispose();w.scene.traverse(o=>{if(o.userData.rainOwnedGeometry)o.geometry.dispose();});w.readingBox?.dispose();w.aFitting?.dispose();w.serviceB?.dispose();w.paper.geometry.dispose();w.paper.material.dispose();for(const a of Object.values(w.actors)){a.shadow.geometry.dispose();a.shadow.material.dispose();}}).catch(()=>{});for(const p of assets.values())p.then(o=>o.traverse(n=>{if(n.isMesh){n.geometry.dispose();for(const m of [].concat(n.material)){for(const v of Object.values(m))if(v?.isTexture)v.dispose();m.dispose();}}})).catch(()=>{});for(const p of cards.values())p.then(t=>t.dispose()).catch(()=>{});worlds.clear();assets.clear();cards.clear();clips.clear();for(const env of environments.values())env.dispose();environments.clear();shadowTex.dispose();renderer.dispose();}}
}
