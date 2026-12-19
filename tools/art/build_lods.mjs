// Production only, Node 20+. Reindex both joints and facial deltas through the
// *same* survivor map. Plain GLB output uses no decoder or external assets.
import fs from 'node:fs'; import path from 'node:path'; import {createRequire} from 'node:module';
import {fileURLToPath} from 'node:url';import * as T from '../../assets/visual/vendor/three.mjs';
const req=createRequire(import.meta.url),cwd=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../..');
const lib=process.env.MESHOPT_SIMPLIFIER;if(!lib)throw Error('Set MESHOPT_SIMPLIFIER to the pinned meshopt_simplifier.js (art/BUILD.md)');
const opt=req(path.resolve(lib));await opt.ready;opt.useExperimentalFeatures=true;
const types={5120:Int8Array,5121:Uint8Array,5122:Int16Array,5123:Uint16Array,5125:Uint32Array,5126:Float32Array},dims={SCALAR:1,VEC2:2,VEC3:3,VEC4:4,MAT4:16};
const defaultTargets=process.argv.slice(2);if(!defaultTargets.length)throw Error('Pass source GLB paths');
const dst=process.env.PATROL_LOD_OUTPUT||path.join(cwd,'assets/visual/lod');fs.mkdirSync(dst,{recursive:true});
for(const f of defaultTargets){
 const bytes=fs.readFileSync(f),jlen=bytes.readUInt32LE(12),j=JSON.parse(bytes.subarray(20,20+jlen)),bin=bytes.subarray(28+jlen);
 const out=structuredClone(j);out.bufferViews=[];out.accessors=[];out.meshes=[]; let offset=0;const bufs=[]; const decoded=new Map();
 function read(k){if(decoded.has(k))return decoded.get(k);const a=j.accessors[k],n=dims[a.type],Ctor=types[a.componentType],b=Ctor.BYTES_PER_ELEMENT,result=new Ctor(a.count*n);
  function cast(view,start,count,ct=Ctor){const bb=ct.BYTES_PER_ELEMENT,address=bin.byteOffset+(j.bufferViews[view].byteOffset||0)+start;return new ct(bin.buffer,address,count);}
  if(a.bufferView!==undefined){const stride=j.bufferViews[a.bufferView].byteStride||n*b;if(stride===n*b)result.set(cast(a.bufferView,a.byteOffset||0,a.count*n));
  else for(let i=0;i<a.count;i++)result.set(cast(a.bufferView,(a.byteOffset||0)+i*stride,n),i*n);}
  if(a.sparse){const sp=a.sparse,rows=cast(sp.indices.bufferView,sp.indices.byteOffset||0,sp.count,types[sp.indices.componentType]),values=cast(sp.values.bufferView,sp.values.byteOffset||0,sp.count*n);for(let i=0;i<sp.count;i++)result.set(values.subarray(i*n,(i+1)*n),rows[i]*n);}
  decoded.set(k,result);return result;}
 function view(data,target){const pad=(4-offset%4)%4;if(pad){bufs.push(Buffer.alloc(pad));offset+=pad;}const part=Buffer.from(data.buffer,data.byteOffset,data.byteLength),i=out.bufferViews.length,o={buffer:0,byteOffset:offset,byteLength:part.length};if(target)o.target=target;out.bufferViews.push(o);bufs.push(part);offset+=part.length;return i;}
 function acc(data,type,componentType,target,bounds=false,norm=false){const n=dims[type],a={bufferView:view(data,target),componentType,count:data.length/n,type};if(norm)a.normalized=true;
 if(bounds){a.min=Array(n).fill(Infinity);a.max=Array(n).fill(-Infinity);for(let i=0;i<data.length;i++){a.min[i%n]=Math.min(a.min[i%n],data[i]);a.max[i%n]=Math.max(a.max[i%n],data[i]);}}out.accessors.push(a);return out.accessors.length-1;}
 function putSubset(old,used,sem,target){const a=j.accessors[old],n=dims[a.type],v=read(old),sub=new v.constructor(used.length*n);for(let i=0;i<used.length;i++)sub.set(v.subarray(used[i]*n,used[i]*n+n),i*n);return acc(sub,a.type,a.componentType,target,sem==='POSITION',a.normalized);}
 out.images?.forEach((im,i)=>{const v=j.bufferViews[j.images[i].bufferView];im.bufferView=view(bin.subarray(v.byteOffset||0,(v.byteOffset||0)+v.byteLength));});
 out.skins?.forEach(sk=>{if(sk.inverseBindMatrices!==undefined){const a=j.accessors[sk.inverseBindMatrices];sk.inverseBindMatrices=acc(read(sk.inverseBindMatrices),a.type,a.componentType,undefined);}});
 if(out.animations?.length)throw Error('Use baked time-track GLBs (no unidentified animation buffers).');
 const isSet=/^set/.test(path.basename(f)),inputTri=j.meshes.flatMap(m=>m.primitives).reduce((a,p)=>a+j.accessors[p.indices].count/3,0);
 const staticNodes=isSet?new Set(j.nodes.map((n,i)=>n.name?.startsWith('set_')&&n.name!=='set_clear_glass'?i:-1).filter(x=>x>=0)):new Set(),batch={p:[],c:[],idx:[]};
 // Static solid-colour geometry is batched across materials and prelit in its
 // real transformed coordinate system. Moving nodes and cloth morphs remain separate.
 const bakedMaterial=out.materials.length;if(isSet){out.materials.push({name:'set_baked',pbrMetallicRoughness:{baseColorFactor:[1,1,1,1],metallicFactor:0,roughnessFactor:1},doubleSided:true,extensions:{KHR_materials_unlit:{}}});
 out.extensionsUsed=[...new Set([...(out.extensionsUsed||[]),'KHR_materials_unlit'])];}
 const fromNode=new Map(j.nodes.map((n,i)=>[n.mesh,i]).filter(([m])=>m!==undefined));
 let total=0,produced=0;for(let mi=0;mi<j.meshes.length;mi++){
  const m=j.meshes[mi],oi=fromNode.get(mi),node=j.nodes[oi],collect=staticNodes.has(oi);
  const local=new T.Matrix4();if(node.matrix)local.fromArray(node.matrix);else local.compose(new T.Vector3().fromArray(node.translation||[0,0,0]),new T.Quaternion().fromArray(node.rotation||[0,0,0,1]),new T.Vector3().fromArray(node.scale||[1,1,1]));const nmat=new T.Matrix3().getNormalMatrix(local);
  const fresh={...structuredClone(m),primitives:[]};if(!collect){out.nodes[oi].mesh=out.meshes.length;out.meshes.push(fresh);}else delete out.nodes[oi].mesh;
  for(const p of m.primitives){
   let ix=Uint32Array.from(read(p.indices));const pos=read(p.attributes.POSITION),normal=p.attributes.NORMAL!==undefined?read(p.attributes.NORMAL):null,uv=p.attributes.TEXCOORD_0!==undefined?read(p.attributes.TEXCOORD_0):null,vertexCount=pos.length/3,subject=node.name||'';
   let ratio=isSet?.30:subject.includes('_face')?.095:subject.includes('_teeth')?.047:subject.includes('_hair')?.18:subject.includes('_shoes')?.21:.25;
   const minimum=isSet?36:subject.includes('_face')?950:subject.includes('_hair')?270:subject.includes('_teeth')?130:subject.includes('_shoes')?150:120;
   const exact=isSet||subject.includes('_face')||subject.includes('_hair')||subject.includes('_eyebrows')||subject.includes('_eyes');
   // The full skinned face (including fingers), hair cards and outlined letters
   // are lossless: a low error measured in body units erases tiny glyphs/lids.
   if(!exact&&ix.length/3>minimum*1.5){
    const attrs=new Float32Array(vertexCount*5),locks=new Uint8Array(vertexCount);
    for(let i=0;i<vertexCount;i++){if(normal)attrs.set(normal.subarray(i*3,i*3+3),i*5);if(uv)attrs.set(uv.subarray(i*2,i*2+2),i*5+3);}
    // Preserve the critical moving lips, lids and eyebrows; full skinned vertex
    // maps survive, rather than a static decimated head pasted onto the body.
    if(p.targets)for(const ta of p.targets){if(ta.POSITION!==undefined){const v=read(ta.POSITION);for(let i=0;i<vertexCount;i++)if(Math.hypot(v[3*i],v[3*i+1],v[3*i+2])>.005)locks[i]=1;}}
    const goal=Math.min(ix.length,Math.max(minimum,Math.floor(ix.length/3*ratio))*3);
    [ix]=opt.simplifyWithAttributes(ix,Float32Array.from(pos),3,attrs,5,[.025,.025,.025,.042,.042],locks,goal,subject.includes('_teeth')?.018:.012);
   }
   const used=[],lookup=new Map(),newIx=[];for(const old of ix){if(!lookup.has(old)){lookup.set(old,used.length);used.push(old);}newIx.push(lookup.get(old));}
   total+=newIx.length/3;if(collect){const off=batch.p.length/3,mat=j.materials[p.material],rgb=mat.pbrMetallicRoughness?.baseColorFactor||[1,1,1],em=mat.emissiveFactor||[0,0,0],vp=new T.Vector3(),vn=new T.Vector3(),light=new T.Vector3(-.70,.96,-.42).normalize(),fill=new T.Vector3(.31,.67,1).normalize();
    for(const i of used){vp.fromArray(pos,3*i).applyMatrix4(local);vn.fromArray(normal,3*i).applyMatrix3(nmat).normalize();batch.p.push(vp.x,vp.y,vp.z);const n=.72+.20*Math.max(0,vn.y)+.79*Math.max(0,vn.dot(light))+.36*Math.max(0,vn.dot(fill));
     for(let q=0;q<3;q++)batch.c.push(Math.min(1,rgb[q]*n+em[q]*.38));}
    for(const k of newIx)batch.idx.push(off+k);
   }else{const inds=used.length<=65535?Uint16Array.from(newIx):Uint32Array.from(newIx);const dest={...structuredClone(p),attributes:{},indices:acc(inds,'SCALAR',inds instanceof Uint16Array?5123:5125,34963)};
    for(const [sem,a] of Object.entries(p.attributes))dest.attributes[sem]=putSubset(a,used,sem,34962);
    if(p.targets)dest.targets=p.targets.map(ts=>Object.fromEntries(Object.entries(ts).map(([sem,a])=>[sem,putSubset(a,used,sem,34962)])));
    fresh.primitives.push(dest);produced++;}
  }
 }
 if(batch.idx.length){const target=out.nodes.length,mi=out.meshes.length;out.nodes.push({name:'location_surface',mesh:mi});out.scenes[0].nodes.push(target);const I=batch.p.length/3<65535?Uint16Array:Uint32Array;
 out.meshes.push({name:'Baked static surfaces',primitives:[{attributes:{POSITION:acc(Float32Array.from(batch.p),'VEC3',5126,34962,true),COLOR_0:acc(Float32Array.from(batch.c),'VEC3',5126,34962)},indices:acc(I.from(batch.idx),'SCALAR',I===Uint16Array?5123:5125,34963),material:bakedMaterial}]});produced++;}
 const pad=(4-offset%4)%4;if(pad){bufs.push(Buffer.alloc(pad));offset+=pad;}out.buffers=[{byteLength:offset}];
 const jb=Buffer.from(JSON.stringify(out)),js=Buffer.concat([jb,Buffer.alloc((4-jb.length%4)%4,32)]),h=Buffer.alloc(20),b=Buffer.alloc(8);
 h.write('glTF');h.writeUInt32LE(2,4);h.writeUInt32LE(28+js.length+offset,8);h.writeUInt32LE(js.length,12);h.writeUInt32LE(0x4e4f534a,16);b.writeUInt32LE(offset);b.writeUInt32LE(0x004e4942,4);
 const output=path.join(dst,path.basename(f));fs.writeFileSync(output,Buffer.concat([h,js,b,...bufs]));console.log(path.basename(f),inputTri,'→',total,'tri;',produced,'draws;',fs.statSync(output).size,'bytes');
}
