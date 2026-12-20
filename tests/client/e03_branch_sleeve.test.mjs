import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as T from '../../assets/visual/vendor/three.mjs';
import {GLTFLoader} from '../../assets/visual/vendor/gltf.mjs';
import {readClip,sample,frameCamera,applyProps,block} from '../../assets/visual/motion.mjs';
const root=new URL('../../',import.meta.url),visual=new URL('assets/visual/',root),read=p=>fs.readFileSync(new URL(p,root));
const src=read('assets/visual/stage.mjs').toString().replace(/(['"])\.\//g,'$1'+visual.href)+'\nexport {curve,footing,still,actorFrom,perform,B};';
const {curve,footing,still,actorFrom,perform,B,attachDressing}=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'));
const grants=JSON.parse(read('art/units/E03.json')).shots,shots=[1,7,9,2,8,10].map(n=>grants['E03.S03.P'+String(n).padStart(2,'0')]);
const raw=shots.map(s=>JSON.parse(read(s.clip))),clips=raw.map(c=>readClip(c,curve));
const json=b=>JSON.parse(b.subarray(20,20+b.readUInt32LE(12))),glb=p=>json(read(p));
async function decode(p){
 const raw=read(p),end=20+raw.readUInt32LE(12),doc=json(raw);
 delete doc.images;delete doc.textures;delete doc.samplers;for(const m of doc.materials||[])for(const field of [m,m.pbrMetallicRoughness||{}])for(const k of Object.keys(field))if(k.toLowerCase().includes('texture'))delete field[k];
 const j=Buffer.from(JSON.stringify(doc)),n=(j.length+3)&~3,h=Buffer.alloc(20+n,32);raw.copy(h,0,0,20);h.writeUInt32LE(n,12);j.copy(h,20);
 const full=Buffer.concat([h,raw.subarray(end)]);full.writeUInt32LE(full.length,8);return (await new GLTFLoader().parseAsync(full.buffer.slice(full.byteOffset,full.byteOffset+full.byteLength),'')).scene;
}
const close=(a,b,tol,msg='')=>assert.ok(Math.abs(a-b)<tol,`${msg} ${a} vs ${b}`);
const bench=async(i)=>{const s=shots[i],base=await decode(s.model),detail=await decode(s.dressing.model),scene=new T.Scene();attachDressing(base,detail);scene.add(base);
 const c=clips[i],actors={},w={actors,scenery:base,n:{},defaults:[]},cam=new T.PerspectiveCamera(42,16/9,.06,110);for(const row of s.cast){const a=actors[row.role]=actorFrom(await decode(row.model),row.role,new T.Texture());scene.add(a.group);}
 return {c,cam,base,actors,pose(t){for(const [r,a] of Object.entries(actors)){perform(a,block(c,r,t,footing,still),{speaker:null,mouth:0},t,t,'measured','base');a.group.updateMatrixWorld(true);a.mesh.traverse(o=>{if(o.isSkinnedMesh){o.skeleton.update();o.computeBoundingSphere();if(o.boundingBox)o.computeBoundingBox();}});}
  applyProps(w,c,t,T,B);frameCamera(cam,c,t,T,B);cam.updateMatrixWorld(true);scene.updateMatrixWorld(true);},
 ray(xyz,needle){const pt=B(...xyz),v=pt.clone().project(cam);assert.ok(Math.abs(v.x)<.88&&Math.abs(v.y)<.86&&v.z>0&&v.z<1,`${i} ${needle} frame ${v.toArray()}`);
  const d=pt.clone().sub(cam.position),rc=new T.Raycaster(cam.position,d.clone().normalize(),.06,d.length()+.017);const hit=rc.intersectObjects([base,...Object.values(actors).map(a=>a.mesh)],true).find(h=>{for(let node=h.object;node;node=node.parent)if(!node.visible)return false;const m=Array.isArray(h.object.material)?h.object.material[h.face?.materialIndex??0]:h.object.material;if(m?.transparent&&m.opacity<=.2)return false;return true;});
  for(let n=hit?.object;n;n=n.parent)if(n.name===needle)return;assert.fail(`${i} ${needle} blocked by ${hit?.object.name}`);}};
};
test('current left and right facts have distinct practical grants; no cross-granted award meshes or written clue',()=>{
 for(const [i,s] of shots.entries()){const g=glb(s.dressing.model),names=g.nodes.map(x=>x.name),mat=g.materials.find(x=>x.name==='sleeve_clear');assert.equal(clips[i].duration,21);assert.equal(mat.alphaMode,'BLEND');assert.ok(mat.pbrMetallicRoughness.baseColorFactor[3]<.2);assert.equal(names.includes('real_rubber_puck'),i<3);assert.equal(names.includes('spare_steel_ring'),i<3);assert.equal(names.includes('private_signing_sheet'),i===5);assert.equal(names.some(n=>n.startsWith('own_pencil_mark_')),i===5);}
 assert.deepEqual(raw[0].camera,raw[1].camera);assert.notDeepEqual(raw[4].camera,raw[5].camera);assert.notDeepEqual(raw[0].camera,raw[3].camera);
});
test('original award enters the sleeve only when known, and physical slider finishes at 8.700s for either seat',()=>{
 for(const [i,c] of clips.entries()){const pull=c.props.get('award_slider').transform,sleeve=c.props.get('award_sleeve').transform;
  for(const [t,x] of [[8.08,-.083],[8.70,.086],[9.2,.086]]){const p=sample(pull,t),s=sample(sleeve,t);close(p[0]-s[0],x,.001);close(p[1]-s[1],-.085,.001);}
  if(i<3){const p0=c.props.get('real_rubber_puck').transform,w0=c.props.get('spare_steel_ring').transform;for(const t of [7.6,10.4,13.2,17.9,20.8]){const s=sample(sleeve,t),p=sample(p0,t),w=sample(w0,t);if(i===0){close(p[0],-.77,.001);close(w[0],-.19,.001);}else{const picked=i===1?p:w;for(const [j,z] of [[0,0],[1,0],[2,.004]])close(picked[j]-s[j],z,.002);}}
  }
 }
 const w=clips[5];for(let i=0;i<4;i++){const m=w.props.get('own_pencil_mark_'+i);assert.equal(sample(m.visible,14)[0],0);assert.equal(sample(m.visible,14+.42*(i+1)+.001)[0],1);}
});
test('posed 3-D practicals, signature and microphone are on screen from the authored camera',async()=>{
 for(const i of [1,2,4,5]){const b=await bench(i);
  if(i<3){for(const t of [6.8,8.35,9.3]){b.pose(t);const id=i===1?'real_rubber_puck':'spare_steel_ring',pt=b.base.getObjectByName(id).localToWorld(B(i===1?-.012:-.029,.003,i===1?.027:.009));b.ray([pt.x,-pt.z,pt.y],id);}}
  else if(i===4){for(const t of [14.2,15.2,16.3]){b.pose(t);const pt=b.base.getObjectByName('low_mic').localToWorld(B(0,0,.33));b.ray([pt.x,-pt.z,pt.y],'low_mic');}}
  else for(const t of [14.7,15.8,16.3]){b.pose(t);const pt=b.base.getObjectByName('private_signing_sheet').localToWorld(B(.051,-.028,.01));b.ray([pt.x,-pt.z,pt.y],'private_signing_sheet');}
 }
});
