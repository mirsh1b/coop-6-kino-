import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import * as T from '../../assets/visual/vendor/three.mjs';
import {GLTFLoader} from '../../assets/visual/vendor/gltf.mjs';
import {readClip,sample,frameCamera,applyProps,block} from '../../assets/visual/motion.mjs';
const root=new URL('../../',import.meta.url),visual=new URL('assets/visual/',root);
const get=p=>fs.readFileSync(new URL(p,root)),json=p=>JSON.parse(get(p)),base='assets/visual/clips/ce06s02p';
const source=get('assets/visual/stage.mjs').toString().replace(/(['"])\.\//g,'$1'+visual.href)
 +'\nexport {curve,footing,still,actorFrom,perform,B,dressVisible};';
const stage=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
const units=json('art/units/E06.json').shots,raw=[5,6].map(n=>json(base+'0'+n+'.json'));
const clips=raw.map(x=>readClip(x,stage.curve));
async function visualModel(path){
 const b=get(path),o=20+b.readUInt32LE(12),doc=JSON.parse(b.subarray(20,o));
 delete doc.images;delete doc.textures;delete doc.samplers;
 for(const mat of doc.materials||[])for(const field of [mat,mat.pbrMetallicRoughness||{}])for(const k of Object.keys(field))if(k.toLowerCase().includes('texture'))delete field[k];
 const j=Buffer.from(JSON.stringify(doc)),n=(j.length+3)&~3,h=Buffer.alloc(20+n,32);b.copy(h,0,0,20);h.writeUInt32LE(n,12);j.copy(h,20);
 const bytes=Buffer.concat([h,b.subarray(o)]);bytes.writeUInt32LE(bytes.length,8);
 return (await new GLTFLoader().parseAsync(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),'')).scene;
}
test('Both B1 views are separate 22-second takes and actually start on the R1 last frame',()=>{
 assert.notDeepEqual(raw[0].camera,raw[1].camera);assert.deepEqual(raw[0].actors,raw[1].actors);
 for(const [i,p] of raw.entries()){
  const prev=json(base+'0'+(i+1)+'.json');assert.equal(p.duration,22);assert.equal(p.clock,'shot');
  assert.deepEqual(p.camera[0].slice(1),prev.camera.at(-1).slice(1));
  for(const [k,v] of Object.entries(prev.actors)){
   for(const a of ['root','neck','spine','drop'])if(v[a])assert.deepEqual(p.actors[k][a][0].slice(1),v[a].at(-1).slice(1),k+a);
   for(const s of ['l','r'])assert.deepEqual(p.actors[k].feet[s][0].slice(1),v.feet[s].at(-1).slice(1));
  }
  for(const [k,v] of Object.entries(prev.props))if(v.transform&&!k.startsWith('shelter_drizzle'))assert.deepEqual(p.props[k].transform[0].slice(1),v.transform.at(-1).slice(1),k);
  assert.equal(!!p.props.v_private_return,i===1);assert.equal(!!p.props.d_call_card,i===0);
 }
});
test('The separate platform moves 61 cm along +Y carrying both fixed axles, its pencil and paint; occupied seat stays parked',()=>{
 for(const clip of clips){
  const pos=(k,t)=>sample(clip.props.get(k).transform,t);
  const seat=pos('relief_transfer_seat',0);
  for(let i=0;i<=220;i++){
   const t=i*.1,board=pos('shelter_folded_platform',t),dy=board[1]-3.39;
   for(const [n,offset] of [['board_axle_f',.232],['board_axle_r',-.232],['holder_pencil',-.191],['wash_mark',-.191]])assert.ok(Math.abs(pos(n,t)[1]-board[1]-offset)<.00001);
   assert.ok(Math.abs((pos('board_axle_f',t)[3]-pos('board_axle_f',0)[3])*(Math.PI/180)*.092+dy)<.00002);
   assert.deepEqual(pos('relief_transfer_seat',t),seat);
  }
  assert.ok(Math.abs(pos('shelter_folded_platform',22)[1]-4)<1e-8);
 }
});
test('Real Anton rig holds the right grip while the board rolls; the marked board and listener are on the two camera paths',async()=>{
 // The original target was a point at the centre of the *top* of the rubber.
 // It was 4 mm from a hollow bone landmark even when 15.5 mm of visible fingers
 // penetrated the rubber. Verify real High skin triangles against the real moving
 // grip on both approved performances, with stricter (millimetre) surface limits.
 const here=fileURLToPath(root),tool=fileURLToPath(new URL('tools/art_units/test_e06_cart_contact.mjs',root));
 const out=execFileSync(process.execPath,[tool,here,'05','06'],{encoding:'utf8'}).trim().split('\n').map(line=>JSON.parse(line));
 assert.equal(out.at(-1).fails,0);assert.deepEqual(out.slice(0,-1).map(r=>r.id),['05','06']);
 for(const [i,c] of clips.entries()){
  const m=out[i];assert.ok(m.samples>=441 && m.vertices>=1500 && m.triangles>=2500,'actual posed hand surface required');
  assert.ok(m.deepestMm<=1.65 && m.largestLockedGapUpperBoundMm<=2.9,'detached or penetrating moving grip');
  const camera=new T.PerspectiveCamera(42,16/9,.06,110);
  for(const [t,n,z] of i===0?[[8.55,'wash_mark',.018],[10,'wash_mark',.015],[16.8,'shelter_folded_platform',.85]]:[[10,'shelter_folded_platform',.85],[12.8,'shelter_folded_platform',.85],[15.5,'shelter_folded_platform',.85]]){
   const b=sample(c.props.get(n).transform,t);
   const point=n==='wash_mark'?stage.B(b[0],b[1],b[2]+z):stage.B(b[0]+.43,b[1]-.37,z);
   frameCamera(camera,c,t,T,stage.B);camera.updateMatrixWorld(true);point.project(camera);
   assert.ok(Math.abs(point.x)<.80&&Math.abs(point.y)<.80&&Math.abs(point.z)<1,'object outside frame '+t);
  }
 }
});
const meshCache=new Map();
async function mdl(path){if(!meshCache.has(path))meshCache.set(path,visualModel(path));return meshCache.get(path);}
test('Camera ray reaches the cue itself through the actual shelter, dressing and posed cast',async()=>{
 for(const [i,c] of clips.entries()){
  const spec=units['E06.S02.P0'+(i+1)],place=(await mdl(spec.model)).clone(true),scene=new T.Scene(),camera=new T.PerspectiveCamera(42,16/9,.06,110);
  stage.attachDressing(place,await mdl(spec.dressing.model));scene.add(place);
  const actors={};for(const r of spec.cast){const a=actors[r.role]=stage.actorFrom(await mdl(r.model),r.role,new T.Texture());stage.dressVisible(a,'command');scene.add(a.group);}
  const w={n:{},scenery:place,actors};
  for(const [t,n] of (i===0?[[8.55,'wash_mark'],[10,'wash_mark'],[16.8,'grip']]:[[10,'grip'],[12.8,'grip'],[15.5,'grip']])){
   for(const [id,a] of Object.entries(actors)){stage.perform(a,block(c,id,t,stage.footing,stage.still),{},t+18,t,'measured','B1');a.group.updateMatrixWorld(true);a.mesh.traverse(o=>{if(o.isSkinnedMesh){o.skeleton.update();o.computeBoundingSphere();if(o.boundingBox)o.computeBoundingBox();}});}
   applyProps(w,c,t,T,stage.B);scene.updateMatrixWorld(true);frameCamera(camera,c,t,T,stage.B);camera.updateMatrixWorld(true);
   const pin=n==='grip'?place.getObjectByName('shelter_folded_platform').localToWorld(stage.B(.87-.44,-.37,.855)):place.getObjectByName(n).localToWorld(stage.B(0,0,.002));
   const ray=pin.clone().sub(camera.position),rc=new T.Raycaster(camera.position,ray.clone().normalize(),.06,ray.length()-.036);
   const h=rc.intersectObjects([place,...Object.values(actors).map(a=>a.mesh)],true).find(x=>{
    for(let o=x.object;o;o=o.parent){if(!o.visible)return false;if(n==='grip'&&(o===actors.anton.mesh||o.name==='shelter_folded_platform'))return false;if(n==='wash_mark'&&o.name===n)return false;}return true;
   });
   assert.ok(!h,'lens '+i+' '+t+' '+n+' hidden by '+h?.object?.name);
  }
 }
});
