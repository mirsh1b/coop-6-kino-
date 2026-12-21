// Offline production-rig check. The GLTF decoder skips only image decoding;
// bone coordinates, skinning, arm solver, set geometry and authorized clip are unmodified.
import assert from 'node:assert/strict';import fs from 'node:fs'; import path from 'node:path'; import {pathToFileURL} from 'node:url';
const vs=path.resolve('assets/visual'),prefix=pathToFileURL(vs+'/').href;
const T=await import(prefix+'vendor/three.mjs');const {GLTFLoader}=await import(prefix+'vendor/gltf.mjs');const {readClip,block}=await import(prefix+'motion.mjs');
const source=fs.readFileSync(path.join(vs,'stage.mjs'),'utf8').replace(/(['"])\.\//g,'$1'+prefix)+'\nexport {curve,footing,still,actorFrom,perform,B};';const {curve,footing,still,actorFrom,perform,B}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
async function clean(name){
 const raw=fs.readFileSync(path.join(vs,name+'.glb'));const old=raw.readUInt32LE(12);const j=JSON.parse(raw.subarray(20,20+old));delete j.images;delete j.textures;delete j.samplers;for(const m of j.materials||[]){for(const k of Object.keys(m))if(k.toLowerCase().includes('texture'))delete m[k];for(const k of Object.keys(m.pbrMetallicRoughness||{}))if(k.toLowerCase().includes('texture'))delete m.pbrMetallicRoughness[k];}
 const s=Buffer.from(JSON.stringify(j)),n=(s.length+3)&~3;const head=Buffer.alloc(20+n,32);raw.copy(head,0,0,20);head.writeUInt32LE(n,12);s.copy(head,20);const tail=raw.subarray(20+old),full=Buffer.concat([head,tail]);full.writeUInt32LE(full.length,8);return (await new GLTFLoader().parseAsync(full.buffer.slice(full.byteOffset,full.byteOffset+full.byteLength),'')).scene;
}
const stems=['p03','p04'];const cast={};for(const [r,s] of [['denis','actor01'],['vera','actor02']])cast[r]=actorFrom(await clean(s),r,new T.Texture());
const world=o=>o.getWorldPosition(new T.Vector3());let worst=0,poses=0;
for(const stem of stems){const file='clips/e04_e04_s05_'+stem+'.json';const c=readClip(JSON.parse(fs.readFileSync(path.join(vs,file))),curve);
 const summary={};for(let k=0;k<=c.duration*12;k++){const t=k/12;for(const [r,a] of Object.entries(cast)){const m=block(c,r,t,footing,still);perform(a,m,{speaker:null,mouth:0},t,t,'measured','base');a.group.updateWorldMatrix(true,true);poses++;
   for(const [side,h] of Object.entries(m.hands)){if(h.pad!=='palm_locked'||h.values[3]<.95)continue;const q=world(a.bones['hand_'+side]).lerp(world(a.bones['middle_01_'+side]),.68);const d=q.distanceTo(B(...h.values));const key=r+'-'+side;if(!summary[key]||d>summary[key][1])summary[key]=[t,d];worst=Math.max(worst,d);}
 }}console.log(stem,JSON.stringify(summary));}
console.log('actual actor poses',poses,'max active palm distance',worst.toFixed(5));assert(worst<.012,'actual grip too far from physically moving target');
