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
const plan=read('art/units/E10.json').shots,results=[],fails=[];
for(const tag of ['B','C','D'])for(const i of [1,2]){
 const key='E10.S06'+tag+'.P0'+i,g=plan[key],raw=read(g.performances[tag].clip),clip=motion.readClip(raw,curve),scene=new T.Scene(),set=(await geom(g.model)).clone(true),d=(await geom(g.dressing.model)).clone(true);set.add(d);scene.add(set);
 const cast={};for(const db of g.cast){if(g.cast.find(x=>x.role===db.role)?.when?.eq||db.role==='vera'&&tag==='D')continue;
  const a=cast[db.role]=actorFrom(await geom(db.model),db.role,null);dressVisible(a,raw.actors[db.role].costume==='everyday'?'everyday':['denis','vera'].includes(db.role)?'elite':'trainee');scene.add(a.group);}
 const w={n:{},scenery:set,actors:cast},cam=new T.PerspectiveCamera(42,16/9,.06,110);scene.add(cam);
 const rr={key,states:0,hands:0,worst:{},optics:[],subjectVisible:0,carriedWorst:0,carriedSamples:0},marks=tag==='B'?(i===1?[2.75,5.75,6.50,6.75,8.75,10,12]:[2,3.75,5,6.25,7,9,10,12]):tag==='C'?[1.25,2.5,4,5.5,7,8.5,10,12]:[1,2.5,4.5,6.5,8,9,10.5,12]; const ray=new T.Raycaster(),isVisible=o=>{for(let obj=o;obj;obj=obj.parent)if(!obj.visible)return false;return true;};
 const inter=(o,t)=>{const pp=o.localToWorld(t.clone()),uv=pp.clone().project(cam),delta=pp.clone().sub(cam.position);ray.set(cam.position,delta.clone().normalize());ray.near=cam.near;ray.far=delta.length()+.045;
  const hits=ray.intersectObjects([set,...Object.values(cast).map(a=>a.mesh)],true);let hit=null,owner=false;
  for(const h of hits)if(isVisible(h.object)){hit=h;for(let pr=h.object;pr;pr=pr.parent)if(pr===o)owner=true;break;}
  return [round(uv.x),round(uv.y),Math.abs(uv.x)<=.97&&Math.abs(uv.y)<=.97&&uv.z>=-1&&uv.z<=1&&owner,hit?.object?.name||null];};
 for(const t of Array.from({length:49},(_,k)=>k/4)){
  for(const [role,a] of Object.entries(cast)){const st=motion.block(clip,role,t,footing,still);perform(a,st,{},t,t,'measured',null);a.group.updateMatrixWorld(true);}
  motion.applyProps(w,clip,t,T,B);motion.frameCamera(cam,clip,t,T,B);scene.updateMatrixWorld(true);
  for(const [r,a] of Object.entries(cast))for(const [side,h] of Object.entries(raw.actors[r].hands||{})){
   const q=motion.sample(h.keys,t);if(q[3]<.989)continue;const b=a.bones,actual=W(b['hand_'+side]).lerp(W(b['middle_01_'+side]),.68),err=actual.distanceTo(B(...q));const id=r+':'+side;if(!rr.worst[id]||rr.worst[id].m<err)rr.worst[id]={m:round(err),t};rr.hands++;
   // Physical grip anchors local to the moving mesh; never infer contact from IK target alone.
   let ob=null,v=[];
   if(tag==='B'&&r==='major'){ob='podium_desk_lamp';v=[.056,.047,.045];}
   if(tag==='B'&&/portera|porterb/.test(r)){ob='family_bench';v=[r==='portera'?-.58:.58,-.005,-.07];}
   if(tag==='B'&&r==='adultb'){ob='family_parcel';v=[-.067,-.007,.038];}
   if(tag==='B'&&r==='adulta'){ob='family_parcel';v=[.062,-.008,-.025];}
   if(tag==='C'&&r==='porterc'){ob='dispatch_file';v=[.108,.024,.07];}
   if(tag==='C'&&r==='archivist'){ob='pending_box';v=[side==='r'?-.145:.145,.145,-.08];}
   if(tag==='D'){
    const gate=['marina','archivist','adulta'].includes(r),sf=gate?1:-1;
    if(r==='marina'||r==='porterd'){ob='door_station_'+(gate?'a':'b');v=[.055*sf,.876,-.208];}
    if(r==='archivist'||r==='adultb'){ob=(gate?'gate':'entry')+'_single_leaf';v=[-.075*sf,.010,-.042];}
    if(r==='adulta'||r==='portere'){ob=(gate?'gate':'entry')+'_single_leaf';v=[.073*sf,.009,.048];}
   }
   if(ob){const here=set.getObjectByName(ob).localToWorld(new T.Vector3(...v));const dif=here.distanceTo(actual);if(dif>rr.carriedWorst){rr.carriedWorst=round(dif);rr.worstAnchor=[r,side,ob,t];}rr.carriedSamples++;}
  }
  if(tag==='B'){const face=set.getObjectByName('podium_warm_face'),lamp=set.getObjectByName('podium_practical_light');assert(face&&lamp.isLight);assert.equal(isVisible(lamp),t<6.62);}
  if(marks.includes(t)){
   for(const a of Object.values(cast))a.mesh.traverse(o=>{if(o.isSkinnedMesh&&o.visible){o.skeleton.update();o.computeBoundingSphere();if(o.boundingBox)o.computeBoundingBox();}});
   let goal,v;
   if(tag==='B'&&i===1){const early=t<8;if(early){goal='podium_desk_lamp';v=new T.Vector3(.05,.042,.045);}else{goal='unawarded_folder';v=new T.Vector3(0,.032,0);}}
   if(tag==='B'&&i===2){const parcel=t>=5&&t<=7;goal=parcel?'family_parcel':'family_bench';v=parcel?new T.Vector3(.02,-.07,.088):new T.Vector3(.1,.022,.03);}
   if(tag==='C'){goal=i===1?'dispatch_file':'pending_box';v=i===1?new T.Vector3(0,.032,0):new T.Vector3(.02,.173,.125);}
   if(tag==='D'){const gate=i===1;goal=t<6?'door_station_'+(gate?'a':'b'):(gate?'gate':'entry')+'_single_leaf';v=t<6?new T.Vector3(-.25,.899,.15):new T.Vector3(0,.002,0);}
   const x=inter(set.getObjectByName(goal),v);rr.optics.push([t,goal,...x]);if(x[2])rr.subjectVisible++;
  }rr.states++;
 }
 if(rr.carriedWorst>.002||!rr.hands||!rr.carriedSamples||rr.subjectVisible!==marks.length)fails.push(key);results.push(rr);
}
console.log(JSON.stringify({geometry:results,fails}));if(fails.length)process.exitCode=2;
