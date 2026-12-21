// Metric production rig check (no GL, no framebuffer/audio and not cinematic acceptance).
import fs from 'node:fs'; import path from 'node:path'; import {pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';
const root=path.resolve(process.argv[2]||'.'),vs=path.join(root,'assets/visual'),prefix=pathToFileURL(vs+'/').href,j=p=>JSON.parse(fs.readFileSync(path.join(root,p),'utf8'));
const T=await import(prefix+'vendor/three.mjs'),{GLTFLoader}=await import(prefix+'vendor/gltf.mjs'),{readClip,block,applyProps,frameCamera,sample}=await import(prefix+'motion.mjs');
const source=fs.readFileSync(path.join(vs,'stage.mjs'),'utf8').replace(/(['"])\.\//g,'$1'+prefix)+'\nexport {curve,footing,still,actorFrom,perform,dressVisible,B};';
const {curve,footing,still,actorFrom,perform,dressVisible,B,attachDressing}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
const cache=new Map();
async function model(p){if(!cache.has(p)){let b=fs.readFileSync(path.join(root,p)),n=b.readUInt32LE(12),doc=JSON.parse(b.subarray(20,20+n));
 delete doc.images;delete doc.textures;delete doc.samplers;
 for(const m of doc.materials||[])for(const md of [m,m.pbrMetallicRoughness||{}])for(const k of Object.keys(md))if(k.toLowerCase().includes('texture'))delete md[k];
 const js=Buffer.from(JSON.stringify(doc)),nl=(js.length+3)&~3,h=Buffer.alloc(20+nl,32);b.copy(h,0,0,20);h.writeUInt32LE(nl,12);js.copy(h,20);
 const out=Buffer.concat([h,b.subarray(20+n)]);out.writeUInt32LE(out.length,8);cache.set(p,(await new GLTFLoader().parseAsync(out.buffer.slice(out.byteOffset,out.byteOffset+out.byteLength),'')).scene);}
 return cache.get(p);}
const world=n=>n.getWorldPosition(new T.Vector3()),bl=v=>[v.x,-v.z,v.y].map(x=>+x.toFixed(3)),round=x=>Math.round(x*1e3)/1e3;
const palm=(a,s)=>world(a.bones['hand_'+s]).lerp(world(a.bones['middle_01_'+s]),.68);
const grants=j('art/units/E04.json').shots,dbg=process.env.M4_DEBUG,xtra=process.env.M4_VERBOSE;
let counts=0,totalGrip=0,rideHead=0,clearHandle=0,clearPage=0,pageWidth=Infinity,bad=[];
function check(n,detail){if(!n)bad.push(detail);}
function sourceVisible(obj,c){for(let o=obj;o;o=o.parent)if(!o.visible||(o.userData?.stageGrantOnly===true&&!c.props.has(o.name)))return false;return true;}
const blockers=[],near=[],subject=[];
for(const [i,sid] of ['E04.S04.P05','E04.S04.P06'].entries()){
 const row=grants[sid],sc=(await model(row.model)).clone(true),actors={},scene=new T.Scene(),cam=new T.PerspectiveCamera(42,16/9,.06,110);scene.add(sc,cam);
 const raw=j(row.clip);for(const person of row.cast){actors[person.role]=actorFrom(await model(person.model),person.role,new T.Texture());dressVisible(actors[person.role],'trainee');scene.add(actors[person.role].group);}
 if(row.dressing)attachDressing(sc,await model(row.dressing.model));
 const c=readClip(raw,curve),ctx={scenery:sc,actors,n:{}},ray=new T.Raycaster();
 const allTimes=Array.from(new Set([...Array(73)].map((_,v)=>v*.25).concat([12.35,12.43,12.65,12.96,13.42,13.78,14.84,15.43,15.68,16.35,17.16]))).sort((a,b)=>a-b);
 function occlusion(f,expect,includePeople=false){
  const vec=f.clone().sub(cam.position);ray.set(cam.position,vec.clone().normalize());ray.near=cam.near;ray.far=vec.length()-.017;
  const arr=[sc,...(includePeople?Object.values(actors).map(a=>a.mesh):[])];
  const hit=ray.intersectObjects(arr,true).find(h=>{if(!sourceVisible(h.object,c))return false;
   for(let p=h.object;p;p=p.parent)if(p===expect)return false;
   const m=Array.isArray(h.object.material)?h.object.material[h.face.materialIndex]:h.object.material;return !(m?.transparent&&m.opacity<.65);});
  return hit?hit.object.name:null;
 }
 for(const t of allTimes){
  for(const [role,a] of Object.entries(actors)){const v=block(c,role,t,footing,still);perform(a,v,{speaker:null,mouth:0},t,19+t,'measured','base');a.group.updateMatrixWorld(true);}
  applyProps(ctx,c,t,T,B);frameCamera(cam,c,t,T,B);scene.updateMatrixWorld(true);
  const old=actors.older,dau=actors.daughter,ve=actors.vera,van=sc.getObjectByName('e04_van'),door=sc.getObjectByName('e04_van_door'),canopy=sc.getObjectByName('e04_umbrella'),folder=sc.getObjectByName('e04_hall_folder');
  const hp=door.localToWorld(B(.435,.035,.650)),grab=palm(old,'l'),rod=canopy.localToWorld(B(-.013,0,-.073)),hand=palm(old,'r'),distance=cam.position.distanceTo(world(old.bones.head));
  const head=world(old.bones.head),pp=world(folder),d0=world(dau.bones.head),rr=round(rod.distanceTo(hand)),gg=round(hp.distanceTo(grab)),hpScreen=hp.clone().project(cam);
  const allowed=Object.entries(actors);for(const [n,b]of allowed){const nd=cam.position.distanceTo(world(b.bones.head));if(nd<.35)near.push([sid,t,n,round(nd)]);}
  if(!i&&t<=11.75){const uv=head.clone().project(cam), hit=occlusion(head,old.group);if(hit||Math.abs(uv.x)>.88||Math.abs(uv.y)>.85)subject.push([t,hit,round(uv.x),round(uv.y)]);}
  if(t<=11.95){check(rr<.055,[sid,'shaft/palm',t,rr]);}
  if(t>=12.43&&t<=13.78){check(gg<.065,[sid,'handle/palm',t,gg]);totalGrip++;if(!i){const oc=occlusion(hp,door);if(Math.abs(hpScreen.x)<.92&&Math.abs(hpScreen.y)<.91&&!oc)clearHandle++;else blockers.push([sid,'handle',t,oc,bl(hpScreen)]);}}
  if(t>=15.90){const roof=1.670;check(head.y+.10<roof,[sid,'roof/older',t,bl(head)]);rideHead++;}
  check(d0.y+.10<1.690,[sid,'roof/daughter',t,bl(d0)]);
  if(i&&t>=14.5&&t<=16.75){
   const printed=sc.getObjectByName('shelter_copy_insert'),pp=printed.localToWorld(B(0,0,.0165)),l=printed.localToWorld(B(-.088,0,.0165)),r=printed.localToWorld(B(.088,0,.0165)),p=pp.clone().project(cam),lp=l.clone().project(cam),rp=r.clone().project(cam),w=(rp.x-lp.x)*480;const oc=occlusion(pp,printed);
   pageWidth=Math.min(pageWidth,Math.abs(w));if(Math.abs(p.x)<.88&&Math.abs(p.y)<.75&&Math.abs(w)>118&&!oc)clearPage++;else blockers.push([sid,'page',t,oc,round(w),bl(p)]);
  }
  if(xtra&&(t%1===0||t===12.43||t===13.42||t===15.68)) console.log(sid,t,'rootsXY',bl(world(old.group)), 'head',bl(head),'daughterHead',bl(d0),'oldL',gg,'oldR',rr,'folder',bl(pp), 'cam-H',round(distance));
  counts++;
 }
}
if(!dbg){assert.equal(bad.length,0,JSON.stringify(bad.slice(0,15)));assert.equal(blockers.length,0,JSON.stringify(blockers));assert.equal(near.length,0,JSON.stringify(near));assert.equal(subject.length,0,JSON.stringify(subject));}
console.log(JSON.stringify({framesTested:counts,gripSamples:totalGrip,interiorCrownSamples:rideHead,visibleHandle:clearHandle,readablePage:clearPage,minimumSheetWidthAt960:round(pageWidth),bad:bad.slice(0,24),badCount:bad.length,blockers,near,subject}));
