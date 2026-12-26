// Original cinematography: painted light sources and metre-space surface character.
// No sequence, role data, downloaded texture or silhouette is stored in this module.
import * as T from './vendor/three.mjs';
const sat=x=>Math.max(0,Math.min(1,x));
// A studio negative / two long windows / strip softbox. Values are linear
// radiance, not an image pasted behind the actors. Reflection varies by normal.
export function lightProbe(renderer,exterior){
 const w=256,h=128,data=new Float32Array(w*h*4);
 const box=(x,y,cx,cy,dx,dy,k)=>Math.exp(-Math.pow(Math.abs(x-cx)/dx,k)-Math.pow(Math.abs(y-cy)/dy,k));
 for(let j=0;j<h;j++){const v=(j+.5)/h,lat=(v-.5)*Math.PI;
 for(let i=0;i<w;i++){const u=(i+.5)/w,phi=(u-.5)*Math.PI*2,sky=sat(Math.sin(lat)*.65+.54),horizon=Math.exp(-Math.pow(lat/.24,2));
 let c=exterior?[.15+.36*sky,.17+.42*sky,.19+.51*sky]:[.070+.125*sky,.077+.15*sky,.082+.16*sky];const mix=(s,a)=>{for(let k=0;k<3;k++)c[k]+=a[k]*s;};
 if(exterior){mix(horizon*.25,[1.25,1.02,.66]);mix(box(phi,lat,-1.62,.50,.20,.14,2),[6.15,4.75,3.05]);}
 else{mix(box(phi,lat,-.86,.32,.54,.31,12),[2.26,2.94,3.55]);mix(box(phi,lat,2.09,.42,.29,.12,8),[2.95,2.02,1.34]);mix(box(phi,lat,1.05,1.09,.92,.075,8),[1.45,1.58,1.45]);mix(horizon*.04,[.77,1.10,1.18]);}
 const idx=(j*w+i)*4;data[idx]=c[0];data[idx+1]=c[1];data[idx+2]=c[2];data[idx+3]=1;}}
 const t=new T.DataTexture(data,w,h,T.RGBAFormat,T.FloatType);t.colorSpace=T.LinearSRGBColorSpace;t.mapping=T.EquirectangularReflectionMapping;t.needsUpdate=true;
 const gen=new T.PMREMGenerator(renderer),rt=gen.fromEquirectangular(t);t.dispose();gen.dispose();return rt;
}
const meterMaterials={oak:1,veneer:1,plaster:2,lower:2,wall:2,tile:3,tilelight:3,tarmac:4,asphalt2:4,steel:5,darkmetal:5,seat:6,upholstery:6,wet:4,puddle:7};
// Respect the different height scales authored for each real surface. These
// small lower bounds stay idempotent and preserve stronger material normals.
const reliefFloor=Object.freeze({oak:.40,veneer:.34,plaster:.30,lower:.24,wall:.32,paving:.35,yard_aggregate:.35,brick:.35,clinker_a:.35,clinker_b:.35,clinker_c:.35});
const common=`varying vec3 vStageMeters;
float h52(vec2 p){vec3 a=fract(vec3(p.xyx)*vec3(.1031,.11369,.13787));a+=dot(a,a.yzx+19.19);return fract((a.x+a.y)*a.z);}
float n52(vec2 p){vec2 q=floor(p),u=fract(p);u*=u*(3.-2.*u);return mix(mix(h52(q),h52(q+vec2(1.,0.)),u.x),mix(h52(q+vec2(0.,1.)),h52(q+1.),u.x),u.y);}
float f52(vec2 p){return .57*n52(p)+.275*n52(p*2.03+6.11)+.155*n52(p*4.12-2.85);}
// Metre-height relief, evaluated from the same material field as colour and
// roughness. Surface gradients are measured in view space and vanish at a
// degenerate derivative or subpixel frequency. No texture tap or extra pass.
vec3 surface52(vec3 eyePos,vec3 N,float height,float face){
 vec3 sx=dFdx(eyePos),sy=dFdy(eyePos),r1=cross(sy,N),r2=cross(N,sx);
 vec2 dH=vec2(dFdx(height),dFdy(height));
 float det=dot(sx,r1)*face,mag=abs(det);
 if(mag<1.e-10)return N;
 vec3 grad=sign(det)*(dH.x*r1+dH.y*r2);
 grad*=min(1.0,mag*.36/max(length(grad),1.e-10));
 return normalize(mag*N-grad);
}
`;
// Apply physical scale to the consolidated environment geometry even where a
// bevel and a letter share UV coordinates. Untextured keys/labels remain crisp.
function grainMaterial(m,kind){const cache='p52-material-'+kind;
 m.customProgramCacheKey=()=>cache;
 m.onBeforeCompile=shader=>{
 shader.vertexShader='varying vec3 vStageMeters;\n'+shader.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\n vStageMeters=(modelMatrix*vec4(transformed,1.)).xyz;');
 shader.fragmentShader=common+shader.fragmentShader;let pattern='';
 if(kind===1)pattern=`vec2 ux=vStageMeters.xz*vec2(2.1,17.);float g=f52(ux+vec2(vStageMeters.y*.7,1.4));float grain=.5+.5*sin(ux.y*13.+vStageMeters.y*72.+3.7*g+2.6*f52(vStageMeters.xz*2.));float rings=smoothstep(.57,.98,grain);float strength=1.-smoothstep(.17,.55,max(fwidth(ux.x),fwidth(ux.y)));float stain=f52(vStageMeters.xz*2.9+23.8);diffuseColor.rgb*=mix(vec3(.74,.67,.59),vec3(1.20,1.19,1.15),stain*.63+(g*.54+rings*.22)*strength);p52R=.04+.14*(1.-grain)*strength;p52Height=(g-.5)*.00050+(grain-.5)*.00016*strength;`;
 else if(kind===2)pattern=`vec2 ux=vec2(vStageMeters.x+vStageMeters.z,vStageMeters.y);float sm=f52(ux*2.9);float pores=f52(ux*94.);float grit=(pores-.5)*(1.-smoothstep(.003,.032,max(fwidth(ux.x),fwidth(ux.y))));diffuseColor.rgb*=.88+.20*sm+.15*grit;p52R=.12*(sm-.5);p52Height=.0014*(sm-.5)+.00040*grit;`;
 else if(kind===3||kind===4)pattern=`vec2 ux=vStageMeters.xz;float broad=f52(ux*2.3);vec2 cells=ux*${kind===3?'123.':'71.'};float chips=smoothstep(.68,.92,n52(cells));float keep=1.-smoothstep(.24,1.05,max(fwidth(cells.x),fwidth(cells.y)));float tinted=(chips-.19)*keep;diffuseColor.rgb*=.85+.24*broad;${kind===3?'diffuseColor.rgb+=vec3(.068,.056,.043)*tinted;':'diffuseColor.rgb+=vec3(.025,.025,.023)*tinted;'}p52R=(broad-.5)*.24+chips*.12*keep;p52Height=(broad-.5)*.0015+${kind===3?'.00024':'.00075'}*tinted;`;
 else if(kind===5)pattern=`vec2 ux=vec2(vStageMeters.x+vStageMeters.z,vStageMeters.y);float br=n52(ux*vec2(18.,355.));float usegrain=1.-smoothstep(.001,.010,fwidth(ux.y));diffuseColor.rgb*=.95+.10*br*usegrain;p52R=.10*br*usegrain;p52Height=(br-.5)*.00008*usegrain;`;
 else if(kind===6)pattern=`vec2 ux=vec2(vStageMeters.x+vStageMeters.z,vStageMeters.y+vStageMeters.z*.62);float v=n52(ux*150.);float seams=f52(ux*12.);float keep=1.-smoothstep(.20,.85,max(fwidth(ux.x*150.),fwidth(ux.y*150.)));diffuseColor.rgb*=.89+.15*seams+.055*(v-.5)*keep;p52R=(v-.5)*.09*keep;p52Height=(seams-.5)*.00050+(v-.5)*.00025*keep;`;
 else pattern=`float v=f52(vStageMeters.xz*5.);diffuseColor.rgb*=.94+.10*v;p52R=(v-.5)*.13;p52Height=(v-.5)*.00045;`;
 shader.fragmentShader=shader.fragmentShader.replace('#include <color_fragment>','#include <color_fragment>\nfloat p52R=0.;float p52Height=0.;\n'+pattern).replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=clamp(roughnessFactor+p52R,.075,1.);');
 // Keep true surface relief on timber, plaster and road, where the normal
 // variation catches directional light. Tile/metal/fabric/puddle remain the
 // simpler existing roughness shaders; no redundant per-pixel gradient.
 if(kind===1||kind===2||kind===4)shader.fragmentShader=shader.fragmentShader.replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\nnormal=surface52(-vViewPosition,normal,p52Height,faceDirection);');
 };m.needsUpdate=true;
}
export function finishMaterial(m,isHigh){if(!m?.isMeshStandardMaterial)return m;const key=(m.name||'').toLowerCase(),family=key.replace(/\.\d+$/,'');
 // This dome is already an atmospheric light field, not a sunlit wall.
 // Adding the distance fog/shadowed diffuse pass again erases cloud contrast.
 if(key==='air_haze_sky'&&m.map){
  m.fog=false;m.emissiveMap=m.map;m.emissive.setRGB(1,1,1);m.emissiveIntensity=.87;
  m.color.setRGB(0,0,0);m.envMapIntensity=0;return m;
 }
 if(key==='clear_glass'){m.transparent=true;m.opacity=.13;m.depthWrite=false;m.alphaTest=0;m.side=T.DoubleSide;m.roughness=.16;return m;}
 if(!isHigh)return m;
 if(Object.hasOwn(meterMaterials,family)&&!m.map&&!m.normalMap&&!m.bumpMap)grainMaterial(m,meterMaterials[family]);
 if(/_skin$/.test(key)){m.roughness=m.roughnessMap?1:.64;m.metalness=0;m.envMapIntensity=.46;}
 else if(/low.poly/.test(key)){m.roughness=.165;m.metalness=0;m.envMapIntensity=1.;}
 else if(/^actor2[12]_hair_(cards|fiber|stubble)$/.test(key)){
  m.roughness=Math.max(.89,m.roughness);m.metalness=0;m.envMapIntensity=.205;
  if(key.endsWith('_cards')){m.alphaTest=key.startsWith('actor22_')?.16:.19;m.alphaToCoverage=true;}
  if(key.endsWith('_stubble')) m.alphaToCoverage=true;
 }
 else if(/ponytail|short0|braid|hair|eyebrow/.test(key)){m.roughness=.76;m.envMapIntensity=.50;}
 else if(/wax shell|wax storm/.test(key)){m.roughness=m.roughnessMap?1:Math.min(.62,Math.max(.42,m.roughness));m.envMapIntensity=.72;}
 else if(/weave|suit|coat|tape|vest|serge|canvas|upholstery|webbing/.test(key)){m.roughness=m.roughnessMap?1:Math.max(.82,m.roughness);m.envMapIntensity=.39;}
 else if(/steel|stainless|alloy|foil|chrome|zinc/.test(key)){m.envMapIntensity=1.25;}
 else if(/darkmetal/.test(key))m.envMapIntensity=1.08;
 else if(family==='puddle'){m.envMapIntensity=1.30;if(!m.roughnessMap)m.roughness=Math.max(.10,Math.min(.18,m.roughness));}
 else if(family==='wet'||key==='rain_film'){m.envMapIntensity=1.19;if(!m.roughnessMap)m.roughness=Math.max(.25,Math.min(.40,m.roughness));}
 else if(/rubber|tyres|asphalt|tarmac/.test(key))m.envMapIntensity=.36;
 else if(key==='glass'){m.roughness=.21;m.envMapIntensity=.96;}
 else m.envMapIntensity=.68;
 let floor=Object.hasOwn(reliefFloor,family)?reliefFloor[family]:0;
 if(/_skin$/.test(key))floor=.52;
 else if(/weave|suit|coat|vest|serge|canvas/.test(key))floor=.70;
 if(m.normalMap&&floor){
  const boost=v=>Math.sign(v)*Math.max(Math.abs(v),floor);
  m.normalScale.set(boost(m.normalScale.x),boost(m.normalScale.y));
 }
 return m;
}

// Window transmission in lens-independent coordinates. Both screens see the
// same aperture. Four rounded panes, weathered vertical mullions and soft blind
// shadows fall with distance instead of being painted on an actor or a wall.
export function officeWindowMap(size=128){
 const data=new Uint8Array(size*size*4),edge=(x,w)=>{const a=Math.max(0,Math.min(1,x/w));return a*a*(3-2*a);};
 for(let y=0;y<size;y++)for(let x=0;x<size;x++){
  const u=(x+.5)/size,v=(y+.5)/size;
  const frame=edge(.473-Math.abs(u-.5),.055)*edge(.374-Math.abs(v-.5),.065);
  const post=Math.min(...[.255,.50,.745].map(a=>Math.abs(u-a)));
  const cross=edge(Math.abs(v-.635)-.006,.032),bar=.27+.73*edge(post-.009,.023);
  const blind=.82+.18*edge(Math.abs(Math.sin((v+u*.026)*6*Math.PI))-.05,.42);
  const pass=frame*bar*(.47+.53*cross)*blind,o=(y*size+x)*4;
  data[o]=data[o+1]=data[o+2]=Math.round(255*pass);data[o+3]=255;
 }
 const tex=new T.DataTexture(data,size,size,T.RGBAFormat,T.UnsignedByteType);tex.minFilter=T.LinearFilter;tex.magFilter=T.LinearFilter;tex.needsUpdate=true;return tex;
}

// Weathered coated textile, distinct from the glossy inflatable items that use
// the same two source pigments. Evaluated in metres; the fine warp fades below
// a screen pixel instead of sparkling when the camera moves.
export function finishCoverMaterial(source){
 if(!source?.isMeshStandardMaterial)return source;
 const m=source.clone(),stripe=m.name==='pool2';m.name+= '_coated_cloth';m.color.set(stripe?0x648f94:0x426f78);m.roughness=.82;m.metalness=.015;m.envMapIntensity=.49;
 m.customProgramCacheKey=()=> 'p52-coated-cloth-2';m.onBeforeCompile=shader=>{
 shader.vertexShader=shader.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vStageMeters;').replace('#include <begin_vertex>','#include <begin_vertex>\nvStageMeters=(modelMatrix*vec4(position,1.)).xyz;');
 shader.fragmentShader=shader.fragmentShader.replace('#include <common>','#include <common>\n'+common);
 const tint=`vec2 uv=vStageMeters.xz;float faded=f52(uv*vec2(2.7,3.8)+2.5);
 float broad=sin(uv.y*23.+f52(uv*5.)*2.9)*.5+.5;vec2 freq=uv*vec2(285.,235.);
 float clear=1.-smoothstep(.22,.80,max(fwidth(freq.x),fwidth(freq.y)));float yarn=cos(freq.x*6.283)*cos(freq.y*6.283)*clear;
 diffuseColor.rgb*=.72+.35*faded+.105*broad+.044*yarn;diffuseColor.rgb+=vec3(.010,.008,.004)*smoothstep(.55,.78,faded);`;
 shader.fragmentShader=shader.fragmentShader.replace('#include <color_fragment>','#include <color_fragment>\n'+tint).replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=clamp(roughnessFactor+(.5-broad)*.14-yarn*.05,.62,.94);');
 };m.needsUpdate=true;return m;
}

// Physical rocker, from the authored open angle in radians. A dim street
// reflection survives; no FPS/camera local clock is used for the projection.
export function rockerLight(angle){const f=Math.max(0,Math.min(1,(Math.abs(angle)-.055)/.20));return 1-.95*f*f*(3-2*f);}

// Two return rooms share one aperture and real fittings, not a directional outdoor sun.
// Coordinates in Blender metres. Every light is fixed to a physical architectural
// feature rather than a lens, performer or story condition; no choice data here.
export function lightReturnRoom(scene,env){
 const put=(o,p)=>{o.position.set(p[0],p[2],-p[1]);scene.add(o);return o;};
 scene.background=new T.Color('#525d5d');scene.fog=null;
 if(env){scene.environment=env;scene.environmentIntensity=.30;}
 const hemi=new T.HemisphereLight(0xd0dde0,0x927c65,.54);hemi.name='return-indirect';scene.add(hemi);
 const spot=(id,col,power,range,angle,pos,to,shadow=false)=>{
   const l=new T.SpotLight(col,power,range,angle,.65,2);l.name=id;put(l,pos);put(l.target,to);
   if(shadow){l.castShadow=true;l.shadow.mapSize.set(1024,1024);l.shadow.bias=-.00015;l.shadow.normalBias=.0025;l.shadow.camera.near=.085;l.shadow.camera.far=range;}
 };
 spot('return-desk-diffuser',0xffe6c6,19,6,1.12,[0,-.55,2.917],[.02,.52,.84],true);
 spot('return-back-diffuser',0xf3edda,12,5,1.07,[.68,1.47,2.917],[.37,1.85,.56]);
 spot('return-gallery-diffuser',0xc7d8df,24,7,1.0,[-1.16,4.93,2.917],[-1.37,6.51,1.05]);
 // Short-range diffuse transmission at the actual opening. A second cold floor
 // bounce would flatten both faces; the warm key and the window are independent.
 spot('return-glazing-fill',0xc0d9eb,13,6,.83,[-1.23,2.62,1.94],[-.12,.18,.97],true);
}
// Reflection probes should approximate the physical volume, not the filename.
export function isInteriorSet(key){return ['office','rain_cabin','night_duty','reading_hall','contest_hall','e07_training','e07_garage','inquiry'].includes(key);}

// E07's live classroom has a long, close over-shoulder view. Unlike the
// adjoining jacket, its real patrol yoke shipped as a single colour with
// neither cloth grain nor a collar-to-sleeve seam. This edit is bound only
// to the actual performers in that room. No archive or shared GLB changes.
export function fitTrainingYokes(actors){
 const pieces=[];
 for(const role of ['denis','vera']){
  const a=actors[role];if(!a)continue;
  const yoke=a.mesh.getObjectByName('Kit_patrol_Coach_yoke'),jacket=a.mesh.getObjectByName('Kit_patrol_Jacket');
  if(!yoke?.isSkinnedMesh||!jacket?.isSkinnedMesh||!jacket.material.map||!jacket.material.normalMap)continue;
  const original=yoke.geometry,originalMat=yoke.material;
  const geometry=original.clone(),p=geometry.getAttribute('position'),n=geometry.getAttribute('normal');
  geometry.computeBoundingBox();const b=geometry.boundingBox,X=Math.max(-b.min.x,b.max.x),Y=b.min.y,R=b.max.y-Y;
  const smooth=(x,l,h)=>{const u=Math.max(0,Math.min(1,(x-l)/(h-l)));return u*u*(3-2*u);};
  function height(x,y,z){
   const u=Math.abs(x)/X,v=(y-Y)/R;
   const mask=smooth(u,.30,.57)*(1-smooth(u,.945,1.005))*smooth(v,.045,.24)*(1-smooth(v,.916,1.0));
   // Long narrow cap folds disperse from the armhole, changing direction
   // across front/back rather than applying a sine wave to the whole body.
   const k=(y-Y)-R*(.40+.25*(u-.5))+.17*z+.007*Math.sign(x);
   const roll=(center,width,amplitude)=>amplitude*Math.exp(-(((k-center)/width)**2));
   return mask*(roll(0,.012,.00220)+roll(.044+.06*z,.014,.00163)+roll(.082-.05*z,.012,.00094));
  }
  const pos=new T.Vector3(),normal=new T.Vector3(),grad=new T.Vector3(),e=.00035;
  for(let i=0;i<p.count;i++){
   pos.fromBufferAttribute(p,i);normal.fromBufferAttribute(n,i).normalize();
   const{x,y,z}=pos,dist=height(x,y,z);
   // Outward only: do not tuck the shoulder inside the jacket or change
   // any rig weight, joint, cuff, hand contact or character dimensions.
   if(dist>1e-8){
    grad.set((height(x+e,y,z)-height(x-e,y,z))/(2*e),(height(x,y+e,z)-height(x,y-e,z))/(2*e),(height(x,y,z+e)-height(x,y,z-e))/(2*e));
    grad.addScaledVector(normal,-grad.dot(normal));pos.addScaledVector(normal,dist);normal.sub(grad).normalize();
    p.setXYZ(i,pos.x,pos.y,pos.z);n.setXYZ(i,normal.x,normal.y,normal.z);
   }
  }
  geometry.computeBoundingBox();geometry.computeBoundingSphere();
  const mat=originalMat.clone();mat.name='Classroom patrol shoulder serge';mat.map=jacket.material.map;mat.normalMap=jacket.material.normalMap;
  mat.roughnessMap=jacket.material.roughnessMap||null;mat.normalScale.set(.66,.66);
  mat.color.setRGB(1.37,1.31,1.24);mat.roughness=.94;mat.metalness=0;mat.envMapIntensity=.38;
  // Two rows of restrained topstitch, anchored to the rest cloth. Coverage
  // is filtered by screen derivatives to avoid flicker in the wider camera.
  mat.customProgramCacheKey=()=>'p52-e07-local-yoke-v1';
  mat.onBeforeCompile=shader=>{
   shader.uniforms.p52YokeSize={value:new T.Vector3(X,Y,R)};
   shader.vertexShader='varying vec3 vP52Yoke;\n'+shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n vP52Yoke=position;');
   shader.fragmentShader='varying vec3 vP52Yoke;uniform vec3 p52YokeSize;\n'+shader.fragmentShader;
   shader.fragmentShader=shader.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
      float yU=abs(vP52Yoke.x)/p52YokeSize.x;
      float yEdge=vP52Yoke.y-p52YokeSize.y-p52YokeSize.z*(.32+.41*yU)+.20*vP52Yoke.z;
      float yMask=smoothstep(.22,.44,yU)*(1.-smoothstep(.93,1.,yU));
      float fw=max(.00020,fwidth(yEdge)),ru=1.-smoothstep(.0008,.0023+fw,abs(yEdge));
      float twin=min(abs(yEdge-.0033),abs(yEdge+.0033));
      float stitch=(1.-smoothstep(.00035,.00068+fw,twin))*(.36+.64*smoothstep(-.4,.4,sin(vP52Yoke.x*1440.+vP52Yoke.z*370.)));
      diffuseColor.rgb*=1.-.26*ru*yMask;diffuseColor.rgb+=vec3(.029,.031,.030)*stitch*yMask;
   `);
  };
  yoke.geometry=geometry;yoke.material=mat;pieces.push({yoke,geometry,mat,original,originalMat});
 }
 return pieces.length?{pieces:pieces.length,dispose(){for(const q of pieces){q.yoke.geometry=q.original;q.yoke.material=q.originalMat;q.geometry.dispose();q.mat.dispose();}pieces.length=0;}}:null;
}
