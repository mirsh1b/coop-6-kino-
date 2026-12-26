// Per-location practicals and their film-clock switches. No actor, grant, or scene cache.
import * as T from './vendor/three.mjs';
import {B} from './stage_space.mjs';
import {officeWindowMap,rockerLight,lightReturnRoom} from './look.mjs';

function addLight(parent,kind,color,intensity,pos,target){
 const light=kind==='dir'?new T.DirectionalLight(color,intensity):new T.PointLight(color,intensity,9,2);
 light.position.copy(B(...pos));parent.add(light);
 if(light.isDirectionalLight){light.target.position.copy(B(...target));parent.add(light.target);}
 return light;
}
export function sceneLights(scene,ext,environment,mood){
 if(mood==='inquiry'){lightReturnRoom(scene,environment);return;}
 if(mood==='blackout_court'){
  // Window/gate practicals are world-space KHR nodes in the authored High geometry.
  // Their visibility is evaluated from the film clock before every rendered frame.
  scene.background=new T.Color('#19252e');scene.fog=new T.FogExp2('#34434e',.029);
  if(environment){scene.environment=environment;scene.environmentIntensity=.27;}
  scene.add(new T.HemisphereLight(0xaecde5,0x746657,.52));
  const dusk=addLight(scene,'dir',0xc1dbef,.72,[-2.8,-4.9,8.5],[.6,4.35,1.05]);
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
  scene.add(new T.HemisphereLight(0xc0d7e3,0x817e70,.35));
  for(const [x,y] of [[-2.29,-3.95],[1.71,-.66],[-2.29,2.52],[1.71,5.86]]){
   const f=new T.SpotLight(0xffedd7,31,9,.81,.62,2);f.position.copy(B(x,y,3.07));f.target.position.copy(B(x*.18,y,.02));scene.add(f,f.target);
  }
  const sky=addLight(scene,'dir',0xc9dff2,1.04,[-1.11,-7.3,3.06],[.24,2.08,.72]);sky.castShadow=true;sky.shadow.mapSize.set(1536,1536);
  Object.assign(sky.shadow.camera,{left:-5.5,right:5.5,top:7,bottom:-7,near:.12,far:16});sky.shadow.normalBias=.008;sky.shadow.bias=-.0002;
  return;
 }
 if(mood==='e07_training'){
  scene.background=new T.Color('#505a52');scene.fog=null;if(environment){scene.environment=environment;scene.environmentIntensity=.25;}
  scene.add(new T.HemisphereLight(0xb9d3e2,0x806854,.38));
  addLight(scene,'point',0xffd7b2,10.0,[-2.25,.25,2.77]);
  addLight(scene,'point',0xffdbac,6.6,[2.24,2.76,2.74]);
  const daylight=addLight(scene,'dir',0xc6e1f4,1.32,[4.17,-1,2.65],[-1.2,2.2,1.36]);daylight.castShadow=true;daylight.shadow.mapSize.set(1536,1536);
  Object.assign(daylight.shadow.camera,{left:-4.4,right:4.4,top:4.4,bottom:-4.4,near:.1,far:14});daylight.shadow.normalBias=.008;daylight.shadow.bias=-.0002;
  const spill=new T.SpotLight(0xdce9e7,18,8,.35,.55,2);spill.position.copy(B(0,-1.46,2.61));spill.target.position.copy(B(0,4.07,1.97));scene.add(spill,spill.target);
  return;
 }
 if(mood==='contest_hall'){
  scene.background=new T.Color('#72796d');scene.fog=null;if(environment){scene.environment=environment;scene.environmentIntensity=.27;}
  scene.add(new T.HemisphereLight(0xbfd4e0,0x887b64,.43));
  const rain=addLight(scene,'dir',0xc0dcec,1.20,[6.81,-2.61,3.11],[-1.4,1.6,.81]);rain.castShadow=true;rain.shadow.mapSize.set(2048,2048);
  Object.assign(rain.shadow.camera,{left:-7.9,right:7.9,top:6.8,bottom:-7.1,near:.13,far:23});rain.shadow.normalBias=.008;rain.shadow.bias=-.0002;
  const front=new T.SpotLight(0xffdfaf,28,11,.70,.65,2);front.position.copy(B(.04,3.16,3.24));front.target.position.copy(B(0,5.01,1.17));scene.add(front,front.target);
  return;
 }
 if(mood==='reading_hall'){
  // Actual M1 east aperture lies at X=4.22. The stage must not inherit the
  // street fog, daylight horizon probe or head-mounted/camera-following lamps.
  scene.background=new T.Color('#65716d');scene.fog=null;if(environment){scene.environment=environment;scene.environmentIntensity=.30;}
  scene.add(new T.HemisphereLight(0xbfdbea,0x816b50,.39));
  const sun=addLight(scene,'dir',0xd3e7ed,1.36,[4.62,.73,3.8],[0,0,1.05]);
  sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);Object.assign(sun.shadow.camera,{left:-5.5,right:5.5,top:4.7,bottom:-4.7,near:.20,far:16});sun.shadow.normalBias=.007;sun.shadow.bias=-.00015;
  addLight(scene,'point',0xffc18a,8.2,[-2.83,-1.48,2.77]);addLight(scene,'point',0xffd59c,6.8,[-2.56,2.04,2.72]);
  const slot=new T.SpotLight(0xc5e1f4,27.0,12,.73,.60,2);slot.position.copy(B(4.62,.48,2.21));slot.target.position.copy(B(-.30,-.60,.79));scene.add(slot,slot.target);
  return;
 }
 if(mood==='night_duty'){
  scene.background=new T.Color('#18272d');if(environment){scene.environment=environment;scene.environmentIntensity=.17;}
  scene.add(new T.HemisphereLight(0xa7c5dd,0x5d4939,.29));
  const practicals=[];
  const mount=(colour,intens,pos,targ,spread=.55)=>{
   const spot=new T.SpotLight(colour,intens,8,spread,.64,2);spot.position.copy(B(...pos));spot.target.position.copy(B(...targ));
   spot.castShadow=true;spot.shadow.mapSize.set(1024,1024);spot.shadow.bias=-.00015;spot.shadow.normalBias=.003;spot.shadow.camera.near=.04;spot.shadow.camera.far=8;scene.add(spot,spot.target);practicals.push([spot,intens]);return spot;
  };
  mount(0xffbb78,9.1,[-3.13,2.53,1.22],[-2.08,3.37,.67]);
  mount(0xffd8a2,7.3,[-1.27,2.02,1.46],[-2.02,3.42,.74]);
  const ceiling=addLight(scene,'point',0xffd3a5,12,[-.62,.12,2.76]);practicals.push([ceiling,12]);const hall=addLight(scene,'point',0xaed0cd,2.9,[2.40,5.51,2.13]);practicals.push([hall,2.9]);
  // The travelling glass reflects the exterior regardless of the switch.
  addLight(scene,'dir',0x9dbfda,.48,[-2.35,5.05,3.1],[-1.3,1.40,1.1]);
  return {update(w){const rocker=w.n.e04_duty_switch?.o;if(!rocker)return;const amount=rockerLight(rocker.rotation.x);for(const [l,base] of practicals)l.intensity=base*amount;}};
 }
 if(mood==='rain_cabin'){
  // Seen from strictly inside the same parked car: warm near-field ceiling
  // practical, cool side-window transmission and a subdued dashboard bounce.
  scene.background=new T.Color('#263945');scene.fog=new T.FogExp2('#3f5460',.017);
  if(environment){scene.environment=environment;scene.environmentIntensity=.22;}
  scene.add(new T.HemisphereLight(0xaecfe5,0x78604a,.36));
  addLight(scene,'point',0xffcb91,.75,[-4.42,-3.03,1.30]);
  addLight(scene,'point',0x9fc8e3,2.65,[-4.02,-4.22,1.66]);
  addLight(scene,'point',0xffc18a,5.1,[-4.30,-1.05,1.82]);
  addLight(scene,'point',0xb7d9d4,.13,[-3.97,-3.34,.86]);
  return;
 }
 if(mood==='rain_street'){
  // One continuous world: cool reflected wet street, warm pharmacy and canopy.
  // Local lamps have finite range; nothing is attached to either film camera.
  scene.background=new T.Color('#263943');scene.fog=new T.FogExp2('#455864',.027);
  if(environment){scene.environment=environment;scene.environmentIntensity=.24;}
  scene.add(new T.HemisphereLight(0xaecadf,0x60584a,.46));
  const night=addLight(scene,'dir',0xb8d8ec,1.16,[.2,-4.7,7.8],[-1.85,1.90,1.15]);
  {night.castShadow=true;night.shadow.mapSize.set(1536,1536);Object.assign(night.shadow.camera,{left:-7,right:7,top:6,bottom:-6,near:.18,far:23});night.shadow.normalBias=.008;night.shadow.bias=-.00015;}
  addLight(scene,'point',0xffbb82,35,[-4.34,4.59,2.77]);
  addLight(scene,'point',0xffd59b,29,[-5.48,2.88,2.94]);
  addLight(scene,'point',0xa7d7e5,23,[4.96,-2.36,3.54]);
  addLight(scene,'point',0xffdeac,5.1,[-4.00,-3.12,1.79]);
  return;
 }


 scene.background=new T.Color(ext?'#a5b8c2':'#526267');scene.fog=ext?new T.FogExp2('#b8c2c3',.021):null;
 if(environment){scene.environment=environment;scene.environmentIntensity=ext?.47:.36;}
 // Distinct soft sources: amber front key, cold upper window, warm practical and
 // a long cool rim. Enough fill to see dark cloth without flattening eyelids.
 const sky=new T.HemisphereLight(ext?0xb1cfe6:0xc4dbe8,ext?0x8a7560:0x6d5b49,ext?.62:.35);scene.add(sky);
 const key=addLight(scene,'dir',ext?0xffd9af:0xffe6cd,ext?2.45:1.48,ext?[-5.8,-2.5,6.1]:[-3.17,1.56,3.42],[0,1.52,1.06]);
 {key.castShadow=true;key.shadow.mapSize.set(2048,2048);Object.assign(key.shadow.camera,{left:-4.8,right:4.8,top:4.5,bottom:-4.5,near:.15,far:23});key.shadow.normalBias=.009;key.shadow.bias=-.00016;key.shadow.radius=2.;}
 addLight(scene,'dir',ext?0xcde6f3:0xc1e1ff,ext?.77:.70,ext?[3.5,3.1,4.7]:[-.65,3.45,3.12],[0,1.28,1.18]);
 if(!ext){
  // The actual three-bay window is at y=3.58. Keep an unpatterned soft fill
  // for faces, and let this cooler source put locally motivated light beyond it.
  const source=new T.SpotLight(0xbcd9f4,46.0,11,0.70,.47,2);
  source.name='office-window-transmission';source.position.copy(B(-2.01,4.35,2.77));
  source.target.position.copy(B(-.65,.43,.73));source.map=officeWindowMap();
  scene.add(source,source.target);
 }
 if(!ext){addLight(scene,'point',0xffc78e,8.9,[2.52,5.63,2.1]);addLight(scene,'point',0xffdbb0,4.1,[1.95,-.53,2.73]);}
}
