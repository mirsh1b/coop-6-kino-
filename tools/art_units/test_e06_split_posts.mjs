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
const plan=read('art/units/E06.json').shots,results=[],fails=[];
for(const i of [3,4,5,6]){
 const key='E06.S05.P0'+i,g=plan[key],raw=read(g.performances[i<5?'R1':'R2'].clip),clip=motion.readClip(raw,curve),scene=new T.Scene(),set=(await geom(g.model)).clone(true),d=(await geom(g.dressing.model)).clone(true);set.add(d);scene.add(set);
 const cast={};for(const db of g.cast){const a=cast[db.role]=actorFrom(await geom(db.model),db.role,null);dressVisible(a,raw.actors[db.role].costume==='everyday'?'everyday':'patrol');scene.add(a.group);}
 const w={n:{},scenery:set,actors:cast},cam=new T.PerspectiveCamera(42,16/9,.06,110);scene.add(cam);
 const probe=i===3?'return_tablet':i===6?'gate_chart_fold':'relief_satchel',p=set.getObjectByName(probe);assert(p);
 const rr={key,states:0,hands:0,worst:{},optics:[],wrapMounts:0,occlusion:[]};let outcomes=0;
 const marks=[3,6,8,10,13,16];const ray=new T.Raycaster();
 for(const t of Array.from({length:77},(_,k)=>k/4)){
  for(const [role,a] of Object.entries(cast)){const st=motion.block(clip,role,t,footing,still);perform(a,st,{},t,t,'measured',null);a.group.updateMatrixWorld(true);}
  motion.applyProps(w,clip,t,T,B);motion.frameCamera(cam,clip,t,T,B);scene.updateMatrixWorld(true);
  for(const [r,a] of Object.entries(raw.actors))for(const [side,h] of Object.entries(a.hands||{})){
   const q=motion.sample(h.keys,t);if(q[3]<.989)continue;const b=cast[r].bones,actual=W(b['hand_'+side]).lerp(W(b['middle_01_'+side]),.68),err=actual.distanceTo(B(...q));const id=r+':'+side;
   if(!rr.worst[id]||rr.worst[id].m<err)rr.worst[id]={m:round(err),t};rr.hands++;
   // Actual authored seam on the moving model, not just the IK target value.
   // The sender now pushes with the deformed fingertips, not the anatomical palm center.
   // test_e06_tablet_skin.mjs measures that real surface throughout approach, slide and release.
   let local=null;if(i===3 && r==='adulta')local=[.113,.029,-.066];
   if(i===4||i===5)local=[r==='adultb'?.058:-.058,.025,.013];
   if(i===6&&side==='r'&&t<=10.25)local=[-.14,.010,-.139];
   if(local){const reached=p.localToWorld(new T.Vector3(...local)),gap=reached.distanceTo(actual);rr.edgeSamples=(rr.edgeSamples||0)+1;
    if(!rr.worstEdge||gap>rr.worstEdge.m)rr.worstEdge={m:round(gap),t,id};
   }
  }
  for(const [id,p] of Object.entries(raw.props))if(p.worn){
   const b=cast[p.worn.actor].bones[p.worn.bone],q=b.getWorldQuaternion(new T.Quaternion());
   const target=W(b).add(new T.Vector3(...p.worn.offset).applyQuaternion(q)),node=set.getObjectByName(id);assert(node.visible);assert(target.distanceTo(W(node))<.00001);rr.wrapMounts++;
  }
  if(marks.includes(t)){
   const goal=p.localToWorld(i===3?new T.Vector3(0,.026,0):i===6?new T.Vector3(.028,.004,-.120):new T.Vector3(0,-.116,0));
   const uv=goal.clone().project(cam),delta=goal.clone().sub(cam.position);ray.set(cam.position,delta.clone().normalize());ray.near=cam.near;ray.far=delta.length()+.045;
   for(const a of Object.values(cast))a.mesh.traverse(o=>{if(o.isSkinnedMesh&&o.visible){o.skeleton.update();o.computeBoundingSphere();if(o.boundingBox)o.computeBoundingBox();}});
   const hits=ray.intersectObjects([set,...Object.values(cast).map(a=>a.mesh)],true);let hit=null,owner=null;
   for(const h of hits){let v=true,pr=h.object,belongs=false;while(pr){if(!pr.visible){v=false;break;}if(pr===p)belongs=true;pr=pr.parent;}if(v){hit=h;owner=belongs;break;}}
   const ins=uv.z>=-1&&uv.z<=1&&Math.abs(uv.x)<=.96&&Math.abs(uv.y)<=.96,vis=ins&&owner;if(vis)outcomes++;
   rr.optics.push([t,round(uv.x),round(uv.y),ins,vis,hit?.object?.name||null]);
  } rr.states++;
 }
 if(!rr.hands||!rr.edgeSamples||rr.worstEdge.m>.003||!Object.values(rr.worst).every(x=>x.m<=.008)||outcomes<(i===3?5:i===6?3:6))fails.push(key);
 results.push(rr);
}
console.log(JSON.stringify({geometry:results,fails}));if(fails.length)process.exitCode=2;
