// Production transform/rig/camera path against authentic High GLB meshes; no A/V signoff.
import fs from 'node:fs';import path from 'node:path';import {pathToFileURL} from 'node:url';import assert from 'node:assert/strict';
const pref=pathToFileURL(path.resolve('assets/visual')+'/').href;
const T=await import(pref+'vendor/three.mjs'),{GLTFLoader}=await import(pref+'vendor/gltf.mjs'),motion=await import(pref+'motion.mjs');
const src=fs.readFileSync('assets/visual/stage.mjs','utf8').replace(/(['"])\.\//g,'$1'+pref)+'\nexport {curve,footing,still,actorFrom,perform,B,dressVisible};';
const {curve,footing,still,actorFrom,perform,B,dressVisible}=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'));
const read=p=>JSON.parse(fs.readFileSync(p)),cache=new Map(),W=o=>o.getWorldPosition(new T.Vector3()),round=x=>Math.round(x*1e4)/1e4;
async function geom(file){
 if(cache.has(file))return cache.get(file);
 const raw=fs.readFileSync(file),n=raw.readUInt32LE(12),j=JSON.parse(raw.subarray(20,20+n));
 delete j.images;delete j.textures;delete j.samplers;for(const m of j.materials||[])for(const v of [m,m.pbrMetallicRoughness||{}])for(const k of Object.keys(v))if(k.toLowerCase().includes('texture'))delete v[k];
 const js=Buffer.from(JSON.stringify(j)),head=Buffer.alloc(20+((js.length+3)&~3),32);raw.copy(head,0,0,20);head.writeUInt32LE(head.length-20,12);js.copy(head,20);
 const full=Buffer.concat([head,raw.subarray(20+n)]);full.writeUInt32LE(full.length,8);const s=(await new GLTFLoader().parseAsync(full.buffer.slice(full.byteOffset,full.byteOffset+full.byteLength),'')).scene;cache.set(file,s);return s;
}

const g=read('art/units/E06.json').shots['E06.S05.P03'],raw=read(g.performances.R1.clip),clip=motion.readClip(raw,curve);
const a=actorFrom(await geom(g.cast.find(x=>x.role==='denis').model),'denis',null),set=(await geom(g.model)).clone(true),d=(await geom(g.dressing.model)).clone(true),scene=new T.Scene();dressVisible(a,'patrol');set.add(d);scene.add(set,a.group);const w={actors:{denis:a},scenery:set,n:{}};
const m=a.skin||a.mesh,verts=[];
m.traverse(o=>{if(!o.isSkinnedMesh||!o.visible)return;const at=o.geometry.attributes,sk=o.skeleton;let ok=[];for(let i=0;i<at.position.count;i++){let weight=0;for(let j=0;j<4;j++){const b=sk.bones[at.skinIndex.getComponent(i,j)]?.name;if(/^(hand|thumb.*|index.*|middle.*|ring.*|pinky.*)_l$/.test(b||''))weight+=at.skinWeight.getComponent(i,j)}if(weight>.72)ok.push(i)}if(ok.length)verts.push([o,ok]);});

// Check the rendered skin, not just palm-bone targets. The watch is a separate
// accessory and excluded. Probe the actual top of the case with vertical rays.
const body=verts.find(([o])=>o.name==='actor01_face');assert.ok(body&&body[1].length>1500);
const container=set.getObjectByName('return_tablet'),ray=new T.Raycaster(),V=new T.Vector3(),Q=new T.Vector3(),I=new T.Matrix4(),down=new T.Vector3(0,-1,0);
let states=0,skinSamples=0,slab=0,holdSamples=0,mostGap=0,leastGap=9,worstPenetration=0;
const [mesh,idx]=body;
for(let n=0;n<=380;n++){
 const t=n/20;perform(a,motion.block(clip,'denis',t,footing,still),{},t,15+t,'measured',null);a.group.updateMatrixWorld(true);
 motion.applyProps(w,clip,t,T,B);scene.updateMatrixWorld(true);mesh.skeleton.update();I.copy(container.matrixWorld).invert();const probes=[];
 for(const i of idx){
  const v=mesh.getVertexPosition(i,V).applyMatrix4(mesh.matrixWorld),q=Q.copy(v).applyMatrix4(I);skinSamples++;
  if(v.x>-.849&&v.x<.849&&v.z>-.419&&v.z<.359&&v.y<.9985&&v.y>.954)slab++;
  if(t>=2.4&&t<=7.8&&Math.abs(q.x)<=.133&&Math.abs(q.z)<=.089&&q.y<.039)probes.push([q.y,v.x,v.z,v.y]);
 }
 if(t>=2.4&&t<=7.8){
  probes.sort((a,b)=>a[0]-b[0]);let best=9;
  for(const [,x,z,y] of probes){
    ray.set(V.set(x,1.30,z),down);const hit=ray.intersectObject(container,true)[0];if(hit){const gap=y-hit.point.y;best=Math.min(best,gap);}
  }
  assert.ok(best<.0055&&best>-.00165,'actual closest skin-case top gap '+best+'m at '+t);
  leastGap=Math.min(leastGap,best);mostGap=Math.max(mostGap,best);worstPenetration=Math.max(worstPenetration,-best);holdSamples++;
 }
 states++;
}
assert.equal(slab,0,'hand skin intersects desktop slab');assert.equal(states,381);assert.ok(holdSamples>=100);
console.log(JSON.stringify({states,handVertices:idx.length,skinSamples,slab,holdSamples,leastGapMm:+(leastGap*1000).toFixed(3),mostGapMm:+(mostGap*1000).toFixed(3),worstPenetrationMm:+(worstPenetration*1000).toFixed(3)}));
