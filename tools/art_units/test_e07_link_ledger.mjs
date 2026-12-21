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
const roles={denis:'01',vera:'02',timur:'07',asya:'08',gleb:'11',lida:'06',adulta:'14',adultb:'15',worker:'04',porterc:'18',porterd:'19',porterb:'17'};
const plans=[5,6,7,8],paths=plans.map(n=>units['E07.S03.P0'+n].clip);
const raw=paths.map(json),clip=raw.map(x=>readClip(x,stage.curve));
async function world(i){
 const scene=new T.Scene(),camera=new T.PerspectiveCamera(42,16/9,.06,110),place=(await mdl('assets/visual/e07_civic_link.glb')).clone(true);
 const layer=units['E07.S03.P0'+plans[i]].dressing.model;stage.attachDressing(place,await mdl(layer));scene.add(place);
 const actors={};for(const r of Object.keys(raw[i].actors)){
  const a=actors[r]=stage.actorFrom(await mdl('assets/visual/actor'+roles[r]+'.glb'),r,new T.Texture());stage.dressVisible(a,'command');scene.add(a.group);
 }
 const w={n:{},scenery:place,actors};
 function pose(t,rays){
  for(const [r,a] of Object.entries(actors)){
   stage.perform(a,block(clip[i],r,t,stage.footing,stage.still),{},t+(i<2?77:93),t,'measured','R1');a.group.updateMatrixWorld(true);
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
 return {pose,actors,point,seen};
}
test('The two physical receipts, separate desks, the jammed stock tag and metal lid are visible from authored seats',async()=>{
 for(const [i,c] of clip.entries()){
  const w=await world(i),stats={},faults=[];let min=Infinity;
  function gap(role,side,q,t){
   const b=w.actors[role].bones,actual=b['hand_'+side].getWorldPosition(new T.Vector3()).lerp(b['middle_01_'+side].getWorldPosition(new T.Vector3()),.68);
   const v=actual.distanceTo(q),k=role+'_'+side;if(!stats[k]||stats[k].v<v)stats[k]={v,t:t.toFixed(2)};
  }
  for(let n=0;n<=raw[i].duration*5;n++){
   const t=n*.2;w.pose(t,false);
   const pts=Object.keys(raw[i].actors).map(r=>block(c,r,t,stage.footing,stage.still));
   for(let j=0;j<pts.length;j++)for(let k=j+1;k<pts.length;k++)min=Math.min(min,Math.hypot(pts[j].pos.x-pts[k].pos.x,pts[j].pos.z-pts[k].pos.z));
   if(i<2){
    if(t>=2.85&&t<=5.39)gap('denis','r',stage.B(-2.61,14.83,1.049),t);
    if(t>=4.6&&t<=7.23)gap('vera','l',stage.B(2.95,12.87,1.048),t);
   }else{
    if(t>=1.65&&t<=11.95)gap('porterb','l',w.point('f7_hinged_lid',[-.047,-.398,.027]),t);
    if(t>=2.58&&t<=5.4)gap('porterb','r',w.point('f7_bent_label',[0,.024,.022]),t);
   }
  }
  const qs=[
   [[3.1,'f7_doc_d',[-2.63,14.93,1.035],['denis']],[5.2,'f7_doc_d',[-2.63,14.93,1.035],['denis']],[8.5,'head:asya',[0,0,0],['asya']]],
   [[3.2,'head:asya',[0,0,0],['asya']],[4.8,'f7_doc_v',[2.93,12.73,1.035],['vera']],[6.9,'f7_doc_v',[2.93,12.73,1.035],['vera']]],
   [[3.3,'f7_hinged_lid',[-.047,-.398,.027],['porterb']],[7.2,'f7_hinged_lid',[-.047,-.398,.027],['porterb']],[11.3,'f7_hinged_lid',[-.047,-.398,.027],['porterb']]],
   [[2.78,'f7_bent_label',[.028,.027,.02],['porterb']],[4.62,'f7_bent_label',[.028,.027,.02],['porterb']],[9.2,'f7_hinged_lid',[.056,-.398,.027],['porterb']]]
  ][i];
  for(const [t,n,pos,allow] of qs){w.pose(t,true);const q=n.startsWith('head:')?w.actors[n.slice(5)].bones.head.getWorldPosition(new T.Vector3()):w.point(n,pos);const e=w.seen(q,[...allow,n]);if(e)faults.push(t+': '+e);}
  console.log(plans[i],JSON.stringify(stats),min,faults);assert.ok(Math.max(...Object.values(stats).map(x=>x.v))<.055,'actual contact');assert.ok(min>.42,'body centers '+min);assert.equal(faults.length,0,faults.join(';'));
 }
});
