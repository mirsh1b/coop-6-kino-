import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as T from '../../assets/visual/vendor/three.mjs';
import {GLTFLoader} from '../../assets/visual/vendor/gltf.mjs';
import {readClip,sample,frameCamera,applyProps,block} from '../../assets/visual/motion.mjs';
const root=new URL('../../',import.meta.url),visual=new URL('assets/visual/',root),read=p=>fs.readFileSync(new URL(p,root));
const src=read('assets/visual/stage.mjs').toString().replace(/(['"])\.\//g,'$1'+visual.href)+'\nexport {curve,footing,still,actorFrom,perform,B};';
const {curve,footing,still,actorFrom,perform,B,attachDressing}=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'));
const grants=JSON.parse(read('art/units/E03.json')).shots,shots=[7,8].map(n=>grants['E03.S04.P0'+n]);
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
const p=(c,k,t)=>sample(c.props.get(k).transform,t);
test('closed cabin hides all other-chapter material; physically open side windows, distinct sleeve props and no witnesses',()=>{for(const [i,s] of shots.entries()){const g=glb(s.dressing.model),ns=g.nodes.map(x=>x.name);assert.deepEqual(s.cast.map(c=>c.role),['denis','vera']);assert.equal(clips[i].duration,13);assert.ok(ns.includes('cab_hand_radio')&&ns.includes('park_console_tray'));assert.equal(ns.some(n=>n.includes('e04')||n.includes('ticket')||n.includes('pharmacy')),false);assert.equal(ns.includes('sleeve_paint'),!i);assert.equal(ns.includes('handkerchief_corner'),!!i);assert.equal(g.nodes.find(x=>x.name==='cab_hand_radio').extras.stageReplaces,'vera:radio');const source=glb(s.model),upp=glb('assets/visual/e03_park_car.glb');for(const name of ['court_park_leftdoor','court_park_rightdoor']){const mats=doc=>doc.meshes[doc.nodes.find(n=>n.name===name).mesh].primitives.map(p=>doc.materials[p.material].name);assert.deepEqual(mats(source),mats(upp).filter(m=>m!=='clear_glass'));assert.ok(mats(upp).includes('clear_glass'));close(p(clips[i],name,13)[5],name.includes('left')?42:-42,.001);}}assert.deepEqual(raw[0].actors,raw[1].actors);});
test('paper edge is a real 54° crease flattened to the same plane within the authored sound; radio is then resting on the console',()=>{for(const c of clips){for(const [t,deg] of [[2.82,-54],[3.10,-36],[3.38,-17],[3.73,0],[13,0]]){const edge=p(c,'thank_edge',t),page=p(c,'thank_sheet',t);close(edge[1]-page[1],-.092,.00001);close(edge[0]-page[0],0,.00001);close(edge[2]-page[2],0,.00001);close(edge[4],deg,.001);}assert.deepEqual(p(c,'cab_hand_radio',6.24),p(c,'cab_hand_radio',13));close(p(c,'cab_hand_radio',6.24)[2],.634,.001);assert.ok(sample(c.actors.get('vera').hands.r.keys,6.65)[3]<.001);}});
test('posed actors leave the real flattened sheet and each strictly private clothing cue optically visible',async()=>{for(const i of [0,1]){const b=await bench(i);for(const [t,n,local] of i?[[3.1,'cab_hand_radio',[0,-.018,.02]],[9.3,'handkerchief_corner',[.005,-.009,.020]],[10.4,'handkerchief_corner',[.005,-.009,.020]]]:[[3.2,'thank_sheet',[-.030,.025,.001]],[8.6,'sleeve_paint',[-.004,0,.001]],[9.7,'sleeve_paint',[-.004,0,.001]]]){b.pose(t);const obj=b.base.getObjectByName(n),pt=obj.localToWorld(B(...local));b.ray([pt.x,-pt.z,pt.y],n);}}});
