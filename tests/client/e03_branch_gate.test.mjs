import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as T from '../../assets/visual/vendor/three.mjs';
import {GLTFLoader} from '../../assets/visual/vendor/gltf.mjs';
import {readClip,sample,frameCamera,applyProps,block} from '../../assets/visual/motion.mjs';
const root=new URL('../../',import.meta.url),visual=new URL('assets/visual/',root),read=p=>fs.readFileSync(new URL(p,root));
const src=read('assets/visual/stage.mjs').toString().replace(/(['"])\.\//g,'$1'+visual.href)+'\nexport {curve,footing,still,actorFrom,perform,B};';
const {curve,footing,still,actorFrom,perform,B,attachDressing}=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'));
const grants=JSON.parse(read('art/units/E03.json')).shots,shots=[3,4,5,6].map(n=>grants['E03.S03.P0'+n]);
const raw=shots.map(s=>JSON.parse(read(s.clip))),clips=raw.map(c=>readClip(c,curve));
const json=b=>JSON.parse(b.subarray(20,20+b.readUInt32LE(12))),glb=p=>json(read(p));
async function decode(p){
 const raw=read(p),end=20+raw.readUInt32LE(12),doc=json(raw);
 delete doc.images;delete doc.textures;delete doc.samplers;for(const m of doc.materials||[])for(const field of [m,m.pbrMetallicRoughness||{}])for(const k of Object.keys(field))if(k.toLowerCase().includes('texture'))delete field[k];
 const j=Buffer.from(JSON.stringify(doc)),n=(j.length+3)&~3,h=Buffer.alloc(20+n,32);raw.copy(h,0,0,20);h.writeUInt32LE(n,12);j.copy(h,20);
 const full=Buffer.concat([h,raw.subarray(end)]);full.writeUInt32LE(full.length,8);return (await new GLTFLoader().parseAsync(full.buffer.slice(full.byteOffset,full.byteOffset+full.byteLength),'')).scene;
}
const close=(a,b,tol,msg='')=>assert.ok(Math.abs(a-b)<tol,`${msg} ${a} vs ${b}`);
const bench=async(i)=>{const s=shots[i],base=await decode(s.model),detail=await decode(s.dressing.model),scene=new T.Scene();attachDressing(base,detail);scene.add(base);
 const c=clips[i],actors={},w={actors,scenery:base,n:{},defaults:[]},cam=new T.PerspectiveCamera(42,16/9,.06,110);for(const row of s.cast){const a=actors[row.role]=actorFrom(await decode(row.model),row.role,new T.Texture());scene.add(a.group);}
 return {c,cam,base,actors,pose(t){for(const [r,a] of Object.entries(actors)){perform(a,block(c,r,t,footing,still),{speaker:null,mouth:0},t,t,'measured','base');a.group.updateMatrixWorld(true);a.mesh.traverse(o=>{if(o.isSkinnedMesh){o.skeleton.update();o.computeBoundingSphere();if(o.boundingBox)o.computeBoundingBox();}});}
  applyProps(w,c,t,T,B);frameCamera(cam,c,t,T,B);cam.updateMatrixWorld(true);scene.updateMatrixWorld(true);},
 ray(xyz,needle){const pt=B(...xyz),v=pt.clone().project(cam);assert.ok(Math.abs(v.x)<.88&&Math.abs(v.y)<.86&&v.z>0&&v.z<1,`${i} ${needle} frame ${v.toArray()}`);
  const d=pt.clone().sub(cam.position),rc=new T.Raycaster(cam.position,d.clone().normalize(),.06,d.length()+.017);const hit=rc.intersectObjects([base,...Object.values(actors).map(a=>a.mesh)],true).find(h=>{for(let node=h.object;node;node=node.parent)if(!node.visible)return false;return true;});
  for(let n=hit?.object;n;n=n.parent)if(n.name===needle)return;assert.fail(`${i} ${needle} blocked by ${hit?.object.name}`);}};
};
test('two authored edits keep the same cart/actor positions and private paper never enters the wrong grant',()=>{
 for(const [i,s] of shots.entries()){const g=glb(s.dressing.model),names=g.nodes.map(n=>n.name);assert.equal(names.includes('duty_folder'),i%2===0);assert.equal(names.includes('sealed_envelope'),i%2===0);assert.equal(names.includes('nina_map'),i%2===1);assert.equal(names.includes('nina_pencil'),i%2===1);assert.ok(names.includes('live_gate_hinge')&&names.includes('old_fitting_shadow'));}
 for(const i of [0,1]){const before=clips[i],after=clips[i+2];assert.equal(before.duration,18);assert.equal(after.duration,16);
  for(const [n,p] of before.props)if(p.transform){const a=sample(p.transform,18),b=sample(after.props.get(n).transform,0);a.forEach((v,j)=>close(v,b[j],.0001,n));}
  for(const [n,a] of before.actors){for(const k of ['root','neck']){const prev=sample(a[k],18),next=sample(after.actors.get(n)[k],0);prev.forEach((v,j)=>close(v,next[j],.0001,n));}}}
});
test('cart detours around actual paint and stops before its return; both axles and worker grips follow it',()=>{
 const c=clips[0],cart=c.props.get('supply_cart').transform;let amin=99;for(let t=0;t<=18;t+=.10){const [x,y,z,rx,ry,yaw]=sample(cart,t),a=yaw*Math.PI/180,C=Math.cos(a),S=Math.sin(a);
  for(const [id,xx,yy] of [['cart_axle_front',0,.205],['cart_axle_rear',0,-.205]]){const p=sample(c.props.get(id).transform,t);close(p[0],x+xx*C-yy*S,.009);close(p[1],y+xx*S+yy*C,.009);close(p[2]-.083,.001,.001);}
  for(const [hand,off] of [['l',.159],['r',-.159]]){const h=sample(c.actors.get('worker').hands[hand].keys,t);close(h[0],x+off*C+.40*S,.015);close(h[1],y+off*S-.40*C,.015);}
  const dx=-3.57-x,dy=.79-y,lx=dx*C+dy*S,ly=-dx*S+dy*C;amin=Math.min(amin,Math.hypot(Math.max(0,Math.abs(lx)-.265),Math.max(0,Math.abs(ly)-.31)));}
 assert.ok(amin>.23,`cart crosses paint: ${amin}`);const before=sample(cart,12.2),after=sample(cart,13.1);close(before[0],after[0],.004);close(before[1],after[1],.004);assert.ok(sample(cart,17.6)[5]-before[5]>130);
});
test('actual posed bodies afford the document, real hinge and map in their own intended edits',async()=>{
 for(const i of [0,1,2,3]){const b=await bench(i);
  if(i===0){for(const t of [12,13,14.4]){b.pose(t);const p=b.base.getObjectByName('duty_folder').localToWorld(B(.013,-.028,.09));b.ray([p.x,-p.z,p.y],'duty_folder');}}
  else if(i===1){for(const t of [4.5,5.3,5.4,6,6.6]){b.pose(t);b.ray([-3.57,.79,.008],'paint_drop');const cart=b.base.getObjectByName('supply_cart').localToWorld(B(0,.067,.4)).project(b.cam);assert.ok(Math.abs(cart.x)<.8&&Math.abs(cart.y)<.8,'avoidance beat: moving cart and paint should share the frame');}for(const t of [15.4,16.3,17.55]){b.pose(t);b.ray([-2.53,2.553,1.22],'live_gate_hinge');}}
  else if(i===2){for(const t of [5.8,7.2,8.5]){b.pose(t);const p=b.base.getObjectByName('sealed_envelope').localToWorld(B(.005,-.004,.033));b.ray([p.x,-p.z,p.y],'sealed_envelope');}}
  else for(const t of [4.8,6.1,7.5]){b.pose(t);const obj=b.base.getObjectByName('nina_map'),p=obj.localToWorld(B(-.01,-.02,.04));b.ray([p.x,-p.z,p.y],'nina_map');const tip=obj.worldToLocal(b.base.getObjectByName('nina_pencil').localToWorld(B(0,0,-.091)));assert.ok(tip.z>.024&&tip.z<.070,'pencil should hover in front of blank route');}
 }
});
