import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as T from '../../assets/visual/vendor/three.mjs';
import {GLTFLoader} from '../../assets/visual/vendor/gltf.mjs';
import {readClip,sample,frameCamera,applyProps,block} from '../../assets/visual/motion.mjs';
const root=new URL('../../',import.meta.url),visual=new URL('assets/visual/',root),read=p=>fs.readFileSync(new URL(p,root));
const src=read('assets/visual/stage.mjs').toString().replace(/(['"])\.\//g,'$1'+visual.href)+'\nexport {curve,footing,still,actorFrom,perform,B};';
const {curve,footing,still,actorFrom,perform,B,attachDressing}=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'));
const grants=JSON.parse(read('art/units/E06.json')).shots,shots=[1,2].map(n=>grants['E06.S01.P0'+n]);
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
const pv=(c,k,t)=>sample(c.props.get(k).transform,t);
test('original bus geometry, empty apertures, fixed public scenery and one private roster on exactly the correct grant',()=>{for(const [i,s] of shots.entries()){const base=glb(s.model),a=glb(s.dressing.model),ns=base.nodes.map(x=>x.name),imgs=(a.images||[]).map(x=>x.name);assert.equal(clips[i].duration,13);assert.ok(ns.includes('shelter_blue_bus')&&ns.includes('shelter_cream_bus')&&ns.includes('shelter_civic'));assert.equal(imgs.includes('d_shift_roster'),!i);assert.equal(clips[i].props.has('d_roster_surface'),!i);assert.equal(a.nodes.some(x=>x.name==='d_roster_surface'),!i);assert.equal(s.cast.length,8);for(let n=1;n<4;n++){assert.ok(ns.includes('shelter_canopy_'+n));const mesh=base.meshes.find(m=>m.name==='shelter_canopy_'+n);assert.deepEqual(mesh.extras.targetNames,['spread']);for(const pr of mesh.primitives){assert.ok(pr.targets[0].POSITION!==undefined&&pr.targets[0].NORMAL!==undefined);const baseA=base.accessors[pr.attributes.POSITION],delta=base.accessors[pr.targets[0].POSITION];assert.equal(delta.count,baseA.count);}}}assert.deepEqual(raw[0].actors,raw[1].actors);});
test('both awards and handovers have genuine reach and both selected controllers never overlap; the three empty canopies unfold by the hands on their actual runners',()=>{for(const c of clips){for(let n=0;n<3;n++){const who=['worker','adulta','adultb'][n],id=n+1,t0=7.050+.57*n,stop=t0+.4,can=c.props.get('shelter_canopy_'+id).morph.spread;assert.equal(sample(can,t0)[0],0);close(sample(can,stop)[0],1,.00001);for(const t of [t0,t0+.19,stop]){const r=pv(c,'shelter_runner_'+id,t),h=sample(c.actors.get(who).hands.r.keys,t);close(h[0]-r[0],.014,.001);close(h[1]-r[1],.018,.001);close(h[2],r[2],.001);}assert.ok(pv(c,'shelter_runner_'+id,stop)[2]-pv(c,'shelter_runner_'+id,t0)[2]>.44);}for(const [l,role,h,t] of [['d','denis','l',7.8],['v','vera','r',9.4]]){const a=pv(c,'shelter_tablet_'+l,t),b=sample(c.actors.get(role).hands[h].keys,t);close(Math.abs(a[0]-b[0]),.101,.001);close(b[3],1,.001);}assert.ok(pv(c,'shelter_tablet_d',13)[0]+.8<pv(c,'shelter_tablet_v',13)[0]);for(const r of ['denis','vera']){const p=c.actors.get(r);assert.ok(p.feet.l.length>1&&p.feet.r.length>1);}}});
test('POV sightlines read the owner roster and opening canopy against real posed actors; no UI images used',async()=>{for(const i of [0,1]){const b=await bench(i);for(const t of i?[7.45,7.58]:[8.95,10.75]){b.pose(t);if(!i){const o=b.base.getObjectByName('d_roster_surface'),q=o.localToWorld(B(-.025,.01,.001));b.ray([q.x,-q.z,q.y],'d_roster_surface');}else{const name='shelter_canopy_1';b.ray([1.24,1.43,1.95],name);}}}});
test('rank tab fitting actually enters its own body-mounted camera before the two seated-receiver transfers',async()=>{for(const [i,t,n] of [[0,2.38,'shelter_tab_d'],[1,4.74,'shelter_tab_v']]){const b=await bench(i);b.pose(t);const q=b.base.getObjectByName(n).localToWorld(B(.013,.0055,0));b.ray([q.x,-q.z,q.y],n);}});
