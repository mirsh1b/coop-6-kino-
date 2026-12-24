import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as T from '../../assets/visual/vendor/three.mjs';
import {GLTFLoader} from '../../assets/visual/vendor/gltf.mjs';
import {readClip,sample,frameCamera,applyProps,block} from '../../assets/visual/motion.mjs';
const root=new URL('../../',import.meta.url),visual=new URL('assets/visual/',root);
const get=p=>fs.readFileSync(new URL(p,root)),json=p=>JSON.parse(get(p));
const src=get('assets/visual/stage.mjs').toString().replace(/(['"])\.\//g,'$1'+visual.href)+'\nexport {curve,footing,still,actorFrom,perform,B,dressVisible};';
const stage=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'));
const units=json('art/units/E07.json').shots;
const cache=new Map(),mdl=async p=>{if(!cache.has(p))cache.set(p,visualModel(p));return cache.get(p)};
async function visualModel(path){
 const b=get(path),o=20+b.readUInt32LE(12),doc=JSON.parse(b.subarray(20,o));
 delete doc.images;delete doc.textures;delete doc.samplers;
 for(const mat of doc.materials||[])for(const field of [mat,mat.pbrMetallicRoughness||{}])for(const k of Object.keys(field))if(k.toLowerCase().includes('texture'))delete field[k];
 const j=Buffer.from(JSON.stringify(doc)),n=(j.length+3)&~3,h=Buffer.alloc(20+n,32);b.copy(h,0,0,20);h.writeUInt32LE(n,12);j.copy(h,20);
 const bytes=Buffer.concat([h,b.subarray(o)]);bytes.writeUInt32LE(bytes.length,8);
 return (await new GLTFLoader().parseAsync(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),'')).scene;
}
const roles={denis:'01',vera:'02',timur:'07',asya:'08',gleb:'11',lida:'06',adulta:'14',adultb:'15',worker:'04'};
const paths=[1,2].map(n=>units['E07.S03.P0'+n].clip);
const raw=paths.map(json),clip=raw.map(x=>readClip(x,stage.curve));
async function world(i){
 const scene=new T.Scene(),camera=new T.PerspectiveCamera(42,16/9,.06,110),place=(await mdl('assets/visual/e07_civic_link.glb')).clone(true);
 const layer=units['E07.S03.P0'+(i+1)].dressing.model;stage.attachDressing(place,await mdl(layer));scene.add(place);
 const actors={};for(const r of Object.keys(raw[i].actors)){
  const a=actors[r]=stage.actorFrom(await mdl('assets/visual/actor'+roles[r]+'.glb'),r,new T.Texture());stage.dressVisible(a,'command');scene.add(a.group);
 }
 const w={n:{},scenery:place,actors};
 function pose(t,rays){
  for(const [r,a] of Object.entries(actors)){
   stage.perform(a,block(clip[i],r,t,stage.footing,stage.still),{},t+54,t,'measured','R1');a.group.updateMatrixWorld(true);
   if(rays)a.mesh.traverse(o=>{if(o.isSkinnedMesh){o.skeleton.update();o.computeBoundingSphere();if(o.boundingBox)o.computeBoundingBox();}});
  }
  applyProps(w,clip[i],t,T,stage.B);scene.updateMatrixWorld(true);frameCamera(camera,clip[i],t,T,stage.B);camera.updateMatrixWorld(true);
 }
 const point=(n,p)=>place.getObjectByName(n).localToWorld(stage.B(...p));
 function seen(q,allow){
  const v=q.clone().project(camera);if(Math.abs(v.x)>.90||Math.abs(v.y)>.9||Math.abs(v.z)>=1)return 'frustum '+v.toArray().map(x=>x.toFixed(2)).join('/');
  const d=q.clone().sub(camera.position),rc=new T.Raycaster(camera.position,d.clone().normalize(),.06,d.length()-.034);
  const hits=rc.intersectObjects([place,...Object.values(actors).map(a=>a.mesh)],true);
  const h=hits.find(x=>{for(let obj=x.object;obj;obj=obj.parent){if(!obj.visible||allow.includes(obj.name)||allow.some(n=>obj===actors[n]?.mesh))return false;}return true;});
  if(!h)return '';let n=h.object;while(n&&!Object.entries(actors).find(([_,a])=>n===a.mesh))n=n.parent;
  return n?Object.keys(actors).find(r=>actors[r].mesh===n):h.object.name;
 }
 return {pose,actors,point,seen,camera,place};
}
test('Both R1 POVs, contact with the actual grip, supported cases and a real sightline to the action',async()=>{
 for(const [i,c] of clip.entries()){
  const w=await world(i),stats={},faults=[];
  function gap(role,side,node,loc,t){
   const b=w.actors[role].bones,actual=b['hand_'+side].getWorldPosition(new T.Vector3()).lerp(b['middle_01_'+side].getWorldPosition(new T.Vector3()),.68);
   const v=actual.distanceTo(w.point(node,loc)),k=role+'_'+side;
   if(!stats[k]||stats[k].v<v)stats[k]={v,t:t.toFixed(2)};
  }
  for(let n=0;n<116;n++){
   const t=n*.2;w.pose(t,false);
   if(t>=2.2)gap('worker','l','f7_portable_monitor',[.009,-.013,.119],t);
   if(t>=4.7&&t<=5.2)gap('worker','r','f7_portable_monitor',[.084,-.076,.046],t);
   for(const [role,id,holdT] of [['adulta','a',19.75],['adultb','b',20.65]])if(sample(c.actors.get(role).hands.l.keys,t)[3]>=.95)for(const [side,sign] of [['l',-1],['r',1]])gap(role,side,'civic_crate_'+id,[sign*.209,0,.139],t);
  }
  for(const [t,n,pos,allow] of (i===0?[[2.2,'f7_portable_monitor',[0,-.071,.04],['worker']],[4.0,'f7_portable_monitor',[.07,-.071,.04],['worker']],[5.3,'f7_portable_monitor',[.083,-.071,.048],['worker']],[18.7,'civic_crate_a',[0,0,.279],['adulta']]]:[[3.6,'f7_portable_monitor',[0,-.013,.119],['worker']],[5.3,'f7_portable_monitor',[0,0,.08],['worker']],[19.2,'civic_crate_b',[0,0,.281],['adultb']],[18.6,'civic_crate_a',[0,0,.28],['adulta']]])){
   w.pose(t,true);const err=w.seen(w.point(n,pos),[...allow,n]);if(err)faults.push(t+': '+err);
  }
  console.log('role '+i,JSON.stringify(stats),JSON.stringify(faults));
  assert.ok(Math.max(...Object.values(stats).map(x=>x.v))<.026,'actual palm on grip');assert.equal(faults.length,0,'occluders: '+faults.join(','));
 }
});
test('Denis keeps the real incoming case in view, not the inner side of his own uniform',async()=>{
 const w=await world(0), bad=[], blocked=[];
 for(const t of [13,13.25,13.5,13.75,14,14.25,14.31,14.5,14.75,15,15.25,15.5,15.75,16,16.25,16.5,16.75]){
  w.pose(t,true);const key='civic_crate_a', errors=[-.13,0,.13].map(x=>w.seen(w.point(key,[x,0,.279]),[key]));
  const a=w.point(key,[-.13,0,.279]).project(w.camera), b=w.point(key,[.13,0,.279]).project(w.camera);
  assert.ok(Math.hypot((b.x-a.x)*480,(b.y-a.y)*270)>40,'not readable at 960×540 / '+t);
  if(errors.some(Boolean))bad.push([t,errors]);if(errors.some(v=>v==='denis'))blocked.push(t);
 }
 assert.deepEqual(bad,[],'all three real material marks must be unobstructed');assert.deepEqual(blocked,[],'own uniform blocked real subject');
});
test('The observer’s near coat cannot cover the receiving hands as the cases settle',async()=>{
 const w=await world(0),ray=new T.Raycaster(),uv=new T.Vector2(),blocked=[];
 // Only optical clearance, not a proof of the whole performance. An actual
 // sleeve near the very bottom of a downward POV is fine; the middle/lower
 // work area must not be a back-facing torso a few centimetres from the lens.
 for(const t of [19.5,20,20.5,21,21.5,22,22.134,22.5,22.9,23]){
  w.pose(t,false);const own=w.actors.denis.group;own.traverseVisible(o=>{if(o.isSkinnedMesh){o.skeleton.update();o.computeBoundingSphere();if(o.boundingBox)o.computeBoundingBox();}});
  for(const x of [-.40,0,.40])for(const y of [-.66,-.44,-.22,0]){
   ray.setFromCamera(uv.set(x,y),w.camera);ray.near=.06;ray.far=.40;
   const hit=ray.intersectObject(own,true).find(h=>{for(let o=h.object;o;o=o.parent)if(!o.visible)return false;return true;});
   if(hit)blocked.push([t,x,y,hit.distance]);
  }
 }
 assert.deepEqual(blocked,[],'own coat across main action');
 const middle=json(units['E07.S03.P05'].clip).camera[0].slice(1);
 for(const id of ['P01','P03'])assert.deepEqual(json(units['E07.S03.'+id].clip).camera.at(-1).slice(1),middle,'inherited continuous lens');
});
test('Carriers lower both cases onto the board without their legs entering either shell',async()=>{
 const w=await world(0),v=new T.Vector3(),inv=new T.Matrix4(),parts=[];
 for(const [role,id]of [['adulta','a'],['adultb','b']]){
  const skins=[];w.actors[role].group.traverseVisible(m=>{
   if(!m.isSkinnedMesh)return;const {position,skinWeight,skinIndex}=m.geometry.attributes,ids=[];
   for(let j=0;j<position.count;j++){let bone='',weight=-1;for(let k=0;k<4;k++){
    const wt=skinWeight.getComponent(j,k);if(wt>weight){weight=wt;bone=m.skeleton.bones[skinIndex.getComponent(j,k)]?.name||'';}
   }if(/thigh|calf|foot|ball/i.test(bone))ids.push(j);}
   if(ids.length)skins.push([m,ids]);
  });assert.ok(skins.length>0);parts.push({role,id,skins});
 }
 const shells=['a','b'].map(id=>w.place.getObjectByName('civic_crate_'+id));let worst=0,worstAt=null;
 for(let f=0;f<=70;f++){
  const t=19.5+f*.05;w.pose(t,false);
  const local=shells.map(o=>new T.Matrix4().copy(o.matrixWorld).invert());
  for(const {id,skins} of parts)for(const [m,ids] of skins){
   m.skeleton.update();for(const [si,M] of local.entries()){inv.multiplyMatrices(M,m.matrixWorld);
    for(const j of ids){m.getVertexPosition(j,v);v.applyMatrix4(inv);
     // Solid case body from e07_civic_auto, not its looser bounding sphere.
     const d=Math.min(.1935-Math.abs(v.x),.1725-Math.abs(v.z),v.y-.0005,.2335-v.y);if(d>worst){worst=d;worstAt=[t,id,si,v.toArray()];}}
   }
  }
 }
 assert.ok(worst<.002,'leg penetration in solid case '+(worst*1000).toFixed(2)+' mm at '+JSON.stringify(worstAt));
 for(const id of ['a','b']){const k=raw[0].props['civic_crate_'+id].transform.at(-1),[x,y]=k.slice(1,3);
  assert.ok(Math.abs(x+2.9)+.1935<.495&&Math.abs(y-13.8)+.1725<.335,'the whole case base is on the physical top board');}
 console.log('Both carriers vs both cases, 71 poses, worst overlap mm:',(worst*1000).toFixed(3));
});
test('Cuts inherit the preceding eyes, footprints, car and exactly two cases; no interpenetrating cast routes',()=>{
 for(const [i,p] of raw.entries()){
  const source=json(units['E07.S02.P0'+(7+i)].clip);assert.deepEqual(p.camera[0].slice(1),source.camera.at(-1).slice(1));assert.equal(p.duration,23);
  for(const [role,a] of Object.entries(source.actors)){
   const now=p.actors[role];assert.deepEqual(now.root[0].slice(1),a.root.at(-1).slice(1));
   for(const side of ['l','r'])assert.deepEqual(now.feet[side][0].slice(1),a.feet[side].at(-1).slice(1),role+side);
  }
  for(const n of ['civic_crate_a','civic_crate_b','civic_wagon','civic_mirror','civic_windows']){
   assert.deepEqual(p.props[n].transform[0].slice(1),source.props[n].transform.at(-1).slice(1),n);
  }
  for(const n of ['civic_crate_a','civic_crate_b']){
   const q=p.props[n].transform.at(-1);assert.ok(Math.abs(q[1]+2.9)<.33&&Math.abs(q[2]-13.8)<.2&&Math.abs(q[3]-.167)<1e-5);
  }
  const ids=Object.keys(p.actors),c=clip[i];let min=Infinity;
  for(let n=0;n<=230;n++){
   const pts=ids.map(r=>block(c,r,n*.1,stage.footing,stage.still));
   for(let j=0;j<pts.length;j++)for(let k=j+1;k<pts.length;k++){const a=pts[j],b=pts[k];const d=a.pos?Math.hypot(a.pos.x-b.pos.x,a.pos.z-b.pos.z):Math.hypot(a.x-b.x,a.y-b.y);min=Math.min(min,d);}
  }
  assert.ok(min>.48,'minimum torso spacing '+min);
 }
});
