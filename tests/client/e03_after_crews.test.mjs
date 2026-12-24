import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as T from '../../assets/visual/vendor/three.mjs';
import {GLTFLoader} from '../../assets/visual/vendor/gltf.mjs';
import {readClip,sample,frameCamera,applyProps,block} from '../../assets/visual/motion.mjs';
const root=new URL('../../',import.meta.url),visual=new URL('assets/visual/',root),read=p=>fs.readFileSync(new URL(p,root));
const src=read('assets/visual/stage.mjs').toString().replace(/(['"])\.\//g,'$1'+visual.href)+'\nexport {curve,footing,still,actorFrom,perform,B};';
const {curve,footing,still,actorFrom,perform,B,attachDressing}=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'));
const grants=JSON.parse(read('art/units/E03.json')).shots,shots=[5,6].map(n=>grants['E03.S04.P0'+n]);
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
const hand=(r,side,t)=>sample(r.hands[side].keys,t),p=(c,n,t)=>sample(c.props.get(n).transform,t);
test('original panel crossings, wheel release & lifted load obey two distinct floor corridors',()=>{
 for(const c of clips){assert.equal(c.duration,20);const A=c.actors;let old=-99,sign=false;for(let t=0;t<=20;t+=.1){const a=p(c,'west_panel',t),b=p(c,'east_panel',t);if(a[0]>=b[0])sign=true;assert.ok(a[1]-b[1]>1.30);assert.ok(a[0]>=old-.001);old=a[0];}assert.ok(sign);close(p(c,'west_panel',20)[2]+.025-.295,.72,.001);close(p(c,'return_box',9.59)[2]-.119,.545,.0001);assert.ok(p(c,'return_box',12.3)[2]>.99);
 const wheel=p(c,'brake_wheel',8.9),mh=hand(A.get('marina'),'r',8.9);close(mh[0],wheel[0],.001);close(mh[2]-wheel[2],.229,.001);assert.ok(Math.abs(mh[1]-wheel[1])<.201);assert.ok(Math.abs(hand(A.get('marina'),'r',9.65)[2]-wheel[2])>.25);for(const t of [9.6,10.15,10.8,12.2,17.1,20]){const v=p(c,'return_box',t),r=hand(A.get('gleb'),'r',t);close(r[0]-v[0],.183,.001);close(r[1]-v[1],.045,.001);close(r[3],1,.0001);}
 for(const [role,side,off] of [['anton','l',-.49],['adultb','r',.49]])for(const t of [0,4.2,7.3,15.2,20]){const h=hand(A.get(role),side,t),b=p(c,'east_panel',t);close(h[0]-b[0],off,.002);close(h[2]-b[2],-.20,.002);}
 for(const [role,side,delta] of [['nina','r',-.065],['denis','l',.065]]){const h=hand(A.get(role),side,17.1),v=p(c,'signed_receipt',17.1);close(h[0]-v[0],delta,.001);close(h[3],1,.001);}assert.equal(hand(A.get('nina'),'r',18)[3],0);}
});
test('no private report mesh, downloaded ink or texture in the partner camera',()=>{for(const [i,s] of shots.entries()){const g=glb(s.dressing.model),ns=g.nodes.map(x=>x.name);assert.equal(ns.includes('marina_log'),!i);assert.equal(ns.includes('marina_ink'),!i);assert.equal((g.images||[]).some(x=>x.name==='actual_mark_sheet'),!i);assert.equal(clips[i].props.has('marina_pen'),!i);}assert.deepEqual(raw[0].actors,raw[1].actors);});
test('posed actors do not mask the recorded mark or the box at its actual lift',async()=>{for(const i of [0,1]){const b=await bench(i);for(const t of i?[10.5,11.3]:[13.95,14.4]){b.pose(t);const n=i?'return_box':'marina_log',obj=b.base.getObjectByName(n),pt=obj.localToWorld(B(...(i?[-.194,.01,.015]:[.025,-.013,.028])));b.ray([pt.x,-pt.z,pt.y],n);}}});
test("Vera's carrying and receipt beats remain readable after the lift",async()=>{
 const b=await bench(1),defects=[];
 for(const [object,times,local] of [
  ['return_box',[13.2,13.92,14.65,15.55],[0,0,.116]],
  ['signed_receipt',[16.2,17.1,17.65],[.020,0,.024]]
 ]){
  for(const t of times){b.pose(t);const p=b.base.getObjectByName(object).localToWorld(B(...local));try{b.ray([p.x,-p.z,p.y],object);}catch(err){defects.push(t+'s: '+err.message);}}
 }
 assert.deepEqual(defects,[]);
});
test('the near faces remain intact while both crews hold real stand-off grips',async()=>{
 const b=await bench(0),v=new T.Vector3(),I=new T.Matrix4(),workers=[
  ['adulta','r','west_panel',.49],['gleb','l','west_panel',-.49],
  ['anton','l','east_panel',-.49],['adultb','r','east_panel',.49],
 ];
 for(const [who,side,panel,anchor] of workers){
  const skin=[];b.actors[who].mesh.traverse(m=>{
   if(!m.isSkinnedMesh||!m.visible)return;const attr=m.geometry.attributes,pts=[];
   for(let i=0;i<attr.position.count;i++){
    let top=-1,bone='';for(let j=0;j<4;j++){const w=attr.skinWeight.getComponent(i,j);
     if(w>top){top=w;bone=m.skeleton.bones[attr.skinIndex.getComponent(i,j)]?.name||'';}}
    if(/^(upperarm|lowerarm|hand|thumb_|index_|middle_|ring_|pinky_)/.test(bone))
     pts.push([i,bone.endsWith('_'+side)&&!/^(upperarm|lowerarm)/.test(bone)]);
   }
   if(pts.length)skin.push([m,pts]);
  });
  const held=panel==='east_panel'?[0,2.4,5.44,6.04,7.8,9.6,13.2,17.1,20]:[0,2.4,5.44,6.04,7.8,8.35];
  for(const t of held){b.pose(t);I.copy(b.base.getObjectByName(panel).matrixWorld).invert();let protruding=0,handleGap=Infinity;
   for(const [m,pts] of skin)for(const [i,isGripHand] of pts){m.getVertexPosition(i,v).applyMatrix4(m.matrixWorld).applyMatrix4(I);
    const x=v.x,y=-v.z,z=v.y;
    if(Math.abs(x)<.585&&z>=-.27&&z<=.32&&y<-.0205)protruding++;
    if(isGripHand){const end=Math.max(0,z-.12,-.20-z),ax=who==='gleb'?-.53:anchor;handleGap=Math.min(handleGap,Math.abs(Math.hypot(x-ax,y-.171,end)-.020));}
   }
   assert.equal(protruding,0,who+' visible through '+panel+' at '+t);
   assert.ok(handleGap<.005,who+' misses grip by '+handleGap+'m at '+t);
  }
 }
});
