import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as T from '../../assets/visual/vendor/three.mjs';
import {GLTFLoader} from '../../assets/visual/vendor/gltf.mjs';
import {readClip,sample,frameCamera,applyProps,block} from '../../assets/visual/motion.mjs';

const root=new URL('../../',import.meta.url),visual=new URL('assets/visual/',root);
const read=p=>fs.readFileSync(new URL(p,root)),json=p=>JSON.parse(read(p));
const src=read('assets/visual/stage.mjs').toString().replace(/(['"])\.\//g,'$1'+visual.href)
 +'\nexport {curve,footing,still,actorFrom,perform,B,dressVisible,cameraFor,paperAndProps,sheetFrame,refineReturnSheet,syncSubmittedPose};';
const stage=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'));
const book=json('art/catalog.json').shots,specIds=['MA','DC','VD','MA','HHA','HDA','HVA','FA','XA','PA'];
const specs=specIds.map((id,i)=>i===3?{...book['E10.PR.MA'],model:book['E01.S01.P01'].model}:book['E10.PR.'+id]),raw=specs.map(s=>json(s.clip));
const c=raw.map(x=>readClip(x,stage.curve));
const pos=(clip,k,t)=>sample(clip.props.get(k).transform,t),approach=(x,y,n,p)=>assert.ok(Math.abs(x-y)<=n,p+' '+x+' vs '+y);
function meta(p){const b=read(p);return JSON.parse(b.subarray(20,20+b.readUInt32LE(12)));}
const glbs=new Map();
async function load(p){
 if(!glbs.has(p))glbs.set(p,(async ()=>{
  const b=read(p),o=20+b.readUInt32LE(12),doc=meta(p);
  delete doc.images;delete doc.textures;delete doc.samplers;
  for(const mat of doc.materials||[])for(const field of [mat,mat.pbrMetallicRoughness||{}])for(const k of Object.keys(field))if(k.toLowerCase().includes('texture'))delete field[k];
  const j=Buffer.from(JSON.stringify(doc)),n=(j.length+3)&~3,h=Buffer.alloc(20+n,32);b.copy(h,0,0,20);h.writeUInt32LE(n,12);j.copy(h,20);
  const bytes=Buffer.concat([h,b.subarray(o)]);bytes.writeUInt32LE(bytes.length,8);
  return (await new GLTFLoader().parseAsync(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),'')).scene;
 })());
 return glbs.get(p);
}
const allRoles=['denis','vera'];
async function bench(i){
 const s=specs[i],backdrop=(await load(s.model)).clone(true),scene=new T.Scene(),camera=new T.PerspectiveCamera(42,16/9,.06,110);
 stage.attachDressing(backdrop,await load(s.dressing.model));scene.add(backdrop);
 const actors={};for(const r of s.cast)if(allRoles.includes(r.role)){
  const a=actors[r.role]=stage.actorFrom(await load(r.model),r.role,new T.Texture());stage.dressVisible(a,'elite');scene.add(a.group);
 }
 const vp=backdrop.getObjectByName('sheet'),w={n:{sheet:{o:vp,p:vp.position.clone(),q:vp.quaternion.clone()}},scenery:backdrop,actors,paper:new T.Mesh(new T.PlaneGeometry(.2,.3))};
 function pose(t,rays=false){
  for(const [role,a] of Object.entries(actors)){
   stage.perform(a,block(c[i],role,t,stage.footing,stage.still),{},t,t,s.setup,specIds[i]);a.group.updateMatrixWorld(true);
   if(rays)a.mesh.traverse(o=>{if(o.isSkinnedMesh){o.skeleton.update();o.computeBoundingSphere();if(o.boundingBox)o.computeBoundingBox();}});
  }
  stage.paperAndProps(w,s,t,t);applyProps(w,c[i],t,T,stage.B);
  // Optical assertions must use the final submitted skin, not the superseded
  // pre-pinch palm solver. Keep non-visual socket metrics explicitly separate.
  if(rays){const grip=c[i].props.get('sheet')?.edgePinch;
   if(grip){for(const p of grip)stage.refineReturnSheet(actors[p.actor],w.n.sheet.o,p.hand,p.x,t);
    for(const a of Object.values(actors)){stage.syncSubmittedPose(a);a.mesh.traverse(o=>{if(o.isSkinnedMesh){o.computeBoundingSphere();if(o.boundingBox)o.computeBoundingBox();}});}}}
  scene.updateMatrixWorld(true);
  frameCamera(camera,c[i],t,T,stage.B);camera.updateMatrixWorld(true);
 }
 const visible=h=>{for(let obj=h.object;obj;obj=obj.parent)if(!obj.visible)return false;return true;};
 function target(q,n,allowed=[],margin=.043){
  const v=q.clone().project(camera);assert.ok(Math.abs(v.x)<.94&&Math.abs(v.y)<.94&&Math.abs(v.z)<1,n+' projection '+v.toArray());
  const d=q.clone().sub(camera.position),rc=new T.Raycaster(camera.position,d.clone().normalize(),.06,d.length()-margin);
  const hits=rc.intersectObjects([backdrop,...Object.values(actors).map(a=>a.mesh)],true);
  const deepest=hits.find(x=>{
   if(!visible(x)||x.object.material?.transparent&&x.object.material.opacity<.15)return false;
   for(let p=x.object;p;p=p.parent)if(allowed.includes(p.name)||allowed.some(name=>p===actors[name]?.mesh||p===actors[name]?.group))return false;
   return true;
  });
  assert.ok(!deepest,n+' occluded by '+deepest?.object?.name);
 }
 return {pose,actors,backdrop,camera,target,w};
}

test('same office and lens, exact physical paper feed/pause; zero duplicate synthetic leaves',async()=>{
 const src=json('art/catalog.json').shots['E01.S01.P01'];assert.equal(src.model,'assets/visual/set01.glb');assert.equal(specs[0].model,'assets/visual/e10_return_office.glb');const set=await bench(0),ep01c=set.camera.clone(),leaf=set.backdrop.getObjectByName('sheet'),orig=leaf.position.clone();
 stage.cameraFor(ep01c,set.w,{...src,role:'denis'},0,0);ep01c.updateMatrixWorld(true);const printed=set.backdrop.getObjectByName('final_form_ink');let past;
 for(const t of [0,.28,.32,1.4,3.8,4.35,6.6,7.6,8.2,12.0,20]){
  set.pose(t);assert.ok(!set.w.paper.visible&&leaf.visible&&printed.visible);assert.ok(set.camera.position.equals(ep01c.position));assert.ok(set.camera.quaternion.angleTo(ep01c.quaternion)<1e-6);assert.ok(Math.abs(set.camera.fov-ep01c.fov)<1.e-8);
  if(t<=7.6){const em=stage.sheetFrame(t).origin;assert.ok(leaf.getWorldPosition(new T.Vector3()).distanceTo(em)<.00025,'E01 feed at '+t);}
  if(t===4.35)past=leaf.position.clone();if(t===7.6)assert.ok(leaf.position.distanceTo(past)<1e-7);
  const a=leaf.localToWorld(stage.B(-.05,-.068,.00165));const yaw=138*Math.PI/180,x=-.05*Math.cos(yaw)+.068*Math.sin(yaw),y=-.05*Math.sin(yaw)-.068*Math.cos(yaw);const b=printed.localToWorld(stage.B(x,y,.00165));assert.ok(a.distanceTo(b)<1e-6,'ink stays on the original sheet at '+t);
 }
 const control=await bench(0),d={...src,role:'denis'};for(const [t,h]of [[4.35,false],[7.81,true]]){stage.paperAndProps(control.w,d,t,t);assert.equal(control.w.paper.visible,h);assert.equal(control.backdrop.getObjectByName('sheet').visible,!h);}
});
test('elite hands meet different sides of one paper corner; no hovering through handoff, minimum body clearance',async()=>{
 const b=await bench(0);let max={},count={},separation=Infinity,handdist=Infinity;
 for (let k=0;k<=20*8;k++){
  const t=k/8;b.pose(t);const leaf=b.backdrop.getObjectByName('sheet');let pts=[];separation=Math.min(separation,b.actors.denis.group.position.distanceTo(b.actors.vera.group.position));
  for (const [r,h,off]of [['denis','l',[-.005,-.132,.005]],['vera','r',[-.101,-.116,.0045]]]){
   const v=sample(c[0].actors.get(r).hands[h].keys,t);if(v[3]<.997)continue;
   const a=b.actors[r],p=a.bones['hand_'+h].getWorldPosition(new T.Vector3()).lerp(a.bones['middle_01_'+h].getWorldPosition(new T.Vector3()),.68);let target=t<.27?stage.B(-1.566,.687,.925):leaf.localToWorld(stage.B(...off));let dist=p.distanceTo(target);if(dist>(max[r]?.[0]||0))max[r]=[dist,t];count[r]=(count[r]||0)+1;pts.push(p);
  }
  if(pts.length===2)handdist=Math.min(handdist,pts[0].distanceTo(pts[1]));
 }
 console.log('contacts',count,max,'centres',separation,'separate palms',handdist);
 assert.ok(separation>.55&&handdist>.075);for(const r of ['denis','vera'])assert.ok(count[r]>80&&max[r][0]<.021,r+' '+max[r]);
});
test('locked camera sees both faces, sheet and double hold in the actual set',async()=>{
 const b=await bench(0),issues=[];for(const [t,n]of [[1.4,'denis'],[1.4,'vera'],[7.4,'vera'],[10.5,'edge'],[11.38,'denis'],[11.38,'vera'],[13.3,'palm_d'],[13.3,'palm_v'],[14,'denis'],[18,'vera'],[19.8,'paper']]){
  b.pose(t,true);let q,allowed;if(n==='denis'||n==='vera'){q=b.actors[n].bones.head.getWorldPosition(new T.Vector3());allowed=[n];}else if(n.startsWith('palm_')){const side=n.endsWith('d')?'l':'r',id=n.endsWith('d')?'denis':'vera',a=b.actors[id];q=a.bones['hand_'+side].getWorldPosition(new T.Vector3()).lerp(a.bones['middle_01_'+side].getWorldPosition(new T.Vector3()),.68);allowed=[id,'sheet','final_form_ink'];}else{q=b.backdrop.getObjectByName('sheet').localToWorld(stage.B(...(n==='edge'?[-.105,-.134,.003]:[.04,-.10,.002])));allowed=['final_form_ink','sheet'];}
  try{b.target(q,t+' '+n,allowed);}catch(e){issues.push(e.message.split('\n')[0]);}
 }
 assert.deepEqual(issues,[]);
});

const palm=(a,side)=>a.bones['hand_'+side].getWorldPosition(new T.Vector3()).lerp(a.bones['middle_01_'+side].getWorldPosition(new T.Vector3()),.68);
test('real solo performance: correct empty seat, contacts, and visible resolved prop from the same camera',async()=>{
 const ds=await bench(1), vs=await bench(2), proof={};
 for(const [b,index,role,side,off,prop]of [[ds,1,'vera','r',[-.101,-.116,.0045],'return_dry_sleeve'],[vs,2,'denis','l',[-.005,-.132,.005],'return_blue_cup']]){
  assert.deepEqual(Object.keys(b.actors),[role]);assert.ok(b.backdrop.getObjectByName(prop));
  let n=0,max=0,cups=0,cupMax=0,lip=0;
  for(let i=0;i<=160;i++){
   const t=i/8;b.pose(t);const actor=b.actors[role];
   const p=palm(actor,side),track=sample(c[index].actors.get(role).hands[side].keys,t);
   if(t<.27&&track[3]>.997){lip=Math.max(lip,p.distanceTo(stage.B(-1.566,.687,.925)));}
   if(t>7.72&&track[3]>.997){n++;max=Math.max(max,p.distanceTo(b.backdrop.getObjectByName('sheet').localToWorld(stage.B(...off))));}
   if(index===2&&t<=5.25){cups++;const cup=b.backdrop.getObjectByName(prop).localToWorld(stage.B(.063,0,.049));cupMax=Math.max(cupMax,palm(actor,'r').distanceTo(cup));}
  }
  proof[role]={n,max,cups,cupMax,lip};
  assert.ok(n>90&&max<.028&&cupMax<.031&&lip<.035,JSON.stringify(proof));
  let seen=0;
  for(const t of index===1?[2,9,16]:[1.4,3.8,5.25,9,16]){
   b.pose(t,true);
   const p=index===1?stage.B(-1.365,1.701,.936):b.backdrop.getObjectByName(prop).localToWorld(stage.B(0,0,.083));
   try{b.target(p,prop+' at '+t,[prop]);seen++;}catch(e){console.log(e.message.split('\n')[0]);}
  }
  assert.ok(seen>=2,prop+' visible only '+seen);proof[role].clearProp=seen;
 }
 console.log('solo contacts',proof);
});
test('remote routes use the actual empty places, visible receivers and physical hand targets',async()=>{
 const positions={HD:[.036,0,-.010],HV:[.055,0,-.024]}, proof={};
 for(const [index,kind,role,side,device,until] of [[4,'HH',null,null,null,0],[5,'HD','vera','l','return_hospital_phone_d',20],[6,'HV','denis','r','return_hospital_phone_v',15.2]]){
  const b=await bench(index);
  assert.deepEqual(Object.keys(b.actors),role?[role]:[]);
  if(kind==='HH'){
   const leaf=b.backdrop.getObjectByName('sheet'),dx=leaf.position.clone();
   b.pose(4.35);const still=leaf.position.clone();
   b.pose(20);assert.ok(still.distanceTo(leaf.position)<1e-8&&dx.distanceTo(still)>.1);
   const left=b.backdrop.getObjectByName('return_headset_d_led'),right=b.backdrop.getObjectByName('return_headset_v_led');
   assert.ok(left&&right);
   b.pose(1.6,true);assert.ok(left.visible&&!right.visible);
   b.target(stage.B(-1.366,1.680,.915),'left live receiver',['return_headset_d','return_headset_d_led']);
   b.pose(13.45,true);assert.ok(right.visible&&!left.visible);
   b.target(stage.B(-.556,1.680,.915),'right standby receiver',['return_headset_v','return_headset_v_led']);
   continue;
  }
  let n=0,max=0,worst=0,clear=0;
  const obj=b.backdrop.getObjectByName(device);
  for(let i=0;i<=Math.floor(until*8);i++){
   const t=i/8;b.pose(t);const q=obj.localToWorld(stage.B(...positions[kind])),gap=palm(b.actors[role],side).distanceTo(q);
   n++;if(gap>max){max=gap;worst=t;}
  }
  for(const t of [1.4,3.8,7.5,12,15.2]){
   b.pose(t,true);
   const q=obj.localToWorld(stage.B(0,0,.013));
   try{b.target(q,device+' '+t,[device]);clear++;}catch(e){console.log(e.message.split('\n')[0]);}
  }
  proof[kind]={n,max,worst,clear};
  console.log('remote contact',kind,proof[kind]);
  assert.ok(n>90&&max<.040&&clear>=3,JSON.stringify(proof));
 }
});
test('three other healthy outcomes: tea handoff, untouched tray, and journal/date contact',async()=>{
 const friend=await bench(7),space=await bench(8),clerk=await bench(9);
 const cup=friend.backdrop.getObjectByName('return_blue_cup');
 const record=clerk.backdrop.getObjectByName('return_case_ledger'),stamp=clerk.backdrop.getObjectByName('return_work_stamp'),date=clerk.backdrop.getObjectByName('return_work_date');
 const contact={};
 function check(b,idx,role,side,node,off,kind){
  const rig=c[idx].actors.get(role),pTrack=rig.hands[side].keys;
  let n=0,max=0,worst=0;
  for(let i=0;i<=160;i++){
   const t=i/8;b.pose(t);if(sample(pTrack,t)[3]<.996)continue;
   const q=node.localToWorld(stage.B(...off)),gap=palm(b.actors[role],side).distanceTo(q);
   n++;if(gap>max){max=gap;worst=t;}
  }
  contact[kind]={n,max,worst};
 }
 check(friend,7,'denis','r',cup,[.063,0,.049],'teaOffer');
 check(friend,7,'vera','l',cup,[-.034,0,.043],'teaReceive');
 check(clerk,9,'vera','r',record,[.086,.028,0],'ledger');
 check(clerk,9,'vera','l',stamp,[0,0,.090],'dateStamp');
 console.log('healthy extra contacts',contact);
 for(const d of Object.values(contact))assert.ok(d.n>24&&d.max<.037,JSON.stringify(contact));
 friend.pose(7.85);assert.ok(palm(friend.actors.denis,'r').distanceTo(palm(friend.actors.vera,'l'))>.075);
 assert.notDeepEqual(raw[7].actors.vera.root,raw[0].actors.vera.root);
 const distance=t=>{space.pose(t);return space.actors.denis.group.position.distanceTo(space.actors.vera.group.position)};
 assert.ok(distance(15)>1.4&&distance(15)>distance(0)+.20);
 assert.ok(!c[8].actors.get('vera').hands?.r);
 space.pose(4.35);const leaf=space.backdrop.getObjectByName('sheet'),fixed=leaf.position.clone();
 space.pose(20);assert.ok(fixed.distanceTo(leaf.position)<1e-8);
 clerk.pose(14.4);assert.ok(!date.visible);
 const doc=clerk.backdrop.getObjectByName('sheet');
 clerk.pose(16.27);assert.ok(date.visible);
 assert.ok(Math.abs(doc.position.y-(record.position.y+.019))<.003);
 const goals=[[friend,cup,[0,0,.082],7.85,'tea'],[clerk,record,[-.114,-.15,.016],12.2,'ledger'],[clerk,stamp,[0,0,.073],15.8,'stamp']];
 for(const [b,o,off,t,label] of goals){
  let seen=0;
  for(const z of [t-.8,t,t+.8]){
   b.pose(z,true);
   const p=o.localToWorld(stage.B(...off));
   try{b.target(p,label+' '+z,[o.name]);seen++;}catch(e){console.log(e.message.split('\n')[0]);}
  }
  assert.ok(seen>=2,label+' visible '+seen);
 }
});
test('scene-local real tray exposes the moving leaf without changing the lens or moving the chairs',async()=>{
 const stock=await bench(3),m=await bench(0),d=await bench(1),v=await bench(2),testTimes=[.50,1.4,2.4,4.35,7.44];
 const counts=[];
 for(const t of testTimes){
  const probes=[];
  for(const b of [stock,m,d,v]){
   b.pose(t,true);
   const p=b.backdrop.getObjectByName('sheet');
   let count=0;
   for(let x=0;x<5;x++)for(let y=0;y<5;y++){
    try {b.target(p.localToWorld(stage.B(-.11+.055*x,-.141+.0705*y,.00165)),'early real paper',['sheet','final_form_ink'],.001);count++;}
    catch {}
   }
   probes.push(count);
  }
  assert.ok(d.camera.position.equals(stock.camera.position)&&v.camera.position.equals(stock.camera.position));
  assert.ok(d.camera.quaternion.angleTo(stock.camera.quaternion)<1e-6&&v.camera.quaternion.angleTo(stock.camera.quaternion)<1e-6);
  assert.equal(d.camera.fov,stock.camera.fov);assert.equal(v.camera.fov,stock.camera.fov);
  counts.push(probes);
 }
 console.log('visible sampled paper points, stock / M / D / V:',counts);
 assert.ok(counts.every(([off,a,b,c])=>off===0&&a>=10&&b>=10&&c>=10));
});
test('regression evidence: original machine hides the early output and the first visible edge does not pass acceptance',async()=>{
 const b=await bench(3),leaf=b.backdrop.getObjectByName('sheet');for(const t of [.32,4.35,7.44,9.3]){b.pose(t,true);assert.throws(()=>b.target(leaf.localToWorld(stage.B(.110,-.141,.00165)),'early physical lip',['sheet','final_form_ink']),/occluded by/);}
 b.pose(293/30,true);b.target(leaf.localToWorld(stage.B(.110,-.141,.00165)),'first verified lip',['sheet','final_form_ink']);
});
