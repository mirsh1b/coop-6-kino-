import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as T from '../../assets/visual/vendor/three.mjs';
import {GLTFLoader} from '../../assets/visual/vendor/gltf.mjs';
import {readClip,sample,frameCamera,applyProps,block} from '../../assets/visual/motion.mjs';
const root=new URL('../../',import.meta.url),visual=new URL('assets/visual/',root),read=p=>fs.readFileSync(new URL(p,root));
const src=read('assets/visual/stage.mjs').toString().replace(/(['"])\.\//g,'$1'+visual.href)+'\nexport {curve,footing,still,actorFrom,perform,B};';
const {curve,footing,still,actorFrom,perform,B,attachDressing}=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'));
const grants=JSON.parse(read('art/units/E03.json')).shots,shots=[1,2,3,4].map(n=>grants['E03.S04.P0'+n]);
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
test('two actual public-side routes and an original wall photo, never exchanging private map proof',()=>{
 for(const [i,s] of shots.entries()){const g=glb(s.dressing.model),names=g.nodes.map(x=>x.name),imgs=(g.images||[]).map(x=>x.name);
  assert.equal(clips[i].duration,20);assert.equal(names.includes('old_return_lock'),i===1);assert.equal(names.includes('new_map_stroke_1'),i===1);assert.equal(names.includes('new_map_stroke_2'),i===1);assert.equal(imgs.includes('public_side_wall'),i===3);assert.equal(names.includes('paper_wall_photo'),i===3);assert.equal(names.includes('duty_folder'),i%2===0);
 }
 assert.deepEqual(raw[0].camera,raw[2].camera);assert.notDeepEqual(raw[1].camera,raw[3].camera);assert.deepEqual(raw[0].actors.vera.root,raw[1].actors.vera.root);assert.deepEqual(raw[2].actors.vera.root,raw[3].actors.vera.root);
});
test('closed wall really separates the routes; all pencil/crease timing exists on the proper material',()=>{
 for(const [i,yes] of [[1,true],[3,false]]){const c=clips[i];let back=false;for(let t=0;t<=20;t+=.1){for(const r of ['nina','vera']){const [x,y]=sample(c.actors.get(r).root,t);if(y>3.0)back=true;
  if(x>=-4.52-.08&&x<=-2.62+.08)assert.ok(y<2.77-.18||y>2.77+.18,`${i} ${r} passed through left masonry ${t} ${x},${y}`);}}
  assert.equal(back,yes);const paper=c.props.get('map_right').transform;let a=sample(paper,20),b=sample(c.props.get('map_left').transform,20);close(a[5]-b[5],176,.01);assert.ok(sample(c.props.get('map_blue_cover').transform,20)[2]>sample(c.props.get('map_left').transform,20)[2]);
 }
 const c=clips[1];for(const [n,t0,t1] of [[1,13.4,14.2],[2,14.8,15.10]]){const p=c.props.get('new_map_stroke_'+n);assert.equal(sample(p.visible,t0-.005)[0],0);assert.equal(sample(p.visible,t1)[0],1);assert.ok(sample(p.transform,t0)[6]<.01);close(sample(p.transform,t1)[6],1,.0001);}
});
test('posed actors leave the far-side lock, drawn route, and actual photograph readable in separate views',async()=>{
 for(const i of [1,3]){const b=await bench(i);
  if(i===1){for(const t of [11.5,12.05]){b.pose(t);b.ray([-2.83,2.935,1.06],'old_return_lock');}
   for(const [t,n,t1] of [[14.3,1,14.2],[15.18,2,15.1]]){b.pose(t);const obj=b.base.getObjectByName('new_map_stroke_'+n),p=obj.localToWorld(B(n===1?.018:.010,0,n===1?.008:.015));b.ray([p.x,-p.z,p.y],'new_map_stroke_'+n);}
  }else for(const t of [12,13.45,14.55]){b.pose(t);const obj=b.base.getObjectByName('paper_wall_photo'),p=obj.localToWorld(B(-.025,-.002,.02));b.ray([p.x,-p.z,p.y],'paper_wall_photo');}
 }
});
