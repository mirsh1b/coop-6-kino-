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
 let c=exterior?[.16+.38*sky,.18+.44*sky,.20+.54*sky]:[.075+.13*sky,.082+.16*sky,.088+.17*sky];const mix=(s,a)=>{for(let k=0;k<3;k++)c[k]+=a[k]*s;};
 if(exterior){mix(horizon*.25,[1.25,1.02,.66]);mix(box(phi,lat,-1.62,.50,.23,.17,2),[5.6,4.35,2.88]);}
 else{mix(box(phi,lat,-.86,.32,.54,.31,12),[2.26,2.94,3.55]);mix(box(phi,lat,2.09,.42,.29,.12,8),[2.69,1.87,1.26]);mix(box(phi,lat,1.05,1.09,.92,.075,8),[1.45,1.58,1.45]);mix(horizon*.04,[.77,1.10,1.18]);}
 const idx=(j*w+i)*4;data[idx]=c[0];data[idx+1]=c[1];data[idx+2]=c[2];data[idx+3]=1;}}
 const t=new T.DataTexture(data,w,h,T.RGBAFormat,T.FloatType);t.colorSpace=T.LinearSRGBColorSpace;t.mapping=T.EquirectangularReflectionMapping;t.needsUpdate=true;
 const gen=new T.PMREMGenerator(renderer),rt=gen.fromEquirectangular(t);t.dispose();gen.dispose();return rt;
}
const meterMaterials={oak:1,veneer:1,plaster:2,lower:2,wall:2,tile:3,tilelight:3,tarmac:4,asphalt2:4,steel:5,darkmetal:5,seat:6,upholstery:6,wet:4,puddle:7};
const common=`varying vec3 vStageMeters;
float h52(vec2 p){vec3 a=fract(vec3(p.xyx)*vec3(.1031,.11369,.13787));a+=dot(a,a.yzx+19.19);return fract((a.x+a.y)*a.z);}
float n52(vec2 p){vec2 q=floor(p),u=fract(p);u*=u*(3.-2.*u);return mix(mix(h52(q),h52(q+vec2(1.,0.)),u.x),mix(h52(q+vec2(0.,1.)),h52(q+1.),u.x),u.y);}
float f52(vec2 p){return .57*n52(p)+.275*n52(p*2.03+6.11)+.155*n52(p*4.12-2.85);}
`;
// Apply physical scale to the consolidated environment geometry even where a
// bevel and a letter share UV coordinates. Untextured keys/labels remain crisp.
function grainMaterial(m,kind){const cache='p52-material-'+kind;
 m.customProgramCacheKey=()=>cache;
 m.onBeforeCompile=shader=>{
 shader.vertexShader='varying vec3 vStageMeters;\n'+shader.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\n vStageMeters=(modelMatrix*vec4(transformed,1.)).xyz;');
 shader.fragmentShader=common+shader.fragmentShader;let pattern='';
 if(kind===1)pattern=`vec2 ux=vStageMeters.xz*vec2(2.1,17.);float g=f52(ux+vec2(vStageMeters.y*.7,1.4));float grain=.5+.5*sin(ux.y*13.+vStageMeters.y*72.+3.7*g+2.6*f52(vStageMeters.xz*2.));float rings=smoothstep(.57,.98,grain);float strength=1.-smoothstep(.17,.55,max(fwidth(ux.x),fwidth(ux.y)));float stain=f52(vStageMeters.xz*2.9+23.8);diffuseColor.rgb*=mix(vec3(.74,.67,.59),vec3(1.20,1.19,1.15),stain*.63+(g*.54+rings*.22)*strength);p52R=.04+.14*(1.-grain)*strength;`;
 else if(kind===2)pattern=`vec2 ux=vec2(vStageMeters.x+vStageMeters.z,vStageMeters.y);float sm=f52(ux*2.9);float pores=f52(ux*94.);float grit=(pores-.5)*(1.-smoothstep(.003,.032,max(fwidth(ux.x),fwidth(ux.y))));diffuseColor.rgb*=.91+.14*sm+.135*grit;p52R=.11*(sm-.5);`;
 else if(kind===3||kind===4)pattern=`vec2 ux=vStageMeters.xz;float broad=f52(ux*2.3);vec2 cells=ux*${kind===3?'123.':'71.'};float chips=smoothstep(.68,.92,n52(cells));float keep=1.-smoothstep(.24,1.05,max(fwidth(cells.x),fwidth(cells.y)));float tinted=(chips-.19)*keep;diffuseColor.rgb*=.88+.20*broad;${kind===3?'diffuseColor.rgb+=vec3(.068,.056,.043)*tinted;':'diffuseColor.rgb+=vec3(.025,.025,.023)*tinted;'}p52R=(broad-.5)*.24+chips*.12*keep;`;
 else if(kind===5)pattern=`vec2 ux=vec2(vStageMeters.x+vStageMeters.z,vStageMeters.y);float br=n52(ux*vec2(18.,355.));float usegrain=1.-smoothstep(.001,.010,fwidth(ux.y));diffuseColor.rgb*=.95+.10*br*usegrain;p52R=.10*br*usegrain;`;
 else if(kind===6)pattern=`vec2 ux=vec2(vStageMeters.x+vStageMeters.z,vStageMeters.y+vStageMeters.z*.62);float v=n52(ux*150.);float seams=f52(ux*12.);diffuseColor.rgb*=.89+.15*seams+.055*v;p52R=v*.09;`;
 else pattern=`float v=f52(vStageMeters.xz*5.);diffuseColor.rgb*=.94+.10*v;p52R=(v-.5)*.13;`;
 shader.fragmentShader=shader.fragmentShader.replace('#include <color_fragment>','#include <color_fragment>\nfloat p52R=0.;\n'+pattern).replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=clamp(roughnessFactor+p52R,.075,1.);');
 };m.needsUpdate=true;
}
export function finishMaterial(m,isHigh){if(!m?.isMeshStandardMaterial)return m;const key=(m.name||'').toLowerCase();
 if(key==='clear_glass'){m.transparent=true;m.opacity=.13;m.depthWrite=false;m.alphaTest=0;m.side=T.DoubleSide;m.roughness=.16;return m;}
 if(!isHigh)return m;
 if(meterMaterials[key]&&!m.map)grainMaterial(m,meterMaterials[key]);
 if(/_skin$/.test(key)){m.roughness=m.roughnessMap?1:.64;m.metalness=0;m.envMapIntensity=.36;}
 else if(/low.poly/.test(key)){m.roughness=.165;m.metalness=0;m.envMapIntensity=1.;}
 else if(/^actor2[12]_hair_(cards|fiber|stubble)$/.test(key)){
  m.roughness=Math.max(.89,m.roughness);m.metalness=0;m.envMapIntensity=.205;
  if(key.endsWith('_cards')){m.alphaTest=key.startsWith('actor22_')?.16:.19;m.alphaToCoverage=true;}
  if(key.endsWith('_stubble')) m.alphaToCoverage=true;
 }
 else if(/ponytail|short0|braid|hair|eyebrow/.test(key)){m.roughness=.76;m.envMapIntensity=.50;}
 else if(/weave|suit|coat|tape|vest/.test(key)){m.roughness=.84;m.envMapIntensity=.42;}
 else if(/steel|alloy|foil|chrome/.test(key))m.envMapIntensity=1.15;
 else if(key==='glass'){m.roughness=.21;m.envMapIntensity=.91;}
 else m.envMapIntensity=.68;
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
