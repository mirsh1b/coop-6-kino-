import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as T from '../../assets/visual/vendor/three.mjs';
import {GLTFLoader} from '../../assets/visual/vendor/gltf.mjs';
import {readClip,sample,frameCamera,applyProps,block} from '../../assets/visual/motion.mjs';
const root=new URL('../../',import.meta.url),visual=new URL('assets/visual/',root),read=p=>fs.readFileSync(new URL(p,root));
const src=read('assets/visual/stage.mjs').toString().replace(/(['"])\.\//g,'$1'+visual.href)+'\nexport {curve,footing,still,actorFrom,perform,B};';
const {curve,footing,still,actorFrom,perform,B,attachDressing}=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'));
const grants=JSON.parse(read('art/units/E03.json')).shots,shots=[5,6].map(n=>grants['E03.S02.P0'+n]);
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
  const d=pt.clone().sub(cam.position),rc=new T.Raycaster(cam.position,d.clone().normalize(),.06,d.length()+.017);const hit=rc.intersectObjects([base,...Object.values(actors).map(a=>a.mesh)],true).find(h=>{for(let node=h.object;node;node=node.parent)if(!node.visible)return false;return true;});
  for(let n=hit?.object;n;n=n.parent)if(n.name===needle)return;assert.fail(`${i} ${needle} blocked by ${hit?.object.name}`);}};
};
test('middle pair shows separate handoffs and a muted microphone on the existing nineteen-second cut',()=>{
 assert.deepEqual(raw[0].actors,raw[1].actors);assert.deepEqual(raw[0].props,raw[1].props);assert.notDeepEqual(raw[0].camera,raw[1].camera);
 for(const [i,s] of shots.entries()){assert.equal(clips[i].duration,19);const g=glb(s.dressing.model),m=g.materials.map(m=>m.name),names=g.nodes.map(n=>n.name);
 for(const n of ['note_creased','note_stickers','small_sleeve_a','small_sleeve_b','quiet_mic_arm','quiet_mic_foot','wrong_lane_card','notes_partition'])assert.ok(names.includes(n));assert.equal(m.includes('leaf')&&m.includes('plum'),!i);}
 const scene=JSON.parse(read('story/episodes/E03.json')).scenes['E03.S02'];for(const s of scene.shots.filter(q=>q.atMs===15000)){assert.equal(s.durationMs,19000);assert.ok(grants[s.id]);}
});
test('two real cover-backed hands pass two different papers to matching adult right/left grips without jumping',()=>{
 const c=clips[0];for(const [id,tag,adult,side,offset] of [['note_creased','a','adulta','r',0],['note_stickers','b','adultb','l',2.35]]){
  const paper=c.props.get(id).transform,glove=c.props.get('small_sleeve_'+tag).transform;
  for(const t of [3.7+offset,4.0+offset,4.23+offset]){const p=sample(paper,t),g=sample(glove,t);close(p[0],g[0]-.005,.002);close(p[1],g[1]-.082,.002);close(p[2],g[2]+.040,.002);}
  for(const t of [4.23+offset,5.55+offset,7.3+offset,12.5+offset,18.3]){const p=sample(paper,t),h=sample(c.actors.get(adult).hands[side].keys,t);close(h[0],p[0]+.014,.005);close(h[1],p[1]-.016,.005);close(h[2],p[2]-.010,.005);close(h[3],1,.003);}
  const early=sample(glove,0),late=sample(glove,19);assert.ok(early[1]>.6&&early[2]<.76&&late[1]>.6&&late[2]<.76);
 }
 const stand=c.props.get('quiet_mic_foot').transform,arm=c.props.get('quiet_mic_arm').transform;for(let t=0;t<=19;t+=.25){const f=sample(stand,t),r=sample(arm,t);close(r[0],f[0],.001);close(r[1],f[1],.001);close(r[2],f[2]+.889,.001);}
 assert.ok(sample(arm,17.5)[5]>45&&sample(stand,17.5)[1]-sample(stand,0)[1]>.34);
});
test('actual posed bodies allow the folded note, sticker note and moved microphone to register',async()=>{
 for(const i of [0,1]){const b=await bench(i);
  if(i===0){for(const [id,t,x,y] of [['note_creased',3.3,.028,-.010],['note_creased',4.23,.027,.014],['note_stickers',6.3,-.03,.024],['note_stickers',7.85,-.035,.030]]){b.pose(t);const p=b.base.getObjectByName(id).localToWorld(B(x,y,.0025));b.ray([p.x,-p.z,p.y],id);}}
  else for(const t of [13,15.4,17.4]){b.pose(t);const p=b.base.getObjectByName('quiet_mic_arm').localToWorld(B(.059,-.23,.056));b.ray([p.x,-p.z,p.y],'quiet_mic_arm');}
 }
});
