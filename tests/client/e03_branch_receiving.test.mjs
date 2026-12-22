import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as T from '../../assets/visual/vendor/three.mjs';
import {GLTFLoader} from '../../assets/visual/vendor/gltf.mjs';
import {readClip,sample,frameCamera,applyProps,block} from '../../assets/visual/motion.mjs';
const root=new URL('../../',import.meta.url),visual=new URL('assets/visual/',root),read=p=>fs.readFileSync(new URL(p,root));
const src=read('assets/visual/stage.mjs').toString().replace(/(['"])\.\//g,'$1'+visual.href)+'\nexport {curve,footing,still,actorFrom,perform,B};';
const {curve,footing,still,actorFrom,perform,B,attachDressing}=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'));
const grants=JSON.parse(read('art/units/E03.json')).shots,shots=[1,2,3,4].map(n=>grants['E03.S02.P0'+n]);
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
test('four private grants use the unchanged 15s branch with the same court oriented physically; never grant a false repair',()=>{
 for(const [i,s] of shots.entries()){
  assert.equal(s.model,'assets/visual/e03_court_entry.glb');assert.equal(clips[i].duration,15);const g=glb(s.dressing.model),names=g.nodes.map(x=>x.name);
  assert.ok(names.includes(i<2?'ramp_clasp':'ramp_wood_wedge'));assert.ok(!names.includes(i>=2?'ramp_clasp':'ramp_wood_wedge'));assert.equal(g.materials.some(m=>m.name==='mark'),i%2===0);
 }
 for(const i of [0,2]){assert.deepEqual(raw[i].actors,raw[i+1].actors);assert.deepEqual(raw[i].props,raw[i+1].props);assert.notDeepEqual(raw[i].camera,raw[i+1].camera);}
 const episode=JSON.parse(read('story/episodes/E03.json')).scenes['E03.S02'];assert.equal(episode.durationMs,55000);for(const s of episode.shots.filter(q=>q.atMs===0)){assert.equal(s.durationMs,15000);assert.ok(grants[s.id]);}
});
test('hard contact matches Foley on both branch clocks; the wet case has a different carrier and destination',()=>{
 const good=clips[0],bad=clips[2];const clasp=good.props.get('ramp_clasp').transform,wedge=bad.props.get('ramp_wood_wedge').transform;
 close(sample(clasp,4.50)[2],.913,.001);assert.ok(sample(clasp,4.33)[2]>sample(clasp,4.50)[2]+.019);close(sample(clasp,5.30)[2],sample(clasp,4.50)[2],.0001);
 for(const t of [4.50,4.62,15])close(sample(wedge,t)[2],.027,.001);assert.ok(sample(wedge,4.56)[2]>.042);assert.ok(sample(wedge,4.40)[2]>.29);
 for(const [c,who] of [[good,'anton'],[bad,'marina']]){const tr=c.props.get('ramp_wet_case').transform;for(let t=6;t<=15;t+=.25){const p=sample(tr,t),h=sample(c.actors.get(who).hands.r.keys,t);close(h[0],p[0]+.005,.006);close(h[1],p[1],.006);close(h[2],p[2]+.204,.006);close(h[3],1,.002);}}
 assert.ok(sample(good.props.get('ramp_wet_case').transform,15)[0]-sample(bad.props.get('ramp_wet_case').transform,15)[0]>1.65);
});
test('two actual private lenses see branch-specific props unobstructed by posed meshes',async()=>{
 for(const i of [0,1,2,3]){const b=await bench(i);
  if(i===0){for(const t of [5.95,6.35,6.70]){b.pose(t);b.ray([-.494,-1.227,.913],'ramp_clasp');}}
  if(i===2){for(const t of [5.20,5.60,6.40]){b.pose(t);b.ray([-.697,-1.345,.023],'ramp_wood_wedge');}}
  if(i%2===1){for(const t of [6.45,8.5,12.0,14.4]){b.pose(t);const p=sample(b.c.props.get('ramp_wet_case').transform,t);b.ray([p[0]+.09,p[1]-.102,p[2]-.059],'ramp_wet_case');}}
 }
});
