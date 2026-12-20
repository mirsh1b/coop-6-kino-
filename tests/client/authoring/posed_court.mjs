import fs from 'node:fs';
import * as T from '../../../assets/visual/vendor/three.mjs';
import {GLTFLoader} from '../../../assets/visual/vendor/gltf.mjs';
import {readClip,sample,frameCamera,applyProps,block} from '../../../assets/visual/motion.mjs';
const root=new URL('../../../',import.meta.url),visual=new URL('assets/visual/',root),read=p=>fs.readFileSync(new URL(p,root));
const src=read('assets/visual/stage.mjs').toString().replace(/(['"])\.\//g,'$1'+visual.href)+'\nexport {curve,footing,still,actorFrom,perform,B};';
const {curve,footing,still,actorFrom,perform,B}=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'));
const json=b=>JSON.parse(b.subarray(20,20+b.readUInt32LE(12))),glb=p=>json(read(p));
async function decode(p){
 const raw=read(p),end=20+raw.readUInt32LE(12),doc=json(raw);
 // Decoder tests headless: geometry/skin transforms and indices unchanged; JPEG bitstreams stay checked separately.
 delete doc.images;delete doc.textures;delete doc.samplers;
 for(const m of doc.materials||[])for(const field of [m,m.pbrMetallicRoughness||{}])for(const k of Object.keys(field))if(k.toLowerCase().includes('texture'))delete field[k];
 const j=Buffer.from(JSON.stringify(doc)),n=(j.length+3)&~3,h=Buffer.alloc(20+n,32);raw.copy(h,0,0,20);h.writeUInt32LE(n,12);j.copy(h,20);
 const full=Buffer.concat([h,raw.subarray(end)]);full.writeUInt32LE(full.length,8);
 return (await new GLTFLoader().parseAsync(full.buffer.slice(full.byteOffset,full.byteOffset+full.byteLength),'')).scene;
}

export {fs,T,read,visual,readClip,sample,frameCamera,applyProps,block,curve,footing,still,actorFrom,perform,B,json,glb,decode};
