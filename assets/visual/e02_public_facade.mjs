import * as T from './vendor/three.mjs';
// One finite, neutral dressing recipe. Both source names are the exterior
// architectural shells of set06, NOT an arbitrary lookup from a content field.
// Reuse the already authorised mesh/material/texture buffers, never another
// seat's URLs or dressing. No effect on sets without the explicit locator.
const marker='city_e02_s03_east_house_locator';
const parts=['ext_courtyard_rear_0','ext_courtyard_rear_1'];
// Two PUBLIC opaque door leaves on the receiving-square cut only. Keep the
// existing authored hinge, animation and visibility. Do not copy meshes from
// another seat or make an opening into a room which used to be obscured.
export function bindReceivingEntrance(scenery,extra) {
 if(!extra.getObjectByName('e02_receiving_architecture'))return false;
 const required=new Set(['lower','glass','trim','steel','darkmetal']);
 const pairs=['left','right'].map(side=>{
   const hinge=scenery.getObjectByName(side+'entry');
   const dressed=extra.getObjectByName('e02_receiving_'+side+'_leaf');
   if(!hinge?.isGroup||!dressed||hinge===dressed||!dressed.isGroup)throw Error('Неполная входная группа двора.');
   // Exactly the five neutral, solid parts of the old door; never hide a
   // dynamic label, role surface or neighbouring object.
   const old=hinge.children.slice(),seen=new Set(old.map(o=>o.material?.name));
   if(old.length!==5||seen.size!==5||[...required].some(k=>!seen.has(k))||
      old.some(o=>!o.isMesh||o.isSkinnedMesh||o.children.length))throw Error('Изменилась геометрия входной двери.');
   return {hinge,dressed,old};
 });
 for(const {hinge,dressed,old} of pairs){
  for(const q of old)q.visible=false;
  // Dressed geometry has the same metre-space hinge origin as the original.
  // Three.add reparents the fresh local clone, not the shared cached asset.
  hinge.add(dressed);
 }
 return true;
}
// Weather sits on the three measured solid returns, never across either
// opening, sign or intercom. Two static batches, no new shadow-casting lamp.
function arrivalWalls(scenery){
 const batches=[{pos:[],rgb:[],uv:[]},{pos:[],rgb:[],uv:[]}],color=new T.Color();
 function face(batch,v,hex,levels=null){
  color.setHex(hex);for(const n of [0,1,2,0,2,3]){
   const [x,y,z]=v[n],b=batches[batch],a=levels?levels[n]:1;
   b.pos.push(x,z,-y);b.uv.push((x+.73*y)/.78,z/.78);b.rgb.push(color.r*a,color.g*a,color.b*a);
  }
 }
 const front=(batch,x0,x1,y,z0,z1,col,levels=null)=>face(batch,[[x0,y,z0],[x1,y,z0],[x1,y,z1],[x0,y,z1]],col,levels);
 function block(batch,x,y,z,w,d,h,col){
  const v=Array.from({length:8},(_,k)=>[x+((k&1)-.5)*w,y+(((k>>1)&1)-.5)*d,z+(((k>>2)&1)-.5)*h]);
  for(const f of [[0,2,3,1],[4,5,7,6],[0,1,5,4],[1,3,7,5],[3,2,6,7],[2,0,4,6]])face(batch,f.map(i=>v[i]),col);
 }
 function pipe(x,y,z0,z1,r,col){
  const p=(j,z)=>[x+r*Math.cos(j*Math.PI/6),y+r*Math.sin(j*Math.PI/6),z];
  for(let j=0;j<12;j++)face(1,[p(j,z0),p(j+1,z0),p(j+1,z1),p(j,z1)],col);
 }
 const rand=(x,y)=>{let n=Math.imul(x+721,0x489efad)^Math.imul(y+313,0x2def8d49);n=Math.imul(n^(n>>>16),0x51d7348d);return ((n^(n>>>14))>>>0)/4294967296;};
 const plaster=(x,z)=>.84+.17*Math.min(1,(z-.695)*3)+.052*Math.sin(2.45*x+.13*z)+.039*Math.cos(8.7*x-.32*z);
 for(const [mid,w] of [[-3.71,2.38],[-.08,2.55],[3.66,2.48]]){
  const lo=mid-w/2+.012,hi=mid+w/2-.012;
  // Irregular limewash plus a damp band immediately over the porous course.
  const stops=[.695,.78,1.08,1.47,2.22,2.75,3.305],cols=Math.ceil(w/.20);
  for(let j=0;j<cols;j++)for(let k=0;k<stops.length-1;k++){
   const x0=lo+(hi-lo)*j/cols,x1=lo+(hi-lo)*(j+1)/cols,z0=stops[k],z1=stops[k+1];
   front(0,x0,x1,3.438,z0,z1,0x9eae9d,[plaster(x0,z0),plaster(x1,z0),plaster(x1,z1),plaster(x0,z1)]);
  }
  // Old ashlar base, not floating tiles: a recessed mortar bed, staggered
  // block edges and a narrow projecting stone coping. Shade follows courses.
  front(0,lo,hi,3.381,.059,.697,0x777367);
  const tones=[0x998b78,0xa59985,0x8e8779,0x99917d,0x958a79];
  for(let k=0;k<4;k++){
   const z=.062+k*.156;
   for(let j=-1;j<8;j++){
    const x0=Math.max(lo,lo+j*.49+(k%2)*.24),x1=Math.min(hi,lo+(j+1)*.49+(k%2)*.24);
    if(x1-x0<.04)continue;
    const r=rand(j+Math.round(mid*11),k);
    block(0,(x0+x1)/2,3.378-r*.002,z+.075,x1-x0-.007,.012,.150,tones[Math.floor(r*tones.length)]);
   }
  }
  block(0,mid,3.398,.700,w-.010,.110,.038,0xa4a491);
  // Hairline control joints are pressed just INTO the stucco (no shadows
  // across a doorway). Short reveal widths survive a high resolution shot.
  for(const u of [.31,.73])front(0,lo+(hi-lo)*u-.0024,lo+(hi-lo)*u+.0024,3.434,.725,3.30,0x879383);
 }
 // Galvanised rain leader hugs the centre solid pier and stays away from
 // both door swing arcs. Rolled collars, clamps and a low cast shoe.
 const x=-.634,y=3.352;
 pipe(x,y,.150,3.285,.043,0x677a73);
 for(const z of [.33,1.27,2.25,3.06]){
  pipe(x,y,z-.017,z+.018,.050,0x8b9488);
  block(1,x,3.384,z,.128,.097,.022,0x676f67);
 }
 pipe(x,3.343,.088,.207,.055,0x56635d);
 block(1,x,3.302,.083,.109,.138,.059,0x687067);
 front(1,x-.044,x+.044,3.231,.059,.103,0x39463d);
 const size=128,grain=new Uint8Array(size*size*4);
 for(let v=0;v<size;v++)for(let u=0;u<size;u++){
  const i=(u+v*size)*4,k=rand(u,v),n=220+27*k+5*Math.sin(2*Math.PI*u/size)*Math.cos(6*Math.PI*v/size)+(k>.987?9:0);
  grain.set([Math.min(255,n),Math.min(255,n+1),Math.min(255,n-1),255],i);
 }
 const map=new T.DataTexture(grain,size,size);map.colorSpace=T.SRGBColorSpace;
 map.wrapS=map.wrapT=T.RepeatWrapping;map.generateMipmaps=true;
 map.magFilter=T.LinearFilter;map.minFilter=T.LinearMipmapLinearFilter;map.needsUpdate=true;
 batches.forEach((b,i)=>{
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(b.pos,3));g.setAttribute('color',new T.Float32BufferAttribute(b.rgb,3));
  g.setAttribute('uv',new T.Float32BufferAttribute(b.uv,2));g.computeVertexNormals();g.computeBoundingSphere();
  const o=new T.Mesh(g,new T.MeshStandardMaterial({name:i?'arrival_zinc':'arrival_limewash',vertexColors:true,
   roughness:i?.57:.88,metalness:i?.39:0,map:i?null:map}));
  o.name=i?'set_arrival_downpipe':'set_arrival_masonry';scenery.add(o);
 });
}
// E02's early yard and its later departure are the SAME street. On the
// early, plain slab the truck turn, kerb runoff and iron access lid now tie
// the two visits together. The later shot has its own surveyed wearing
// course, water, cover and kerb: never overlay or replace that dressing.
function finishArrivalApron(scenery,extra){
 if(!extra.getObjectByName('city_far_pavement')&&!extra.getObjectByName('e02_private_elapsed')&&
    !extra.getObjectByName('e02_private_clock'))return false;
 if(scenery.getObjectByName('city_apron_wearing_course')||scenery.getObjectByName('set_arrival_iron'))return false;
 const road=scenery.getObjectByName('set_wet');
 if(!road?.isMesh||road.material?.name!=='wet'||!scenery.getObjectByName('leftentry')||!scenery.getObjectByName('rightentry'))return false;
 // A surveyed 16 m field, NOT scrolling / repeated screen-space noise.
 // It describes the soft, irregular edge of standing damp along each kerb,
 // the vehicle's two tyre-worn arcs, old tarmac and one saw-cut repair.
 const n=192,rgba=new Uint8Array(n*n*4),sat=v=>Math.min(1,Math.max(0,v));
 const verge=(x,y)=>Math.abs(y-(2.05+.048*x-.009*x*x));
 let seed=3187;
 for(let j=0;j<n;j++)for(let i=0;i<n;i++){
  const x=(i+.5)*16/n-8,y=(j+.5)*16/n-8,k=(j*n+i)*4;
  seed=(Math.imul(seed,1664525)+1013904223)>>>0;
  const grit=(seed/4294967296-.5);
  const wobble=.07*Math.sin(2.3*x+.7*y)+.045*Math.sin(x*5.7-y*2.9);
  const track=sat(1-Math.abs(verge(x,y)-.80+wobble*.46)/.20)*sat(1-Math.max(0,Math.abs(x)-3.4)/2.3);
  const edge=sat(1-Math.min(Math.abs(y+3.26),Math.abs(y-3.80))/(.55+.18*Math.sin(x*1.6)+wobble));
  const depression=sat(1-((x+1.6)/2.7)**2-((y+1.1-wobble)/.87)**2);
  const oldCut=Math.max(Math.abs(x+.25)-1.5,Math.abs(y+.6+.06*x)-.48);
  const tar=sat(1-Math.abs(oldCut+wobble*.48)/.12);
  const damp=sat(.12+.46*edge+.32*track+.55*depression+.095*Math.sin(.82*x-.64*y)+.10*Math.cos(1.09*y+x*.37)+.15*tar+.07*grit);
  rgba[k]=Math.round(250-42*damp-57*tar-10*track); // combined dirt / wear
  rgba[k+1]=Math.round(178-123*damp-32*tar+13*grit);
  rgba[k+2]=0;rgba[k+3]=255;
 }
 const profile=new T.DataTexture(rgba,n,n);profile.name='arrival-yard-damp';
 profile.channel=1;profile.generateMipmaps=true;profile.minFilter=T.LinearMipmapLinearFilter;profile.magFilter=T.LinearFilter;profile.needsUpdate=true;
 // No new slab layer. On the cloned 24-vertex mesh, uv1 selects metric
 // yard coordinates while uv0 and the already-authored micrograin survive.
 const geo=road.geometry.clone(),positions=geo.getAttribute('position'),uv=[];
 for(let i=0;i<positions.count;i++)uv.push((positions.getX(i)+8)/16,(-positions.getZ(i)+8)/16);
 geo.setAttribute('uv1',new T.Float32BufferAttribute(uv,2));road.geometry=geo;
 const old=road.material,mat=old.clone();mat.onBeforeCompile=old.onBeforeCompile;mat.customProgramCacheKey=old.customProgramCacheKey;
 mat.aoMap=mat.roughnessMap=profile;mat.aoMapIntensity=.85;mat.roughness=1;road.material=mat;
 // A single batched relief at the departure's original drain coordinates.
 // Rolled lip, alternating herringbone cast tread, four recessed bolts.
 // Top is just 4.7 mm above grade; no change to walking or hand targets.
 const xyz=[],colors=[],col=new T.Color(),cx=-.70,cy=-1.33;
 function solid(x,y,z,w,d,h,angle,hex){
  col.setHex(hex);const c=Math.cos(angle),s=Math.sin(angle);
  const v=Array.from({length:8},(_,k)=>{const a=((k&1)-.5)*w,b=(((k>>1)&1)-.5)*d;
   return [cx+x+a*c-b*s,z+(((k>>2)&1)-.5)*h,-(cy+y+a*s+b*c)];});
  for(const face of [[0,2,3,1],[4,5,7,6],[0,1,5,4],[1,3,7,5],[3,2,6,7],[2,0,4,6]])
   for(const k of [0,1,2,0,2,3]){xyz.push(...v[face[k]]);colors.push(col.r,col.g,col.b);}
 }
 solid(0,0,-.0052,.477,.289,.007,0,0x514f47);
 solid(0,0,-.0012,.441,.251,.005,0,0x272d29);
 solid(0,0,.0010,.426,.239,.004,0,0x525953);
 for(const side of [-1,1]){
  solid(0,side*.110,.0035,.40,.005,.002,0,0x788178);
  solid(side*.202,0,.0035,.005,.221,.002,0,0x717970);
  for(let i=-6;i<=6;i++)solid(i*.026,side*.052,.0036,.0048,.060,.0021,side*.42,0x758176);
  for(const dx of [-.182,.182])solid(dx,side*.085,.0036,.012,.012,.002,Math.PI/4,0x8c8f7e);
 }
 const mesh=new T.BufferGeometry();mesh.setAttribute('position',new T.Float32BufferAttribute(xyz,3));
 mesh.setAttribute('color',new T.Float32BufferAttribute(colors,3));mesh.computeVertexNormals();mesh.computeBoundingSphere();
 const cover=new T.Mesh(mesh,new T.MeshStandardMaterial({name:'arrival_cast_iron',vertexColors:true,metalness:.43,roughness:.58}));
 cover.name='set_arrival_iron';scenery.add(cover);arrivalWalls(scenery);return true;
}
export function instanceE02PublicFacade(scenery,extra){
 const arrival=finishArrivalApron(scenery,extra);
 if(bindReceivingEntrance(scenery,extra))return true;
 const anchor=extra.getObjectByName(marker);if(!anchor)return arrival;
 if(anchor.children.length)throw Error('Повторная сборка корпуса двора.');
 const shells=parts.map(name=>scenery.getObjectByName(name));
 if(shells.some(q=>!q?.isMesh||q.isSkinnedMesh||q.children.length||!q.geometry?.attributes?.position))throw Error('Не найдена нейтральная архитектура двора.');
 // The source exporter bakes these two neutral meshes into the original
 // courtyard's metre frame. Re-establish its common ground point before TRS.
 shells.forEach((source,i)=>{const copy=source.clone(false);copy.name='set_e02_s03_east_house_'+i;
  copy.position.x-=1.9;copy.position.y+=.05;copy.position.z+=17.1;anchor.add(copy);});
 const planted=extra.getObjectByName('city_e02_s03_yard_crowns');
 if(planted){const old=['set_leaf','set_leafhi'].map(n=>scenery.getObjectByName(n));if(old.some(q=>!q?.isMesh))throw Error('Не найдены четыре дерева двора.');
  for(const q of old)q.visible=false; // old solid crowns only, before defaults are recorded
 }
 return true;
}
