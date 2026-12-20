import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as T from '../../assets/visual/vendor/three.mjs';
import {GLTFLoader} from '../../assets/visual/vendor/gltf.mjs';
import {readClip,sample,frameCamera,applyProps,block} from '../../assets/visual/motion.mjs';
const root=new URL('../../',import.meta.url),visual=new URL('assets/visual/',root),read=p=>fs.readFileSync(new URL(p,root));
const src=read('assets/visual/stage.mjs').toString().replace(/(['"])\.\//g,'$1'+visual.href)+'\nexport {curve,footing,still,actorFrom,perform,B};';
const {curve,footing,still,actorFrom,perform,B,attachDressing}=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'));
const grants=JSON.parse(read('art/units/E06.json')).shots,shots=[3,4,5,6,90,91].map(n=>grants['E06.S01.P'+String(n).padStart(2,'0')]);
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
const pv=(c,k,t)=>sample(c.props.get(k).transform,t),hv=(c,r,k,t)=>sample(c.actors.get(r).hands[k].keys,t);
test('six new genuine timelines: primary, colleague feeds and no private card in common bodycam assets',()=>{for(const [i,s] of shots.entries()){const c=clips[i],ns=glb(s.dressing.model).nodes.map(n=>n.name),imgs=(glb(s.dressing.model).images||[]).map(x=>x.name);assert.equal(c.duration,[15,15,14,14,29,29][i]);assert.equal(ns.includes('d_yard_plan'),i===0||i===2);assert.equal(ns.includes('v_private_return'),i===1||i===3);assert.equal(imgs.includes('d_call_card'),i===0||i===2);assert.equal(imgs.includes('d_yard_plan'),i===0||i===2);const who=['denis','vera','denis','vera','timur','asya'][i];for(const k of raw[i].camera){const q=sample(c.actors.get(who).root,k[0]);assert.ok(Math.hypot(k[1]-q[0],k[2]-q[1])<.25,'body-camera did not travel with wearer');}assert.ok(c.props.get('shelter_drizzle_1').transform.length<=192);}assert.notDeepEqual(raw[4].camera,raw[5].camera);assert.deepEqual(raw[4].actors,raw[5].actors);});
test('volunteers carry folded wool around the actual bus footprint; waiting people stay behind their own entrance',()=>{const c=clips[4];for(const [n,r] of [['wool_bundle_a','older'],['wool_bundle_b','archivist'],['wool_bundle_c','asya']]){for(let t=0;t<=29;t+=.25){const b=pv(c,n,t),actor=sample(c.actors.get(r).root,t),l=hv(c,r,'l',t),h=hv(c,r,'r',t);assert.ok(Math.hypot(l[0]-h[0],l[1]-h[1])>.28);assert.ok(Math.hypot(b[0]-actor[0],b[1]-actor[1])<.263);if(n!=='wool_bundle_c'&&actor[0]<-3.1&&actor[0]>-8.35)assert.ok(actor[1]<2.38,'carrier entered blue bus shell');}}for(const r of ['porterc','porterd']){const t=c.actors.get(r).root;for(const k of t){close(k[1],t[0][1],.001);close(k[2],t[0][2],.001);assert.ok(k[2]>6.60);}}});
test('front axle hits the single paving joint exactly at +34.600; four tires rotate with travel, chalk and optional feeds share one clock',()=>{const c=clips[4],w=pv(c,'board_axle_f',21.6);close(w[1],3.00,.001);close(w[2],.092,.0001);assert.ok(pv(c,'board_axle_f',21.3)[1]<3&&pv(c,'board_axle_f',21.9)[1]>3);assert.ok(Math.abs(pv(c,'board_axle_f',27.3)[3])>950);assert.equal(sample(c.props.get('wash_mark').visible,23.19)[0],0);close(sample(c.props.get('wash_mark').transform,24.3)[6],1,.0001);for(const n of ['shelter_folded_platform','board_axle_f','wool_bundle_c']){for(const t of [0,4.6,15,21.6,28.2]){const a=pv(c,n,t),b=pv(clips[t<15?0:2],n,t<15?t:t-15);for(let i=0;i<3;i++)close(a[i],b[i],.001);}}});
test('posed actors leave real permission-specific information and both independent moving viewpoints legible',async()=>{for(const [i,n,t,point] of [[0,'d_yard_plan',6,[-.025,.01,.001]],[1,'v_private_return',3.3,[0,-.015,.014]],[2,'d_call_card',2.4,[-.01,.012,.001]],[4,'wool_bundle_a',10.7,[0,.02,.080]],[5,'wool_bundle_a',11.4,[0,.02,.080]]]){const b=await bench(i);b.pose(t);const obj=b.base.getObjectByName(n),p=obj.localToWorld(B(...point));b.ray([p.x,-p.z,p.y],n);}});
