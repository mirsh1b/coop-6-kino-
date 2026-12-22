// Actual High skinning, shot cameras and prop occlusion on a CPU (not playback).
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';

const base=path.resolve('assets/visual'),prefix=pathToFileURL(base+'/').href;
const T=await import(prefix+'vendor/three.mjs'),{GLTFLoader}=await import(prefix+'vendor/gltf.mjs');
const {readClip,block,applyProps,frameCamera}=await import(prefix+'motion.mjs');
const code=fs.readFileSync(base+'/stage.mjs','utf8').replace(/(['"])\.\//g,'$1'+prefix)+'\nexport {curve,footing,still,actorFrom,perform,B,dressVisible};';
const {curve,footing,still,actorFrom,perform,B,dressVisible}=await import('data:text/javascript;base64,'+Buffer.from(code).toString('base64'));
const read=p=>JSON.parse(fs.readFileSync(p)), cache=new Map();
async function geometries(f) {
 if(cache.has(f))return cache.get(f);
 const raw=fs.readFileSync(f),n=raw.readUInt32LE(12),doc=JSON.parse(raw.subarray(20,n+20));
 delete doc.images;delete doc.textures;delete doc.samplers;
 for(const m of doc.materials||[])for(const v of [m,m.pbrMetallicRoughness||{}])for(const k of Object.keys(v))if(k.toLowerCase().includes('texture'))delete v[k];
 const b=Buffer.from(JSON.stringify(doc)),head=Buffer.alloc(20+((b.length+3)&~3),32);
 raw.copy(head,0,0,20);head.writeUInt32LE(head.length-20,12);b.copy(head,20);
 const out=Buffer.concat([head,raw.subarray(20+n)]);out.writeUInt32LE(out.length,8);
 const s=(await new GLTFLoader().parseAsync(out.buffer.slice(out.byteOffset,out.byteOffset+out.byteLength),'')).scene;
 cache.set(f,s);return s;
}
const wpos=o=>o.getWorldPosition(new T.Vector3()), mm=m=>Math.round(m*10000)/10;
const cat=read('art/units/E09.json').shots, results=[];
for(const num of process.argv.slice(2).filter(x=>!x.startsWith('-')).map(Number)) {
 const g=cat['E09.S06.P'+String(num).padStart(2,'0')],raw=read(g.clip),cl=readClip(raw,curve);
 const scenario=Object.keys(g.performances)[0],next=({T:'timur',A:'asya',L:'lida'})[scenario[1]],owner=scenario[0];
 const focus=(owner==='D')===(num%2===1)?next:owner==='D'?'vera':'denis';
 const c=new T.PerspectiveCamera(42,16/9,.06,110),s=new T.Scene(),d=(await geometries(g.model)).clone(true);
 d.add((await geometries(g.dressing.model)).clone(true));s.add(c,d);
 const cast={};
 for(const r of g.cast){const a=cast[r.role]=actorFrom(await geometries(r.model),r.role,null);dressVisible(a,'elite');s.add(a.group);}
 const world={n:{},scenery:d,actors:cast},ray=new T.Raycaster(), counts={}, details=[],errors={};
 const short=process.argv.includes('--short');
 const sampleTimes=short?[.8,4.35,8.35,10.75,11.8,13.2,15.2,17.4,19.1,21.5]:Array.from({length:44},(_,i)=>i*.5+.25);
 const opticalWanted=process.argv.includes('--samples');
 let minimumBetween=100, movement={};
 for(const t of sampleTimes){
  const skin=[];
  for(const [role,a]of Object.entries(cast)){
   const st=block(cl,role,t,footing,still);perform(a,st,{},t,t,'measured',null);a.group.updateMatrixWorld(true);
   const v=a.group.position.clone(),q=(movement[role]??={travel:0,pos:v});q.travel+=q.pos.distanceTo(v);q.pos=v;
   for(const [side,h] of Object.entries(st.hands)) {
    if(h.values[3]>.989){
     const key=role+':'+side,k=(errors[key]??={n:0,max:0,over25:[]});
     const v=wpos(a.bones['hand_'+side]).lerp(wpos(a.bones['middle_01_'+side]),.68);
     const err=v.distanceTo(B(...h.values));k.n++;k.max=Math.max(k.max,err);
     if(err>.025)k.over25.push([t,mm(err)]);
    }
   }
   a.mesh.traverse(o=>{if(o.isSkinnedMesh&&o.visible){o.skeleton.update();o.computeBoundingSphere();if(o.boundingBox)o.computeBoundingBox();skin.push(o);}});
  }
  const pos=Object.values(cast).map(q=>q.group.position);
  for(let i=0;i<pos.length;i++)for(let j=i+1;j<pos.length;j++)minimumBetween=Math.min(minimumBetween,pos[i].distanceTo(pos[j]));
  applyProps(world,cl,t,T,B);frameCamera(c,cl,t,T,B);s.updateMatrixWorld(true);
  function visibility(label,o,goal){
    if(!o?.visible)return null;
    const c0=(counts[label]??={tot:0,inside:0,visible:0,occluded:{}});c0.tot++;
    const uv=goal.clone().project(c);
    if(Math.max(Math.abs(uv.x),Math.abs(uv.y))>.91||uv.z<-.999||uv.z>1)return ['out',...uv.toArray().map(x=>Math.round(100*x)/100)];
    c0.inside++;const delta=goal.clone().sub(c.position);
    ray.set(c.position,delta.clone().normalize());ray.near=c.near;ray.far=delta.length()+.085;
    for(const h of ray.intersectObjects([d,...skin],true)){
     let hit=h.object.name,visible=true,isSelf=false;
     for(let q=h.object;q;q=q.parent){
      if(!q.visible)visible=false;
      if(q===o)isSelf=true;
      for(const[k,a]of Object.entries(cast))if(q===a.group)hit=k;
     }
     if(!visible||h.object.material?.transparent&&h.object.material.opacity<.73)continue;
     // A foreground limb of the same performer is not a visible face.
     if(isSelf&&(!cast[label]||h.point.distanceTo(goal)<.165)){c0.visible++;return ['visible',...uv.toArray().map(x=>Math.round(100*x)/100)];}
     c0.occluded[hit]=(c0.occluded[hit]||0)+1;return [hit,...uv.toArray().map(x=>Math.round(100*x)/100)];
    }
    return ['none',...uv.toArray().map(x=>Math.round(100*x)/100)];
  }
  const labels=t<8.5?[focus]:focus===next?[focus,'handoff_tally','handoff_button']: [focus,'handoff_copy','handoff_receiver'];
  const row={t};
  for(const label of labels){const o=cast[label]?.group??d.getObjectByName(label);if(!o)continue;
   const point=cast[label]?wpos(cast[label].bones.head).lerp(wpos(cast[label].bones.neck_01),.11):new T.Box3().setFromObject(o).getCenter(new T.Vector3());
   row[label]=visibility(label,o,point);
  }
  if(opticalWanted)details.push(row);
 }
 const contacts=Object.fromEntries(Object.entries(errors).map(([k,v])=>[k,{n:v.n,maxMm:mm(v.max),over25:v.over25}]));
 results.push({num,scenario,focus,sampledInstants:sampleTimes.length,counts,contacts,closestActorsMm:mm(minimumBetween),travelM:Object.fromEntries(Object.entries(movement).map(([k,v])=>[k,Math.round(v.travel*100)/100])),...(opticalWanted?{details}:{})});
}
assert(results.length);
console.log(JSON.stringify({kind:'CPU stage geometry, not client audio/video',results},null,2));
