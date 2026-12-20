import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as T from '../../assets/visual/vendor/three.mjs';
import {GLTFLoader} from '../../assets/visual/vendor/gltf.mjs';
import {readClip,sample,frameCamera,applyProps,block} from '../../assets/visual/motion.mjs';
const root=new URL('../../',import.meta.url),visual=new URL('assets/visual/',root),read=p=>fs.readFileSync(new URL(p,root));
const src=read('assets/visual/stage.mjs').toString().replace(/(['"])\.\//g,'$1'+visual.href)+'\nexport {curve,footing,still,actorFrom,perform,B};';
const {curve,footing,still,actorFrom,perform,B,attachDressing}=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'));
const grants=JSON.parse(read('art/units/E03.json')).shots,shots=[7,8].map(n=>grants['E03.S02.P0'+n]);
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
test('both cut clocks follow the same 21 second physical performance but each receives only its own evidence',()=>{
 assert.deepEqual(raw[0].actors,raw[1].actors);assert.deepEqual(raw[0].props,raw[1].props);assert.notDeepEqual(raw[0].camera,raw[1].camera);
 for(const [i,s] of shots.entries()){assert.equal(clips[i].duration,21);const g=glb(s.dressing.model),names=g.nodes.map(x=>x.name);
  assert.ok(names.includes('real_rubber_puck')&&names.includes('spare_steel_ring')&&names.includes('cabinet_lid'));
  assert.equal(names.includes('quiet_queue_badge'),!!i);assert.equal(g.images?.[0]?.name||null,i?'printed_fairness':null);
  assert.equal(g.materials.some(m=>m.name==='ink'),!i);
 }
 const e=JSON.parse(read('story/episodes/E03.json')).scenes['E03.S02'];for(const s of e.shots.filter(q=>q.atMs===34000)){assert.equal(s.durationMs,21000);assert.ok(grants[s.id]);}
});
test('ring enclosed by tray touches its metal divider at +46.20; puck and feet stay supported',async()=>{
 const b=await bench(0),pt=(node,x,y,z)=>b.base.getObjectByName(node).localToWorld(B(x,y,z));
 for(const t of [0,4.35,8.0,10.6,11.55,11.80,12.05,12.20,13.2,17.4,20.9]){b.pose(t);const box=b.base.getObjectByName('competition_box'),metal=b.base.getObjectByName('spare_steel_ring'),r=b.base.getObjectByName('real_rubber_puck');
  const local=box.worldToLocal(metal.getWorldPosition(new T.Vector3()).clone());assert.ok(local.x>=-.039&&local.x<=.0415);assert.ok(Math.abs(local.y-.0275)<.004);
  close(r.getWorldPosition(new T.Vector3()).y,.803,.001);assert.ok(Math.min(...[-.20,.20].map(x=>pt('competition_box',x,0,0).y))>=.790);
  if(t===12.20)close(local.x+.041,.082,.0006,'ring against divider');
  if(t===11.55)assert.ok(local.x+.041<.01);if(t===4.35){const h=sample(b.c.actors.get('gleb').hands.r.keys,t);const touch=pt('cabinet_lid',-.12,.045,.019);assert.ok(touch.distanceTo(B(...h.slice(0,3)))<.009);}
 }
});
test('actual posed bodies and furniture leave the two role cues visible',async()=>{
 for(const i of [0,1]){const b=await bench(i);
  if(i===0){for(const t of [8.6,9.3]){b.pose(t);b.ray([-.77,.16,.830],'real_rubber_puck');}
   for(const t of [12.20,12.80,13.20]){b.pose(t);const obj=b.base.getObjectByName('spare_steel_ring'),pt=obj.localToWorld(B(-.03,0,.009));b.ray([pt.x,-pt.z,pt.y],'spare_steel_ring');}}
  else for(const t of [16.4,17.45,18.6]){b.pose(t);b.ray([.70,.293,1.27],'quiet_queue_badge');}
 }
});
