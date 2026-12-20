import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as T from '../../assets/visual/vendor/three.mjs';
import {GLTFLoader} from '../../assets/visual/vendor/gltf.mjs';
import {readClip,sample,frameCamera,applyProps,block} from '../../assets/visual/motion.mjs';
const root=new URL('../../',import.meta.url),visual=new URL('assets/visual/',root),read=p=>fs.readFileSync(new URL(p,root));
const src=read('assets/visual/stage.mjs').toString().replace(/(['"])\.\//g,'$1'+visual.href)+'\nexport {curve,footing,still,actorFrom,perform,B};';
const {curve,footing,still,actorFrom,perform,B}=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'));
const grants=JSON.parse(read('art/units/E03.json')).shots;
const shots=[grants['E03.S01.P01'],grants['E03.S01.P02']],clips=shots.map(q=>JSON.parse(read(q.clip)));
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
const close=(a,b,tol,why='')=>assert.ok(Math.abs(a-b)<tol,why+' '+a+' vs '+b);
test('each real role gets its own physical insert; same fourteen seconds, cast and shared stage',()=>{
 assert.notEqual(shots[0].dressing.model,shots[1].dressing.model);assert.equal(shots[0].model,shots[1].model);
 assert.deepEqual(clips[0].actors,clips[1].actors);assert.deepEqual(clips[0].props,clips[1].props);assert.notDeepEqual(clips[0].camera,clips[1].camera);
 const base=glb(shots[0].model);assert.ok(base.meshes.length>=4);assert.ok(base.images.some(i=>i.name==='timber'));assert.ok(base.images.some(i=>i.name==='render'));
 for(const [i,s] of shots.entries()){
  const q=readClip(clips[i],curve);assert.equal(q.actors.size,7);assert.equal(q.duration,14);
  for(const name of q.props.keys())assert.ok(base.nodes.some(n=>n.name===name),name);
  const own=i?['court_call']:['court_record_0','court_record_1'];assert.deepEqual(glb(s.dressing.model).nodes.map(n=>n.name),own);
  assert.deepEqual(glb(s.dressing.model).images.map(n=>n.name),i?['printed_call']:['printed_0','printed_1']);
 }
});
test('hands meet the same physical handle; the carried floor stays between its two adult bearers',()=>{
 const c=readClip(clips[0],curve),p=c.props.get('court_bundle').transform;
 for(const t of [2.45,2.7,2.9]){const pt=sample(p,t);
  for(const [role,side,off] of [['denis','l',-.113],['major','r',.107]]){
   const h=sample(c.actors.get(role).hands[side].keys,t);close(h[0],pt[0]+off,.016,role);close(h[1],pt[1],.008);close(h[2],pt[2]+.225,.015);close(h[3],1,.01);
  }
 }
 for(let t=0;t<=14;t+=.25){
  const pt=sample(c.props.get('court_deck').transform,t);
  for(const [role,sign] of [['adulta',-1],['adultb',1]])for(const [side,dy] of [['l',.139*sign],['r',-.139*sign]]){
   const h=sample(c.actors.get(role).hands[side].keys,t);
   close(h[0],pt[0]+.737*sign,.085);close(h[1],pt[1]+dy,.028);close(h[2],pt[2]-.005,.01);close(h[3],1,.001);
  }
 }close(sample(p,14)[2]-.57,0,.001);
});
test('the two printed props are actually visible beyond the posed cast and existing scene geometry',async()=>{
 for(const [i,s] of shots.entries()){
  const scene=new T.Scene(),set=await decode(s.model),detail=await decode(s.dressing.model);scene.add(set,detail);
  const c=readClip(clips[i],curve),actors={},world={actors,scenery:set,n:{},defaults:[]},cam=new T.PerspectiveCamera(45,16/9,.06,110);
  for(const a of s.cast){const actor=actors[a.role]=actorFrom(await decode(a.model),a.role,new T.Texture());scene.add(actor.group);}
  const layers=[set,detail,...Object.values(actors).map(a=>a.mesh)],rc=new T.Raycaster();
  for(const t of [9.6,10.15,10.7]){
   for(const [role,actor] of Object.entries(actors)){perform(actor,block(c,role,t,footing,still),{speaker:null,mouth:0},t,t,'measured','base');actor.group.updateMatrixWorld(true);actor.mesh.traverse(o=>{if(o.isSkinnedMesh){o.skeleton.update();o.computeBoundingSphere();if(o.boundingBox)o.computeBoundingBox();}});}
   applyProps(world,c,t,T,B);frameCamera(cam,c,t,T,B);cam.updateMatrixWorld(true);scene.updateMatrixWorld(true);
   const coords=i?[[1.77,2.38,1.161,'court_call']]:[[-1.63,1.723,.479,'court_record_0'],[-1.04,1.723,.479,'court_record_1']];
   for(const [x,y,z,needle] of coords){const target=B(x,y,z),q=target.clone().project(cam);
    assert.ok(Math.abs(q.x)<.80&&Math.abs(q.y)<.79&&q.z>0&&q.z<1,needle+' out of bounds '+q.toArray());
    const dir=target.clone().sub(cam.position);rc.set(cam.position,dir.clone().normalize());rc.near=.06;rc.far=dir.length()+.005;
    const h=rc.intersectObjects(layers,true).find(h=>{for(let o=h.object;o;o=o.parent)if(!o.visible)return false;return true;});
    let found=false;for(let o=h?.object;o;o=o.parent)if(o.name===needle)found=true;
    assert.ok(found,needle+' at '+t+' blocked by '+h?.object?.name);
   }
  }
 }
});
