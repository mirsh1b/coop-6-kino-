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



const srcBook=J(source,'art/units/E07.json').shots;
for(const sh of ['01','02','03','04']){const who=Number(sh)%2?'denis':'vera',other=who==='denis'?'vera':'denis',key='E07.S04.P'+sh,unit=srcBook[key],filename=unit.clip||Object.values(unit.performances)[0].clip,aa=J(dest,filename),clip=readClip(aa,stage.curve);
const camera=new T.PerspectiveCamera(42,16/9,.06,110),o=stage.actorFrom(await mdl(unit.cast.find(x=>x.role===other).model),other,new T.Texture());stage.dressVisible(o,'patrol');
const owner=stage.actorFrom(await mdl(unit.cast.find(x=>x.role===who).model),who,new T.Texture());stage.dressVisible(owner,'patrol');
let top=0,dist=100,clear=0,total=0;
for(let t=who==='vera'?1.65:7.3;t<=(who==='vera'?5.91:9.19);t+=.1){for(const [r,a] of [[other,o],[who,owner]]){stage.perform(a,block(clip,r,t,stage.footing,stage.still),{},t,t,'measured',Number(sh)<3?'R1':'R2');a.group.updateMatrixWorld(true);}
frameCamera(camera,clip,t,T,stage.B);camera.updateMatrixWorld(true);const h=o.bones.head.getWorldPosition(new T.Vector3()),n=o.bones.neck_01.getWorldPosition(new T.Vector3());
const scalp=h.clone().add(new T.Vector3(0,.154,0)),cp=scalp.clone().project(camera),cn=n.clone().project(camera),look=h.clone().add(new T.Vector3(0,.045,0));
top=Math.max(top,cp.y);dist=Math.min(dist,h.distanceTo(camera.position));assert(cp.y<.89&&cp.y>0&&Math.abs(cp.x)<.8&&cn.y>-.92&&Math.abs(cn.x)<.8,'headroom at '+t+' '+[cp.x,cp.y,cn.x,cn.y]);
owner.mesh.traverse(m=>{if(m.isSkinnedMesh){m.skeleton.update();m.computeBoundingSphere();if(m.boundingBox)m.computeBoundingBox();}});const d=look.clone().sub(camera.position),rc=new T.Raycaster(camera.position,d.clone().normalize(),.06,d.length()-.05);
const hit=rc.intersectObjects([owner.mesh],true).filter(h=>{for(let obj=h.object;obj;obj=obj.parent)if(!obj.visible)return false;return true;});
total++;if(!hit.length)clear++;
}
assert(dist>.45&&clear===total,'near/self covered '+sh+' '+[dist,clear,total]);console.log(sh,{top,dist,clear,total});
}
