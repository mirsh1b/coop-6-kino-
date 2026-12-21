// Branch-specific High optics on the published rigs. Not a signed motion/audio review.
import assert from 'node:assert/strict';import fs from 'node:fs'; import path from 'node:path'; import {pathToFileURL} from 'node:url';
const root=path.resolve(process.argv[2]||'.'),base=path.join(root,'assets/visual'),prefix=pathToFileURL(base+'/').href;
const T=await import(prefix+'vendor/three.mjs');const {GLTFLoader}=await import(prefix+'vendor/gltf.mjs');const {readClip,block,applyProps,frameCamera}=await import(prefix+'motion.mjs');
const source=fs.readFileSync(path.join(base,'stage.mjs'),'utf8').replace(/(['"])\.\//g,'$1'+prefix)+'\nexport {curve,footing,still,actorFrom,perform};';const {curve,footing,still,actorFrom,perform,attachDressing}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
const J=s=>JSON.parse(fs.readFileSync(path.join(root,s)));
async function clean(file){
 const raw=fs.readFileSync(path.join(root,file)),old=raw.readUInt32LE(12),j=JSON.parse(raw.subarray(20,20+old));delete j.images;delete j.textures;delete j.samplers;for(const m of j.materials||[])for(const v of [m,m.pbrMetallicRoughness||{}])for(const k of Object.keys(v))if(k.toLowerCase().includes('texture'))delete v[k];
 const s=Buffer.from(JSON.stringify(j)),n=(s.length+3)&~3,head=Buffer.alloc(20+n,32);raw.copy(head,0,0,20);head.writeUInt32LE(n,12);s.copy(head,20);const full=Buffer.concat([head,raw.subarray(20+old)]);full.writeUInt32LE(full.length,8);return (await new GLTFLoader().parseAsync(full.buffer.slice(full.byteOffset,full.byteOffset+full.byteLength),'')).scene;
}
const B=(x,y,z)=>new T.Vector3(x,z,-y),w=o=>o.getWorldPosition(new T.Vector3()),pal=(a,k)=>w(a.bones['hand_'+k]).lerp(w(a.bones['middle_01_'+k]),.68);
const grants=J('art/units/E09.json').shots,raw=[];
for(const [n,next,seat] of [['09','03','denis'],['10','04','vera']]){
  const g=grants['E09.S01.P'+n], r=J(g.clip), original=J(grants['E09.S01.P'+next].clip);
  assert.equal(g.variantOnly,true);assert.deepEqual(g.performances,{Z:{}});assert.equal(r.duration,5);
  const c=readClip(r,curve),scene=new T.Scene(),scenery=await clean(g.model),actors={};
  attachDressing(scenery,await clean(g.dressing.model));scene.add(scenery);
  for(const a of g.cast){actors[a.role]=actorFrom(await clean(a.model),a.role,new T.Texture());scene.add(actors[a.role].group)}
  assert(!actors.timur);assert(!r.actors.timur);
  const cam=new T.PerspectiveCamera(54,16/9,.05,110),ww={scenery,actors,n:{}},ray=new T.Raycaster();
  const prop=scenery.getObjectByName(seat==='denis'?'p09_mic_a':'p09_counter_book');assert(prop);
  let hits=0,gap=Infinity;const node=seat==='denis'?B(.03,-.05,.185):B(.02,0,.03);
  for(let i=0;i<=40;i++){
    const t=i/8;for(const [k,a] of Object.entries(actors))perform(a,block(c,k,t,footing,still),{speaker:null,mouth:0},t,t,'measured','base');
    applyProps(ww,c,t,T,B);frameCamera(cam,c,t,T,B);cam.updateMatrixWorld(true);scene.updateMatrixWorld(true);
    for(const a of Object.values(actors))gap=Math.min(gap,w(cam).distanceTo(w(a.bones.head)));
    const aim=prop.localToWorld(node.clone()),q=aim.clone().project(cam),dir=aim.clone().sub(w(cam));
    ray.set(w(cam),dir.clone().normalize());ray.near=cam.near;ray.far=dir.length()-.05;
    const blocked=ray.intersectObjects(scenery.children,true).some(h=>{for(let v=h.object;v;v=v.parent)if(!v.visible||v===prop)return false;return !h.object.material.transparent});
    if(t<=1.5&&Math.abs(q.x)<.88&&Math.abs(q.y)<.86&&!blocked)hits++;
  }
  console.log(n,{sampled:41,visibleObjectSlices:hits,minHeadOriginDistance_m:gap});assert(hits>=8);assert(gap>.18);
  assert.deepEqual(r.camera.at(-1).slice(1),original.camera[0].slice(1));
  for(const [role,actor] of Object.entries(r.actors)){assert.deepEqual(actor.root.at(-1).slice(1),original.actors[role].root[0].slice(1));for(const foot of ['l','r'])assert.deepEqual(actor.feet[foot].at(-1).slice(1),original.actors[role].feet[foot][0].slice(1));}
  raw.push(r);
}
assert.deepEqual(raw[0].actors,raw[1].actors);assert.deepEqual(raw[0].props,raw[1].props);assert.notDeepEqual(raw[0].camera,raw[1].camera);
