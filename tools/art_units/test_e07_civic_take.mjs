// CPU calibration for the actual role clips, cameras and original GLBs; not moving two-client audio playback.
import assert from 'node:assert/strict';import fs from 'node:fs'; import path from 'node:path'; import {pathToFileURL} from 'node:url';
const root=path.resolve(process.argv[2]||'.'),base=path.join(root,'assets/visual'),prefix=pathToFileURL(base+'/').href;
const T=await import(prefix+'vendor/three.mjs');const {GLTFLoader}=await import(prefix+'vendor/gltf.mjs');const {readClip,block,applyProps,frameCamera}=await import(prefix+'motion.mjs');
const source=fs.readFileSync(path.join(base,'stage.mjs'),'utf8').replace(/(['"])\.\//g,'$1'+prefix)+'\nexport {curve,footing,still,actorFrom,perform};';const {curve,footing,still,actorFrom,perform,attachDressing}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
const J=s=>JSON.parse(fs.readFileSync(path.join(root,s)));
async function clean(file){
 const raw=fs.readFileSync(path.join(root,file)),old=raw.readUInt32LE(12),j=JSON.parse(raw.subarray(20,20+old));delete j.images;delete j.textures;delete j.samplers;for(const m of j.materials||[])for(const v of [m,m.pbrMetallicRoughness||{}])for(const k of Object.keys(v))if(k.toLowerCase().includes('texture'))delete v[k];
 const s=Buffer.from(JSON.stringify(j)),n=(s.length+3)&~3,head=Buffer.alloc(20+n,32);raw.copy(head,0,0,20);head.writeUInt32LE(n,12);s.copy(head,20);const full=Buffer.concat([head,raw.subarray(20+old)]);full.writeUInt32LE(full.length,8);return (await new GLTFLoader().parseAsync(full.buffer.slice(full.byteOffset,full.byteOffset+full.byteLength),'')).scene;
}
const B=(x,y,z)=>new T.Vector3(x,z,-y),w=o=>o.getWorldPosition(new T.Vector3()),pal=(a,k)=>w(a.bones['hand_'+k]).lerp(w(a.bones['middle_01_'+k]),.68);
const grants=J('art/units/E07.json').shots,raw={};
for(const n of process.argv.slice(3).length?process.argv.slice(3):['01','02','05','06','07','08']){
 const g=grants['E07.S02.P'+n],r=raw[n]=J(g.clip),c=readClip(r,curve),scene=new T.Scene(),scenery=await clean(g.model),actors={};attachDressing(scenery,await clean(g.dressing.model));scene.add(scenery);
 for(const a of g.cast){actors[a.role]=actorFrom(await clean(a.model),a.role,new T.Texture());scene.add(actors[a.role].group);}
 scenery.traverse(o=>{if(o.userData?.stageGrantOnly===true)o.visible=false});const scenePoint={};
 const camera=new T.PerspectiveCamera(54,16/9,.075,100),ww={scenery,actors,n:{}},ray=new T.Raycaster();
 const state={seal:[],note:[],mirror:[],road:[],driver:[],clock:[],sign:[],tile:[],clearance:99};
 const node=k=>scenery.getObjectByName(k);
 const visible=(p,to)=>{let ndc=p.clone().project(camera),eye=w(camera),dir=p.clone().sub(eye);ray.set(eye,dir.clone().normalize());ray.near=camera.near;ray.far=dir.length()-.050;
  const hit=ray.intersectObjects(scenery.children,true).find(h=>{for(let obj=h.object;obj;obj=obj.parent)if(!obj.visible||obj===to)return false;return !h.object.material.transparent;});
  return [ndc.x,ndc.y,hit?.object?.name||null];};
 for(let i=0;i<=c.duration*8;i++){
  const t=i/8;
  for(const [k,a] of Object.entries(actors)){perform(a,block(c,k,t,footing,still),{speaker:null,mouth:0},t,t,'measured','base');a.group.updateWorldMatrix(true,true);}
  for(const id of c.props.keys())node(id).visible=true;
  applyProps(ww,c,t,T,B);frameCamera(camera,c,t,T,B);camera.updateMatrixWorld(true);scene.updateMatrixWorld(true);
  if(n==='01' || n==='02'){
   const seal=node('civic_wet_seal'),note=node('civic_card_note'),car=node('civic_wagon'),mir=node('civic_mirror'),driver=actors.gleb;
   if(t>=5.87&&t<=11.35)state.seal.push([t,pal(actors.denis,'r').distanceTo(seal.localToWorld(B(.10e-1,0,.012)))]);
   if(t>=9.38&&t<=12.20)state.note.push([t,pal(actors.lida,'r').distanceTo(note.localToWorld(B(.0,0,.012)))]);
   if(t>=4.5&&t<=5.69)state.mirror.push([t,...visible(mir.localToWorld(B(-1.06,.715,1.172)),mir)]);
   if(t>=1.55&&t<=5.69)state.road.push([t,...visible(car.localToWorld(B(.67,.70,.79)),car)]);
   const rh=pal(driver,'r'),lh=pal(driver,'l');state.driver.push([t,rh.distanceTo(car.localToWorld(B(-.39+.119,.718,1.004))),lh.distanceTo(car.localToWorld(B(-.39-.119,.718,1.004))),w(driver.bones.head).y]);
   assert(!Object.keys(r.props).some(x=>x.includes('hatch')));
  }
  else{
   const car=node('civic_wagon'),clock=node('civic_dash_reflect'),sign=node('civic_house_number'),tile=node('civic_wet_tile'),p=w(car);
   if(t>=3.65&&t<=5.4)state.clock.push([t,...visible(w(clock),clock)]);
   if(t>=9.65&&t<=13.8)state.sign.push([t,...visible(w(sign),sign)]);
   if(t>=2&&t<=4.2||t>=13&&t<=15.6)state.tile.push([t,...visible(w(tile),tile)]);
   for(const [name,a] of Object.entries(actors))if(name!=='gleb'){
    const v=w(a.group);
    const clearance=Math.max(Math.abs(v.x-p.x)-.96,Math.abs(v.z-p.z)-2.08);
    state.clearance=Math.min(state.clearance,clearance);
   }
  }
 }
 if(n==='01'||n==='02'){
  const maxima=o=>[...o].sort((a,b)=>b[1]-a[1])[0],inside=o=>o.filter(([t,x,y,hit])=>Math.abs(x)<.87&&Math.abs(y)<.86&&!hit);
  const stats={seal:maxima(state.seal),note:maxima(state.note),mir:inside(state.mirror).length,road:inside(state.road).length,right:maxima(state.driver),left:[...state.driver].sort((a,b)=>b[2]-a[2])[0],samples:state.driver.length};
  console.log(n,JSON.stringify(stats));if(!process.env.M5_NOTE_ONLY){assert(stats.seal[1]<.026,'seal contact');assert(stats.note[1]<.030,'note contact');assert(stats.right[1]<.045&&stats.left[2]<.045,'both hands steering');assert(stats.right[3]<1.46,'driver roof');if(n==='01')assert(stats.mir>=5,'mirror needs actual sightline');if(n==='02')assert(stats.road>=15,'outside camera view of moving vehicle');}
 }else{
  const area=(samples)=>samples.filter(([t,x,y,hit])=>Math.abs(x)<.87&&Math.abs(y)<.86&&!hit).length;
  const stats={clock:area(state.clock),sign:area(state.sign),tile:area(state.tile),clearance:state.clearance};
  console.log(n,JSON.stringify(stats));if(!process.env.M5_NOTE_ONLY){assert(stats.clearance>.24,'actor crossed a moving wagon');if(n==='05')assert(stats.clock>=6,'physical dashboard detail');if(n==='06')assert(stats.sign>=8,'other side civic placard');if(n==='08')assert(stats.tile>=8,'wet reflection');}
 }
}
if(raw['01']&&raw['02']){assert.deepEqual(raw['01'].actors,raw['02'].actors);assert.deepEqual(raw['01'].props,raw['02'].props);assert.notDeepEqual(raw['01'].camera,raw['02'].camera);}

for(const [x,y] of [['05','06'],['07','08']])if(raw[x]&&raw[y]){assert.deepEqual(raw[x].actors,raw[y].actors);assert.deepEqual(raw[x].props,raw[y].props);assert.notDeepEqual(raw[x].camera,raw[y].camera);}
for(const [x,y] of [['01','05'],['02','06'],['05','07'],['06','08']])if(raw[x]&&raw[y]){
 const a=raw[x],b=raw[y],delta=(x,y)=>Math.max(...x.map((v,i)=>Math.abs(v-y[i])));
 assert(delta(a.camera.at(-1).slice(1),b.camera[0].slice(1))<.0002);
 for(const [k,v] of Object.entries(a.actors)){
  assert(delta(v.root.at(-1).slice(1),b.actors[k].root[0].slice(1))<.0002,k+' root continuity at '+x);
  for(const s of ['l','r'])assert(delta(v.feet[s].at(-1).slice(1),b.actors[k].feet[s][0].slice(1))<.0002,k+' foot continuity at '+x);
 }
 for(const k of ['civic_wagon','civic_windows','civic_mirror','civic_wheel_fl','civic_wheel_rr','civic_wet_seal','civic_crate_a','civic_crate_b','civic_clock'])assert(delta(a.props[k].transform.at(-1).slice(1),b.props[k].transform[0].slice(1))<.001,k+' continuity at '+x);
}
