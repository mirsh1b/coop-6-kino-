// E09 S05 actual camera/rig/prop and benign swept-prop checks; not moving two-client audio playback.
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
const grants=J('art/units/E09.json').shots,raw={};
for(const n of ['03','04','09','10']){
 const original=grants['E09.S05.P'+n],g=original.insideVeraCut?{...original,...original.insideVeraCut}:original,r=raw[n]=J(g.clip||g.performances.IV.clip),c=readClip(r,curve),scene=new T.Scene(),scenery=await clean(g.model),actors={};attachDressing(scenery,await clean(g.dressing.model));scene.add(scenery);
 for(const a of g.cast){actors[a.role]=actorFrom(await clean(a.model),a.role,new T.Texture());scene.add(actors[a.role].group);}
 const camera=new T.PerspectiveCamera(54,16/9,.05,110),ww={scenery,actors,n:{}},ray=new T.Raycaster(),o={clip:r.duration,samples:0,hand:[],light:[],exit:[],frame:[],clear:[]};
 const node=k=>scenery.getObjectByName(k);
 const visible=(p,to)=>{let ndc=p.clone().project(camera),eye=w(camera),dir=p.clone().sub(eye);ray.set(eye,dir.clone().normalize());ray.near=camera.near;ray.far=dir.length()-.05;
  const hit=ray.intersectObjects(scenery.children,true).find(h=>{for(let obj=h.object;obj;obj=obj.parent)if(!obj.visible||obj===to)return false;return !h.object.material.transparent;});
  return Math.abs(ndc.x)<.88&&Math.abs(ndc.y)<.86&&!hit;};
 for(let i=0;i<=c.duration*8;i++){
  const t=i/8;o.samples++;
  for(const [k,a] of Object.entries(actors)){perform(a,block(c,k,t,footing,still),{speaker:null,mouth:0},t,t,'measured','base');a.group.updateWorldMatrix(true,true);}
  for(const id of c.props.keys())node(id).visible=true;
  applyProps(ww,c,t,T,B);frameCamera(camera,c,t,T,B);camera.updateMatrixWorld(true);scene.updateMatrixWorld(true);
  const lamp=node('p09_exit_lamp'),fr=node('p09_exit_frame'),p=pal(actors.denis,'l'),floor=w(node('p09_exit_leaf'));
  if(r.duration===8&&t>=2&&t<=7.95||r.duration===10)o.light.push([t,p.distanceTo(lamp.localToWorld(B(0,.002,.105)))]);
  if(r.duration===8&&t>=4.95&&t<=8){const ad=pal(actors.vera,'l'),av=pal(actors.denis,'r');o.hand.push([t,ad.distanceTo(av),visible(ad.clone().lerp(av,.5))]);}
  if(r.duration===10&&t>=6.6&&t<=9.4){const ad=pal(actors.older,'l'),av=pal(actors.denis,'r');o.exit.push([t,ad.distanceTo(av),visible(ad.clone().lerp(av,.5)),visible(w(actors.older.bones.head))]);}
  if(r.duration===10&&t>=1.12&&t<=3){const top=fr.localToWorld(B(0,0,1.076));o.frame.push([t,top.distanceTo(floor),visible(top,fr)]);
   const bounds=new T.Box3().setFromObject(fr,true);
   for(const a of Object.values(actors)){
    const pos=w(a.group),dx=Math.max(bounds.min.x-pos.x,pos.x-bounds.max.x,0),dy=Math.max(bounds.min.z-pos.z,pos.z-bounds.max.z,0);
    o.clear.push([t,a.role,Math.hypot(dx,dy)]);
   }
  }
 }
 const mx=(list,index)=>[...list].sort((a,b)=>b[index]-a[index])[0]||null,mn=(list,index)=>[...list].sort((a,b)=>a[index]-b[index])[0]||null;
 const stats={samples:o.samples,lamp:mx(o.light,1),handClose:mn(o.hand,1),handVis:o.hand.filter(k=>k[2]).length,exitClose:mn(o.exit,1),exitVis:o.exit.filter(k=>k[2]||k[3]).length,frameHit:mn(o.frame,1),frameVis:o.frame.filter(k=>k[2]).length,frameClear:mn(o.clear,2)};
 console.log(n,JSON.stringify(stats));{
  assert(stats.lamp[1]<.032,'hand meets lantern');
  if(o.hand.length){assert(stats.handClose[1]<.072,'hands meet at open jamb');assert(stats.handVis>=3,'view of safe support');}
  if(o.exit.length)assert(stats.exitClose[1]<.092&&stats.exitVis>=4,'other side reaches living person');
  if(o.frame.length)assert(stats.frameHit[1]<.12&&stats.frameClear[2]>.23,'frame lands on paper clear of people');
 }
}
for(const [d,v] of [['04','03'],['10','09']]){assert.deepEqual(raw[d].actors,raw[v].actors);for(const k of Object.keys(raw[d].props).filter(x=>x.startsWith('p09_exit_')))assert.deepEqual(raw[d].props[k],raw[v].props[k]);assert(!('p09_inside_book' in raw[v].props));assert(!('p09_outside_sheet' in raw[d].props));assert.notDeepEqual(raw[d].camera,raw[v].camera);}
for(const pair of [['03','09'],['04','10']]){
 const [x,y]=pair,a=raw[x],b=raw[y],delta=(x,y)=>Math.max(...x.map((v,i)=>Math.abs(v-y[i])));
 assert(delta(a.camera.at(-1).slice(1),b.camera[0].slice(1))<.0002);
 for(const [k,v] of Object.entries(a.actors))if(b.actors[k]){
  assert(delta(v.root.at(-1).slice(1),b.actors[k].root[0].slice(1))<.0002);
  for(const s of ['l','r'])assert(delta(v.feet[s].at(-1).slice(1),b.actors[k].feet[s][0].slice(1))<.0002);
 }
}
