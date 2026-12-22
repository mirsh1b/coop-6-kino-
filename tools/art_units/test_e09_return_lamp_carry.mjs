// Actual High rigs, props and perspective frusta; not a Chromium or listening test.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const root=path.resolve(process.argv[2]||'.'), kind=process.argv[3]||'loss';
const prefix=pathToFileURL(path.join(root,'assets/visual')+'/').href;
const T=await import(prefix+'vendor/three.mjs');
const {GLTFLoader}=await import(prefix+'vendor/gltf.mjs');
const {readClip,block,applyProps,frameCamera}=await import(prefix+'motion.mjs');
const stage=fs.readFileSync(path.join(root,'assets/visual/stage.mjs'),'utf8').replace(/(['"])\.\//g,'$1'+prefix)+'\nexport {curve,footing,still,actorFrom,perform,dressVisible};';
const {curve,footing,still,actorFrom,perform,dressVisible,attachDressing}=await import('data:text/javascript;base64,'+Buffer.from(stage).toString('base64'));
const J=s=>JSON.parse(fs.readFileSync(path.join(root,s)));
const unit=J('art/units/E09.json').shots;
const modelCache=new Map();
async function clean(file){
 if(!modelCache.has(file)){
  const raw=fs.readFileSync(path.join(root,file)), old=raw.readUInt32LE(12);
  const doc=JSON.parse(raw.subarray(20,20+old));delete doc.images;delete doc.textures;delete doc.samplers;
  for(const m of doc.materials||[])for(const v of [m,m.pbrMetallicRoughness||{}])for(const k of Object.keys(v))if(k.toLowerCase().includes('texture'))delete v[k];
  const s=Buffer.from(JSON.stringify(doc)),n=(s.length+3)&~3,h=Buffer.alloc(20+n,32);raw.copy(h,0,0,20);h.writeUInt32LE(n,12);s.copy(h,20);
  const full=Buffer.concat([h,raw.subarray(20+old)]);full.writeUInt32LE(full.length,8);
  modelCache.set(file,full.buffer.slice(full.byteOffset,full.byteOffset+full.byteLength));
 }
 return (await new GLTFLoader().parseAsync(modelCache.get(file),'')).scene;
}
const B=(x,y,z)=>new T.Vector3(x,z,-y),w=o=>o.getWorldPosition(new T.Vector3());
const nums=process.argv.slice(3).filter(a=>a!=='--wound').map(Number),stats=[];
for(const n of nums) for(const inside of ['denis','vera']){
 const role=inside==='vera'?'denis':'vera',g=unit['E09.S06.P'+String(n).padStart(2,'0')],raw=J(g[process.argv.includes('--wound')?'woundLampReturn':'lossLampReturn'][inside]),cl=readClip(raw,curve);
 const scene=new T.Scene(),rm=await clean(g.model);attachDressing(rm,await clean(g.dressing.model));scene.add(rm);
 const a=actorFrom(await clean(g.cast.find(x=>x.role===role).model),role,new T.Texture());dressVisible(a,'elite');scene.add(a.group);
 const lamp=rm.getObjectByName('p09_exit_lamp'),dock=rm.getObjectByName('portable_lamp_dock'),wr={scenery:rm,n:{},actors:{[role]:a}},cam=new T.PerspectiveCamera(42,16/9,.06,110);
 let maxContact=0,maxDock=0,frames=0;
 for(let i=0;i<=200;i++){
  const t=i/20;perform(a,block(cl,role,t,footing,still),{},t,t,'measured','L');applyProps(wr,cl,t,T,B);frameCamera(cam,cl,t,T,B);scene.updateMatrixWorld(true);
  if(t<=4.28){const palm=w(a.bones.hand_l).lerp(w(a.bones.middle_01_l),.68),grip=lamp.localToWorld(B(0,.002,.105));maxContact=Math.max(maxContact,grip.distanceTo(palm));frames++;}
  if(t>=4.28){const j=new T.Box3().setFromObject(lamp,true),k=new T.Box3().setFromObject(dock,true);maxDock=Math.max(maxDock,Math.abs(j.min.y-k.max.y));}
 }
 stats.push({n,inside,role,frames,maxContactMm:Math.round(maxContact*1e5)/100,maxDockMm:Math.round(maxDock*1e5)/100});
}console.log(JSON.stringify(stats));for(const e of stats){assert(e.maxContactMm<25);assert(e.maxDockMm<1.6);}
