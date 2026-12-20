// CPU optical and IK diagnostic using actual shipped geometry and the production performer.
// Run from repo root: node tools/art_support/e02_readback.mjs 3 or 4. Not normal-speed audiovisual approval.
import assert from 'node:assert/strict';import fs from 'node:fs';import path from 'node:path';import {pathToFileURL} from 'node:url';
const root=process.cwd(),selector=String(process.argv[2]||4).toUpperCase(),E=parseInt(selector,10),branch=selector.match(/[KR]$/)?.[0]||'',v=path.join(root,'assets/visual'),href=p=>pathToFileURL(path.resolve(v,p)).href;
const T=await import(href('vendor/three.mjs')),{GLTFLoader}=await import(href('vendor/gltf.mjs')),{readClip,block,applyProps,frameCamera}=await import(href('motion.mjs'));
const src=fs.readFileSync(path.join(v,'stage.mjs'),'utf8').replace(/from '(\.\/[^']+)'/g,(_m,p)=>"from '"+href(p)+"'")+'\nexport {actorFrom,perform,curve,footing,still,dressVisible};';
const stage=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64')),B=(x,y,z)=>new T.Vector3(x,z,-y),world=n=>n.getWorldPosition(new T.Vector3());
const read=p=>JSON.parse(fs.readFileSync(path.join(root,p),'utf8')),cache=new Map();
function materialFree(b){const n=b.readUInt32LE(12),doc=JSON.parse(b.subarray(20,20+n));delete doc.images;delete doc.textures;delete doc.samplers;
 for(const m of doc.materials||[]){for(const k of Object.keys(m))if(k.toLowerCase().includes('texture'))delete m[k];for(const k of Object.keys(m.pbrMetallicRoughness||{}))if(k.toLowerCase().includes('texture'))delete m.pbrMetallicRoughness[k];}
 const bytes=Buffer.from(JSON.stringify(doc)),pad=Buffer.alloc((4-bytes.length%4)%4,32),jb=Buffer.concat([bytes,pad]),header=Buffer.from(b.subarray(0,20));
 header.writeUInt32LE(20+jb.length+b.length-20-n,8);header.writeUInt32LE(jb.length,12);const out=Buffer.concat([header,jb,b.subarray(20+n)]);return out.buffer.slice(out.byteOffset,out.byteOffset+out.byteLength);}
async function model(p){if(!cache.has(p))cache.set(p,new GLTFLoader().parseAsync(materialFree(fs.readFileSync(path.join(root,p))),'').then(o=>o.scene));return cache.get(p);}
const planned={
 3:{1:[[3,'denis','head'],[14,'denis','head']],2:[[2,'street_red_echo'],[17,'sq_wrap']],3:[[5.9,'sq_arrow'],[6.5,'sq_arrow'],[7,'sq_arrow'],[7.5,'sq_arrow'],[8,'sq_arrow'],[8.5,'sq_arrow'],[9,'sq_arrow'],[9.5,'sq_arrow']],4:[[7,'@',-1.85,3.55,1.36],[7,'@',1.72,3.55,1.36]],5:[[3.9,'sq_phone_d']],6:[[4,'sq_display'],[6.1,'sq_display'],[15,'sq_far_window',.127,-.050,.091]]},
 4:{1:[[2,'chair',0,0,.65],[4.5,'chair',0,0,.65],[7.8,'room_stub'],[9,'room_stub'],[13.3,'room_stub'],[16,'room_stub']],2:[[.2,'street_bus',-2.0,0,1.25],[9,'chair',0,0,.55],[15,'@',1.72,3.55,1.05]],3:[[3,'desk_reel'],[6.1,'desk_plug'],[11.8,'denis','head'],[16.65,'denis','hand_r']],4:[[6.9,'room_docket',0,.040,.004],[8.75,'room_docket',0,.040,.004],[10.9,'room_docket',0,.040,.004],[15.8,'room_docket',0,.040,.004]],5:[[.8,'arrival_car',0,-1.30,.72],[7.8,'arrival_car',0,-1.30,.72],[9.2,'@',-1.65,-1.80,.012],[15.5,'denis','head'],[17.5,'denis','head']],6:[[2.1,'vera','head'],[9.8,'room_docket',0,-.055,.004],[13.2,'room_docket',0,-.055,.004],[16.8,'room_docket',0,-.055,.004]]}
};
planned[5]={1:[[1.3,'decision_note',-.040,.010,.004],[2.4,'decision_note',0,-.035,.004],[9.9,'room_docket',0,.032,.003],[18.5,'chair',0,0,.65]],2:[[5.50,'@',1.23,-1.47,.52],[6.85,'@',1.23,-1.47,.52],[9.05,'s05_rear_left',-.030,.709,.173],[9.3,'s05_marker'],[10.91,'s05_marker'],[18.1,'vera','head']]};
planned[5][3]=[[.5,'s05_form',0,-.060,.003],[2.5,'s05_form',0,-.060,.003],[9.1,'@',1.72,3.54,1.42],[17.71,'s05_form',0,-.060,.003],[18.9,'s05_form',0,-.060,.003]];
planned[5][4]=[[.55,'street_bus',-2.15,0,1.24],[3.17,'street_bus',-2.15,0,1.24],[9.7,'arrival_car',0,.94,.85],[13.2,'arrival_car',0,1.50,.77],[18.9,'vera','head']];
planned[5][5]=[[.42,'s05_carbon',0,-.006,.003],[2.65,'s05_sleeve',.09,.071,.008],[3.4,'s05_folder',-.11,.07,.012],[4.25,'s05_carbon',.044,-.004,.003],[5.5,'s05_carbon',0,.022,.004],[7.6,'s05_carbon',.044,-.004,.003]];
planned[5][6]=[[.42,'s05_carbon',0,-.006,.003],[3.7,'s05_carbon',0,-.006,.003],[4.75,'s05_carbon',-.043,-.032,.003],[6.25,'s05_carbon',0,.022,.004],[7.6,'s05_carbon',0,-.006,.003]];
const branchMarks={1:[[2,'worker','head'],[7.94,'decision_note'],[8.8,'decision_drops',-.056,.031,.003],[9.1,'decision_watch',0,-.047,0],[10.5,'decision_note']],2:[[2.1,'decision_open_sign',0,-.014,.016],[8.65,'decision_leftdoor',-.012,.797,.252],[10.6,'vera','hand_l']]};
const shots=read('art/units/E02.json').shots,report={scene:selector,readbacks:[],contacts:[]};
for(const [idx,cases] of Object.entries(branch?branchMarks:planned[E])){
 let sid='E02.S0'+E+branch+'.P0'+idx,s=shots[sid];if(!s)continue;let scenery=(await model(s.model)).clone(true),actors={},scene=new T.Scene();scene.add(scenery);
 stage.attachDressing(scenery,await model(s.dressing.model));
 const authored=s.clip||s.performances?.[Object.keys(s.performances||{})[0]]?.clip;const c=readClip(read(authored),stage.curve),camera=new T.PerspectiveCamera(42,16/9,.025,100),w={scenery,actors,n:{}};
 for(const d of s.cast){let a=stage.actorFrom(await model(d.model),d.role,new T.Texture());stage.dressVisible(a,'trainee');actors[d.role]=a;scene.add(a.group);}
 let critical=[],peak={};for(const mark of cases)critical.push(mark[0]);for(let t=.5;t<c.duration;t+=.5)critical.push(t);
 for(const t of [...new Set(critical)].sort((a,b)=>a-b)){let readings=cases.filter(x=>x[0]===t);
 for(const [role,a] of Object.entries(actors)){const m=block(c,role,t,stage.footing,stage.still);stage.perform(a,m,{},t,t,'measured',null);a.group.updateMatrixWorld(true);
  for(const [hand,h] of Object.entries(m.hands)){if(h.values[3]>.989){const p=world(a.bones['hand_'+hand]).lerp(world(a.bones['middle_01_'+hand]),.70);const e=p.distanceTo(B(...h.values));const key=role+'/'+hand;if(e>(peak[key]?.error||.085))peak[key]={role,hand,t,error:e};}}
  if(readings.length)a.mesh.traverse(o=>{if(o.isSkinnedMesh){o.skeleton.update();o.computeBoundingSphere();}});
 }
 applyProps(w,c,t,T,B);frameCamera(camera,c,t,T,B);scene.updateMatrixWorld(true);camera.updateMatrixWorld();
 for(const [,name,...offset] of readings){
  const rig=actors[name],obj=name==='@'?null:rig?rig.bones[offset[0]]:scenery.getObjectByName(name);
  if(name!=='@'&&!obj)throw Error('Missing focus '+name);
  const target=name==='@'?B(...offset):obj.localToWorld(rig?new T.Vector3():B(...(offset.length?offset:[0,0,0])));
  const ray=new T.Raycaster(camera.position.clone(),target.clone().sub(camera.position).normalize(),0,camera.position.distanceTo(target)-(name==='s05_carbon'?.0014:.035));
  const objects=[];scene.traverseVisible(o=>{if(!o.isMesh)return;for(let p=o;p;p=p.parent)if(p===obj||p===rig?.group)return;objects.push(o);});
  const first=ray.intersectObjects(objects,false).find(q=>!(q.object.material?.transparent&&q.object.material.opacity<.65));
  const xy=target.clone().project(camera),xyz=p=>[p.x,-p.z,p.y].map(q=>Math.round(q*100)/100);let owner=null;
  if(first){for(const [r,a] of Object.entries(actors))for(let p=first.object;p;p=p.parent)if(p===a.group)owner=r;}
  const face=branch&&['decision_watch','decision_drops','decision_note','decision_open_sign'].includes(name)?(name==='decision_watch'||name==='decision_open_sign'?B(0,-1,0):B(0,0,1)).applyQuaternion(obj.getWorldQuaternion(new T.Quaternion())).dot(camera.position.clone().sub(target).normalize()):null;
  report.readbacks.push({sid,t,mark:name,front:face===null?undefined:+face.toFixed(3),xy:[xy.x,xy.y].map(q=>+q.toFixed(2)),blocked:first?owner||first.object.parent?.name+'/'+first.object.name:null,at:first?xyz(first.point):undefined});
 }}
 report.contacts.push(...Object.values(peak).map(q=>({sid,...q,error:+q.error.toFixed(3)})));
}
if(E===3){
 for(const r of report.readbacks){
  assert.ok(Math.abs(r.xy[0])<.98&&Math.abs(r.xy[1])<.95,r.sid+' protected mark out of frame at '+r.t);
  if(r.sid.endsWith('P04'))assert.ok(r.blocked?.startsWith('leftentry/')||r.blocked?.startsWith('rightentry/'),'door reading obscured');
  else assert.equal(r.blocked,null,r.sid+' real geometry blocks the protected point at '+r.t);
 }
 assert.equal(report.readbacks.filter(q=>q.mark==='sq_arrow').length,8,'complete private interval');
 assert.ok(report.readbacks.some(q=>q.mark==='sq_far_window'),'physical bounds for distant window');
 for(const q of report.contacts)assert.ok(q.error<.090,q.sid+' '+q.role+'/'+q.hand+' high-weight grip misses at '+q.t+'m '+q.error);
 report.note='CPU actual-mesh sightlines and half-second posed hand samples. No audiovisual/Windows acceptance.';
}
if(E===4&&!branch&&!process.argv.includes('--report-only')){
 for(const r of report.readbacks){
  assert.ok(Math.abs(r.xy[0])<.98&&Math.abs(r.xy[1])<.95,r.sid+' protected mark out of frame at '+r.t);
  if(r.mark==='chair'&&r.sid.endsWith('P02'))assert.ok(!r.blocked||r.blocked.endsWith('/room_cover'),'covered chair obscured by unrelated scenery or performer');
  else assert.equal(r.blocked,null,r.sid+' '+r.mark+' obstructed at '+r.t);
 }
 for(const q of report.contacts)assert.ok(q.error<.095,q.sid+' high-weight grip misses at '+q.t+'m '+q.error);
 report.note='18 + 17 + 18 shared seconds when all six views are present. Actual posed-ray samples; not audiovisual approval.';
}
if(E===5&&!process.argv.includes('--report-only')){
 for(const r of report.readbacks){assert.ok(r.xy.every(v=>Math.abs(v)<.95),r.sid+' lost measured focus at '+r.t);
  if(r.mark==='s05_carbon'&&r.t<1)assert.ok(r.blocked?.includes('s05_sleeve'),r.sid+' pocket leaks the private insert before it slips out');
  else if(r.mark==='chair')assert.ok(!r.blocked||r.blocked.endsWith('/room_cover'),r.sid+' chair occluded by an unrelated object');
  else assert.equal(r.blocked,null,r.sid+' '+r.mark+' obstructed at '+r.t);}
 for(const q of report.contacts)assert.ok(q.error<.096,q.sid+' high-weight grip misses at '+q.t+'m '+q.error);
 report.note='Real geometry and half-second posed hand samples, not paired audiovisual acceptance.';
}
if(branch&&!process.argv.includes('--report-only')){
 assert.equal(report.readbacks.length,8,'incomplete private viewpoints');
 for(const m of report.readbacks){assert.equal(m.blocked,null,m.sid+' '+m.mark+' blocked');assert.ok(m.xy.every(v=>Math.abs(v)<.95),m.sid+' '+m.mark+' missed frame');if(m.front!==undefined)assert.ok(m.front>.40,m.sid+' '+m.mark+' back face or excessive grazing angle');}
 for(const h of report.contacts)assert.ok(h.error<.096,h.sid+' unreachable committed contact');
 report.note='Previously existing 12s choice branch. Posed readback, not natural paired playthrough approval.';
}
console.log(JSON.stringify(report,null,2));
