// Fixed local metre-space materials for one shared practical. No ticket, text,
// actor identity, event clock or external data is consumed by this module.
import * as T from './vendor/three.mjs';
const selected=id=>id==='E05.S06.P01'||id==='E05.S06.P02';
function noise(x,y,k=0){let a=Math.imul(x^k,0x27d4eb2d)+Math.imul(y,0x165667b1)|0;a=Math.imul(a^(a>>>13),0x85ebca6b);return ((a^(a>>>16))>>>0)/4294967296;}
function cloudy(x,y,k){
 const i=Math.floor(x),j=Math.floor(y),u=x-i,v=y-j,e=u*u*(3-2*u),f=v*v*(3-2*v);
 const a=noise(i,j,k)*(1-e)+noise(i+1,j,k)*e,b=noise(i,j+1,k)*(1-e)+noise(i+1,j+1,k)*e;return a*(1-f)+b*f;
}
function texture(data,n,srgb){
 const t=new T.DataTexture(data,n,n,T.RGBAFormat);t.colorSpace=srgb?T.SRGBColorSpace:T.NoColorSpace;
 t.wrapS=t.wrapT=T.RepeatWrapping;t.magFilter=T.LinearFilter;t.minFilter=T.LinearMipmapLinearFilter;t.generateMipmaps=true;t.anisotropy=4;t.needsUpdate=true;return t;
}
export function localMaps(){
 const n=256,p=new Uint8Array(4*n*n),tree=new Uint8Array(4*n*n);
 // A mottled short-fibre sheet, not a series of longitudinal wood stripes.
 for(let y=0;y<n;y++)for(let x=0;x<n;x++){
  const i=4*(y*n+x),l=cloudy(x/27,y/25,711),f=cloudy(x/2.1,y/1.35,39),v=201+24*l+16*f+12*(noise(x,y,7)-.5);
  p.set([v+5,v+2,v-3,255],i);
  const a=cloudy(x/7,y/10,93),b=cloudy(x/19,y/23,51),g=156+48*a+34*b;
  tree.set([g-4,g+5,g-13,(.68*a+.32*b)>.41?255:0],i);
 }
 // Embedded short pulp fibres; UV is projected in metres in this scene.
 for(let k=0;k<2650;k++){const x=Math.floor(noise(k,1)*n),y=Math.floor(noise(k,2)*n),w=1+Math.floor(noise(k,3)*5),a=2*Math.PI*noise(k,4),d=noise(k,5)>.49?19:-22;
  for(let j=0;j<w;j++){const i=4*(((y+Math.round(j*Math.sin(a))+n)%n)*n+(x+Math.round(j*Math.cos(a))+n)%n);for(let c=0;c<3;c++)p[i+c]=Math.max(0,Math.min(255,p[i+c]+d));}}
 return {paper:texture(p,n,true),foliage:texture(tree,n,true)};
}
export function configureReadingBox(w,shotId,allocate=localMaps){
 if(!selected(shotId)){w.readingBox?.dispose();w.readingBox=null;return;}
 if(w.readingBox)return;
 const maps=allocate(),changes=[],owned=new Map();
 function alter(m,kind,mesh){
  const key=kind+'|'+m.uuid+(kind==='paper'?'|'+mesh.geometry.uuid:'');if(owned.has(key))return owned.get(key);
  const a=m.clone();
  if(kind==='paper'){a.map=maps.paper;a.normalMap=null;a.roughnessMap=null;a.metalnessMap=null;a.roughness=.91;a.metalness=0;a.color.setHex(0xc5a17b);
   // Wear follows folded physical edges in metres, not every UV boundary.
   mesh.geometry.computeBoundingBox();const b=mesh.geometry.boundingBox;
   a.onBeforeCompile=shader=>{
    shader.uniforms.p52FoldLo={value:b.min};shader.uniforms.p52FoldHi={value:b.max};
    shader.vertexShader=shader.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 boxP;varying vec3 boxN;').replace('#include <begin_vertex>','#include <begin_vertex>\nboxP=position;boxN=abs(normal);');
    shader.fragmentShader=shader.fragmentShader.replace('#include <common>','#include <common>\nuniform vec3 p52FoldLo;uniform vec3 p52FoldHi;varying vec3 boxP;varying vec3 boxN;');
    shader.fragmentShader=shader.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
     vec3 bd=min(abs(boxP-p52FoldLo),abs(p52FoldHi-boxP))+step(vec3(.78),boxN)*2.;
     float d=min(bd.x,min(bd.y,bd.z)),mark=.55+.45*sin(dot(boxP,vec3(57.,39.,68.))+.4*sin(dot(boxP,vec3(113.,143.,141.))));
     float rub=(1.-smoothstep(.001,.011,d))*mark,crease=(1.-smoothstep(.0015,.0045,abs(d-.009)))*mark;
     diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.69,.50,.30),rub*.39)*(1.-.13*crease);`);
   };a.customProgramCacheKey=()=>'p52-reading-kraft-fold-v1';}
  else if(kind==='binding'||kind==='leaves'||kind==='wool'){
   // Stationary bound cloth and exposed page blocks. Antialias the physical
   // thread/page spacing at distance, avoiding flicker from distant shelves.
   a.roughness=kind==='binding'?.86:.94;a.metalness=0;
   a.onBeforeCompile=shader=>{
    shader.vertexShader=shader.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 bookP;').replace('#include <begin_vertex>','#include <begin_vertex>\nbookP=position;');
    const material=kind==='wool'?`
     float longNap=.5+.5*sin(dot(bookP,vec3(41.,31.,52.))+.84*sin(dot(bookP,vec3(22.,27.,51.))));
     vec3 textile=bookP*vec3(235.,270.,310.);float clear=1.-smoothstep(.15,.80,max(fwidth(textile.x),fwidth(textile.y)));
     float yarn=sin(textile.x*6.283+textile.z*2.)*cos(textile.y*6.283);
     diffuseColor.rgb*=.91+.14*longNap+.043*yarn*clear;`:kind==='binding'?`
     float weave=sin(bookP.x*1660.)*sin(bookP.y*1190.);
     float clear=1.-smoothstep(.20,1.6,max(fwidth(bookP.x)*270.,fwidth(bookP.y)*194.));
     float old=.5+.5*sin(dot(bookP,vec3(6.7,9.3,1.1))+1.4*sin(bookP.x*27.+bookP.y*3.1));
     float mottled=.5+.5*sin(bookP.x*89.+sin(bookP.y*33.+bookP.x*2.7));
     diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.39,.30,.21),.075+.13*old*mottled)*(.91+.10*old+.045*weave*clear);`:`
     float clear=1.-smoothstep(.13,1.1,fwidth(bookP.y)*168.);
     float leaves=.5+.5*sin(bookP.y*1057.+.4*sin(bookP.x*23.));
     diffuseColor.rgb*=.87+.09*sin(bookP.x*23.+bookP.y*17.)+.13*leaves*clear;`;
    shader.fragmentShader=shader.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 bookP;').replace('#include <color_fragment>','#include <color_fragment>\n'+material);
   };a.customProgramCacheKey=()=>'p52-reading-'+kind+'-v1';
  }
  else {a.map=maps.foliage;a.alphaTest=.44;a.alphaToCoverage=true;a.transparent=false;a.depthWrite=true;a.roughness=.86;a.metalness=0;}
  owned.set(key,a);return a;
 }
 for(const [name,kind,names] of [['return_box','paper',['kraft']],['box_lid','paper',['kraft']],['books','binding',['claret','ochre','charcoal','russet','cover','slate','pine']],['books','leaves',['pages']],['wool_coat','wool',['wool','claret']],['coat_pocket_l','wool',['wool','claret']],['coat_pocket_r','wool',['wool','claret']],['outside_depth','tree',['leaf','leaflit','leaffog']]]){
  w.scenery.getObjectByName(name)?.traverse(o=>{if(!o.isMesh)return;const original=o.material,m=Array.isArray(original)?original:[original];
   if(!m.some(x=>names.includes(x.name)))return;
   const a=m.map(x=>names.includes(x.name)?alter(x,kind,o):x);changes.push([o,original]);o.material=Array.isArray(original)?a:a[0];});
 }
 // Soft reflected window light off the return desk wall, not a headlamp.
 const fill=new T.PointLight(0xffe6c6,4.2,5.5,2);fill.position.set(-1.12,2.14,.42);w.scene.add(fill);
 w.readingBox={dispose(){for(let i=changes.length-1;i>=0;i--){const [o,m]=changes[i];o.material=m;}fill.removeFromParent();fill.dispose();
  for(const a of owned.values())a.dispose();maps.paper.dispose();maps.foliage.dispose();}};
}
