// Uses production Three, the measured actor rigger and authored geometry, not a QA overlay.
import fs from 'node:fs';import path from 'node:path';import {pathToFileURL} from 'node:url';import assert from 'node:assert/strict';
const dest=path.resolve(process.argv[2]||'.'),source=path.resolve(process.argv[3]||dest),v=path.join(source,'assets/visual'),prefix=pathToFileURL(v+'/').href;
const T=await import(prefix+'vendor/three.mjs'),{GLTFLoader}=await import(prefix+'vendor/gltf.mjs'),{readClip,block,applyProps,frameCamera,sample}=await import(prefix+'motion.mjs');
const staged=fs.readFileSync(path.join(v,'stage.mjs'),'utf8').replace(/(['"])\.\//g,'$1'+prefix)+'\nexport {curve,footing,still,actorFrom,perform,B,dressVisible};';
const stage=await import('data:text/javascript;base64,'+Buffer.from(staged).toString('base64'));
const J=(root,p)=>JSON.parse(fs.readFileSync(path.join(root,p))),G=(x,p)=>J(x,'art/units/E07.json').shots[p];
const load=new Map();
async function mdl(file){
 if(load.has(file))return load.get(file);
 const raw=fs.readFileSync(path.join(source,file)),len=raw.readUInt32LE(12),doc=JSON.parse(raw.subarray(20,20+len));
 delete doc.images;delete doc.textures;delete doc.samplers;
 for(const mat of doc.materials||[])for(const field of [mat,mat.pbrMetallicRoughness||{}])for(const k of Object.keys(field))if(k.toLowerCase().includes('texture'))delete field[k];
 const json=Buffer.from(JSON.stringify(doc)),n=(json.length+3)&~3,head=Buffer.alloc(20+n,32);raw.copy(head,0,0,20);head.writeUInt32LE(n,12);json.copy(head,20);
 const full=Buffer.concat([head,raw.subarray(20+len)]);full.writeUInt32LE(full.length,8);
 const r=(await new GLTFLoader().parseAsync(full.buffer.slice(full.byteOffset,full.byteOffset+full.byteLength),'')).scene;load.set(file,r);return r;
}



// Check the whole near viewport, not merely the ray to the other actor's eyes.
const book=J(source,'art/units/E07.json').shots, R=new T.Vector3(),point=new T.Vector3(),camPos=new T.Vector3();
for(const sh of ['02','04']){
 const unit=book['E07.S04.P'+sh],q=J(dest,unit.clip||Object.values(unit.performances)[0].clip),c=readClip(q,stage.curve);
 const actor=stage.actorFrom(await mdl(unit.cast.find(x=>x.role==='vera').model),'vera',new T.Texture()),partner=stage.actorFrom(await mdl(unit.cast.find(x=>x.role==='denis').model),'denis',new T.Texture());stage.dressVisible(actor,'patrol');stage.dressVisible(partner,'patrol');
 const cams=new T.PerspectiveCamera(42,16/9,.06,110),skin=[];
 actor.mesh.traverse(m=>{if(!m.isSkinnedMesh)return;const inx=m.geometry.attributes.skinIndex,wt=m.geometry.attributes.skinWeight,pos=m.geometry.attributes.position,parts=[];
 for(let i=0;i<pos.count;i++){
    let weight=0;for(let j=0;j<4;j++){const bi=inx.getComponent(i,j),val=wt.getComponent(i,j),b=m.skeleton.bones[bi]?.name||'';if(/head|neck|jaw|eye/i.test(b))weight+=val;}
    if(weight>=.70)parts.push(i);
 }
 if(parts.length)skin.push([m,parts]);});
 if(!skin.length)throw Error('no real skinned head/neck vertices');
 const results=[];for(let i=0;i<=24;i++){let t=1.5+i*.20;
  for(const [role,a]of [['vera',actor],['denis',partner]]){stage.perform(a,block(c,role,t,stage.footing,stage.still),{},t,t,'measured',sh==='02'?'R1':'R2');a.group.updateMatrixWorld(true);}
  frameCamera(cams,c,t,T,stage.B);cams.updateMatrixWorld(true);let count=0,xmax=-2;
  for(const [m,idx]of skin){const show=(()=>{for(let node=m;node;node=node.parent)if(!node.visible)return false;return true;})();if(!show)continue;m.skeleton.update();for(const index of idx){
   m.getVertexPosition(index,point);point.applyMatrix4(m.matrixWorld);camPos.copy(point).applyMatrix4(cams.matrixWorldInverse);
   if(camPos.z>=-.05||camPos.z<-.52)continue;R.copy(point).project(cams);
   if(Math.abs(R.x)<1.02&&Math.abs(R.y)<1.02){count++;xmax=Math.max(xmax,R.x);}
  }}
  const ph=partner.bones.head.getWorldPosition(new T.Vector3());ph.y+=.154;ph.project(cams);results.push([Math.round(t*1000),count,Number(xmax.toFixed(3)),Number(ph.y.toFixed(3))]);
 }
 console.log(sh,JSON.stringify(results));if(process.env.M5_DIAGNOSTIC!=='1'){assert(results.every(r=>r[1]===0),'self face/neck enters viewport');assert(Math.max(...results.filter(r=>r[0]>=1700&&r[0]<=5900).map(r=>r[3]))<.85,'poor real upper margin');}
}
