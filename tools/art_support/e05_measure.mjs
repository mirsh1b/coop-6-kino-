// CPU diagnostic: the actual game's rig, limb solver and both cameras, no screenshots or music.
// CLI: node tools/art_support/e05_measure.mjs 6 . ; the same output isn't an A/V sign-off.
import fs from 'node:fs';import path from 'node:path';import {pathToFileURL} from 'node:url';
const chapter=Number(process.argv[2]||6),root=path.resolve(process.argv[3]||'.'),v=path.join(root,'assets/visual');
const runtimeDir=process.env.E05_STAGE_MODULE?path.dirname(path.resolve(process.env.E05_STAGE_MODULE)):v;
const href=p=>pathToFileURL(path.resolve(runtimeDir,p)).href;
const T=await import(href('vendor/three.mjs'));
const {GLTFLoader}=await import(href('vendor/gltf.mjs'));
const {readClip,block,applyProps,frameCamera,sample}=await import(href('motion.mjs'));
const src=fs.readFileSync(process.env.E05_STAGE_MODULE||path.join(v,'stage.mjs'),'utf8').replace(/from '(\.\/[^']+)'/g,(_m,p)=>"from '"+href(p)+"'")+
'\nexport {actorFrom,perform,curve,footing,still,dressVisible};';
const stage=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'));
const B=(x,y,z)=>new T.Vector3(x,z,-y),world=n=>n.getWorldPosition(new T.Vector3()),round=n=>Math.round(n*1000)/1000;
const read=p=>JSON.parse(fs.readFileSync(path.join(root,p),'utf8'));
// Geometry, skin, normals, shape deltas and object transforms untouched; CPU does not need to decode images.
function untexture(b){
 const n=b.readUInt32LE(12),doc=JSON.parse(b.subarray(20,20+n));delete doc.images;delete doc.textures;delete doc.samplers;doc.materials=[{doubleSided:true}];for (const m of doc.meshes)for(const p of m.primitives)p.material=0;
 const j=Buffer.from(JSON.stringify(doc)),pad=Buffer.alloc((4-j.length%4)%4,32),jb=Buffer.concat([j,pad]),header=Buffer.alloc(20);header.write('glTF');header.writeUInt32LE(2,4);header.writeUInt32LE(20+jb.length+b.length-20-n,8);header.writeUInt32LE(jb.length,12);header.writeUInt32LE(0x4e4f534a,16);const out=Buffer.concat([header,jb,b.subarray(20+n)]);return out.buffer.slice(out.byteOffset,out.byteOffset+out.byteLength);
}
function surface(obj,pt){
 let low=Infinity;const a=new T.Vector3(),b=new T.Vector3(),c=new T.Vector3(),q=new T.Vector3(),tri=new T.Triangle();
 obj.traverse(o=>{if(!o.isMesh||!o.visible)return;const g=o.geometry,ps=g.getAttribute('position'),ix=g.getIndex(),n=ix?.count??ps.count;for(let i=0;i<n;i+=3){o.getVertexPosition(ix?ix.getX(i):i,a).applyMatrix4(o.matrixWorld);o.getVertexPosition(ix?ix.getX(i+1):i+1,b).applyMatrix4(o.matrixWorld);o.getVertexPosition(ix?ix.getX(i+2):i+2,c).applyMatrix4(o.matrixWorld);tri.set(a,b,c).closestPointToPoint(pt,q);low=Math.min(low,pt.distanceTo(q));}});return low;
}
const cache=new Map();
async function srcModel(p){if(!cache.has(p))cache.set(p,new Promise((yes,no)=>new GLTFLoader().parse(untexture(fs.readFileSync(path.join(root,p))),'',obj=>yes(obj.scene),no)));return cache.get(p);}
const unit=read('art/units/E05.json'),stages=[];const prefix='E05.S'+String(chapter).padStart(2,'0')+'.P';
for (const [k,v] of Object.entries(unit.shots))if(k.startsWith(prefix))stages.push([k,v]);
if(stages.length!==8)throw Error('missing independent camera plans');
const out={chapter,checked:0,handTargets:0,worstHandErrors:[],rolesByShot:{},measurements:[],notes:'Actual rig geometry and transforms at checkpoints. No screenshots/audio/Windows acceptance.'};
const checks={
 6:[ [1,1.11,'hall_lev','r','return_box'],[2,4.7,'hall_zoya','l','coat_pocket_l'],[2,8.35,'hall_zoya','r','coat_pocket_r'],
     [3,9.3,'hall_lev','r','pencil'],[5,3.2,'hall_miron','r','blue_thread'],[6,4.9,'hall_zoya','l',null],
     [7,10.9,'denis','r','tea_cup'],[7,20.44,'denis','r','tea_cup'],[8,12.76,'vera','r','card_vera'],[8,18.1,'hall_zoya','l','card_vera'] ],
 7:[[1,3.0,'hall_lev','l','box_lid'],[3,3.6,'hall_miron','r','mitten_r'],[4,7.4,'hall_zoya','r','mitten_r'],[5,3.2,'hall_miron','r','mitten_l'],[6,7.1,'hall_miron','r','mitten_l'],[7,13.8,'hall_miron','r','pencil'],[8,2.65,'hall_miron','r','mitten_r']],
 8:[[1,4.0,'hall_miron','r','cloth_bag'],[2,7.85,'hall_miron','r','cloth_bag','pad'],[3,4.3,'hall_lev','r','common_form'],[4,3.8,'hall_zoya','l','hall_chair','pad'],[4,9.7,'hall_miron','l',null],[5,4.5,'hall_lev','r','common_form'],[6,5.6,'hall_zoya','l',null],[7,5.78,'vera','r','mic_on'],[8,8.4,'hall_miron','r',null]],
 9:[[1,6.99,'hall_lev','r','box_insert','pad'],[1,10.8,'denis','l','return_box','pad'],[2,9.1,'hall_zoya','l',null,'head'],
    [3,.78,'hall_miron','r','thimble'],[3,1.96,'hall_miron','r','thimble'],[3,2.44,'hall_miron','r','thimble'],
    [3,4.14,'hall_miron','r','thimble'],[3,5.40,'hall_miron','r','thimble'],[4,5.43,'hall_miron','r','thimble'],
    [5,3.8,'hall_zoya','r','napkin','pad'],[6,5.26,'hall_zoya','r','thimble'],[7,7.63,'denis','r','empty_packet'],
    [8,8.75,'hall_zoya','l','thimble'],[8,14.4,'hall_zoya','l','thimble']],
 10:[[1,5.16,'hall_miron','r','pencil'],[1,9.13,'hall_miron','l','fresh_receipt'],[2,3.8,'hall_zoya','l','thimble'],
     [2,6.8,'vera','r','hall_door','pad'],[3,3.40,'hall_lev','r','pencil'],[3,7.63,'hall_lev','l','common_form','pad'],
     [4,9.55,'hall_zoya','r','card_vera'],[5,3.8,'denis','r','empty_packet'],[6,2.4,'hall_zoya','r','pencil'],
     [7,5.0,'hall_zoya','r','wool_coat','pad'],[7,11.45,'hall_lev','r','tea_cup'],
     [8,6.45,'hall_zoya','r','wool_coat','pad'],[8,9.2,'hall_zoya','r','card_vera'],[8,16.3,'hall_zoya','l','thimble'],[7,21.5,'denis','r','hall_chair','seat'],[7,21.56,'denis','r','coat_chair','seat'],[8,21.5,'vera','r','hall_chair','seat'],[8,21.56,'vera','r','coat_chair','seat']]};
for(const [sid,v] of stages){
 const sc=(await srcModel(v.model)).clone(true),actors={},cam=new T.PerspectiveCamera(42,16/9,.025,100),c=readClip(read(v.clip),stage.curve);
 for(const d of v.cast){const a=stage.actorFrom(await srcModel(d.model),d.role,null);stage.dressVisible(a,'trainee');actors[d.role]=a;}
 if(v.dressing)stage.attachDressing(sc,await srcModel(v.dressing.model));
 const w={n:{},scenery:sc,actors};let record=[];const number=Number(sid.split('.P')[1]),arr=(checks[chapter]||[]).filter(a=>a[0]===number);
 const sampleTimes=[0,c.duration-0.02,...arr.map(a=>a[1])];for(let t=.25;t<c.duration;t+=.25)sampleTimes.push(t);
 for(const t of Array.from(new Set(sampleTimes)).sort((x,y)=>x-y)){
  for(const [role,a]of Object.entries(actors)){const m=block(c,role,t,stage.footing,stage.still);stage.perform(a,m,{},t,[0,12,24,38][Math.floor((number-1)/2)]+t,'measured',null);a.group.updateWorldMatrix(true,true);
   for(const [s,h]of Object.entries(m.hands)){if(h.values[3]>.989){const p=world(a.bones['hand_'+s]).lerp(world(a.bones['middle_01_'+s]),.68);const d=p.distanceTo(B(...h.values));out.handTargets++;if(d>.095)record.push({cm:round(d*100),sec:round(t),role,side:s,target:h.values.slice(0,3).map(round),shoulder:world(a.bones['upperarm_'+s]).toArray().map(round),palm:p.toArray().map(round),root:m.pos.toArray().map(round),yaw:Math.round(T.MathUtils.radToDeg(m.yaw))});}}
  }
  sc.updateMatrixWorld(true);applyProps(w,c,t,T,B);sc.updateMatrixWorld(true);
  frameCamera(cam,c,t,T,B);cam.updateMatrixWorld();out.checked++;
  for(const [,tn,role,side,n,focus] of arr)if(Math.abs(tn-t)<1e-8){
   const a=actors[role],pad=world(a.bones['hand_'+side]).lerp(world(a.bones['middle_01_'+side]),.68),obj=n&&sc.getObjectByName(n);
   const target=obj?world(obj):pad,focal=focus==='pad'?pad:focus==='head'?world(a.bones.head):focus==='seat'?target.clone().add(B(0,0,.5)):target,projection=focal.clone().project(cam);
   const ray=new T.Raycaster(cam.position.clone(),focal.clone().sub(cam.position).normalize(),0,.01+cam.position.distanceTo(focal));
   const objects=[];sc.traverseVisible(x=>{if(x.isMesh&&x.material&&x!==obj&&(!obj||x.parent!==obj))objects.push(x)});
   const intersections=ray.intersectObjects(objects,false).filter(h=>h.distance<.975*cam.position.distanceTo(focal)).slice(0,3);
   const fingerPoints=['index','middle','thumb'].map(f=>{const bone=a.bones[f+'_03_'+side],back=a.bones[f+'_02_'+side];const base=world(bone);return base.clone().add(base.clone().sub(world(back)).multiplyScalar(.72));});
   const xyz=q=>[round(q.x),round(-q.z),round(q.y)];
   const fingers=obj?fingerPoints.map(q=>surface(obj,q)):null;
   out.measurements.push({sid,t,role,side,prop:n,tipDistM:obj?round(pad.distanceTo(target)):null,palmSurfaceM:obj?round(surface(obj,pad)):null,nearestFingerM:fingers?round(Math.min(...fingers)):null,tipWorld:xyz(fingerPoints[0]),padWorld:xyz(pad),objWorld:xyz(target),screen:projection.toArray().slice(0,2).map(round),blockers:intersections.map(h=>h.object.name)});
  }
 }
 const worst=new Map();for(const r of record){const k=r.role+r.side;if(!worst.has(k)||r.cm>worst.get(k).cm)worst.set(k,r);}
 out.worstHandErrors.push(...[...worst.values()].map(q=>({sid,...q})));out.rolesByShot[sid]=Object.keys(actors);
}
console.log(JSON.stringify(out,null,2));
