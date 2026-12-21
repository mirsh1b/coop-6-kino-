import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as T from '../../assets/visual/vendor/three.mjs';
import {GLTFLoader} from '../../assets/visual/vendor/gltf.mjs';
import {readClip,sample,frameCamera,applyProps,block} from '../../assets/visual/motion.mjs';

const root=new URL('../../',import.meta.url),visual=new URL('assets/visual/',root);
const read=p=>fs.readFileSync(new URL(p,root)),json=p=>JSON.parse(read(p));
const src=read('assets/visual/stage.mjs').toString().replace(/(['"])\.\//g,'$1'+visual.href)
 +'\nexport {curve,footing,still,actorFrom,perform,B,dressVisible};';
const stage=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'));
const units=json('art/units/E06.json').shots,raw=['P05','P06'].map(key=>json(units['E06.S04.'+key].clip));
const specs=['P05','P06'].map(key=>units['E06.S04.'+key]);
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
const allRoles=['denis','vera','gleb','marina','older','archivist'];
async function bench(i){
 const s=specs[i],backdrop=(await load(s.model)).clone(true),scene=new T.Scene(),camera=new T.PerspectiveCamera(42,16/9,.06,110);
 stage.attachDressing(backdrop,await load(s.dressing.model));scene.add(backdrop);
 const actors={};for(const r of s.cast)if(allRoles.includes(r.role)){
  const a=actors[r.role]=stage.actorFrom(await load(r.model),r.role,new T.Texture());stage.dressVisible(a,'command');scene.add(a.group);
 }
 const w={n:{},scenery:backdrop,actors};
 function pose(t,rays=false){
  for(const [role,a] of Object.entries(actors)){
   stage.perform(a,block(c[i],role,t,stage.footing,stage.still),{},t,t,s.setup,'R3');a.group.updateMatrixWorld(true);
   if(rays)a.mesh.traverse(o=>{if(o.isSkinnedMesh){o.skeleton.update();o.computeBoundingSphere();if(o.boundingBox)o.computeBoundingBox();}});
  }
  applyProps(w,c[i],t,T,stage.B);scene.updateMatrixWorld(true);
  frameCamera(camera,c[i],t,T,stage.B);camera.updateMatrixWorld(true);
 }
 const visible=h=>{for(let obj=h.object;obj;obj=obj.parent)if(!obj.visible)return false;return true;};
 function target(q,n,allowed=[]){
  const v=q.clone().project(camera);assert.ok(Math.abs(v.x)<.94&&Math.abs(v.y)<.94&&Math.abs(v.z)<1,n+' projection '+v.toArray());
  const d=q.clone().sub(camera.position),rc=new T.Raycaster(camera.position,d.clone().normalize(),.06,d.length()-.043);
  const hits=rc.intersectObjects([backdrop,...Object.values(actors).map(a=>a.mesh)],true);
  const deepest=hits.find(x=>{
   if(!visible(x))return false;
   for(let p=x.object;p;p=p.parent)if(allowed.includes(p.name)||allowed.some(name=>p===actors[name]?.mesh||p===actors[name]?.group))return false;
   return true;
  });
  assert.ok(!deepest,n+' occluded by '+deepest?.object?.name);
 }
 return {pose,actors,backdrop,camera,target};
}

test('the ordinary R3 is the authored P05/P06 pair (0–23s) with two cameras and one physical performance',()=>{
 const score=read('story/production/staging-E06.tsv').toString().split('\n').map(l=>l.trimEnd().split('\t'));
 for(let i=0;i<2;i++){
  const row=score.find(x=>x[0]==='E06.S04.P0'+(5+i));assert.equal(row[2],'0');assert.equal(row[3],'23000');assert.equal(row[4],i?'vera':'denis');assert.equal(row.at(-1),'R3');
  assert.equal(c[i].clock,'shot');assert.equal(c[i].duration,23);
 }
 assert.deepEqual(raw[0].actors,raw[1].actors);assert.deepEqual(raw[0].props,raw[1].props);assert.notDeepEqual(raw[0].camera,raw[1].camera);assert.equal(specs[0].dressing.model,specs[1].dressing.model);
 const glb=meta(specs[0].dressing.model);assert.equal(glb.nodes.filter(q=>q.name==='handoff_dolly').length,1);assert.equal(glb.nodes.filter(q=>q.name.startsWith('handoff_wheel_')).length,4);assert.ok(glb.nodes.some(q=>q.name==='handoff_threshold'));assert.ok(!glb.nodes.some(q=>q.name.startsWith('private')));
});
test('second cart departs only under a supported load, wheels follow its true bearings and travel, exits remain clear',()=>{
 let last=null,distance=0,minDist=Infinity,bus=Infinity;const p=c[0];
 for(let k=0;k<=230;k++){
  const t=k*.1,base=pos(p,'handoff_dolly',t),v=new Map();
  if(last)distance+=Math.hypot(base[0]-last[0],base[1]-last[1]);last=base;
  for(const [role,a] of p.actors){
   const b=block(p,role,t,stage.footing,stage.still),x=b.pos.x,y=-b.pos.z;
   for(const [name,q] of v){const df=Math.hypot(x-q[0],y-q[1]);minDist=Math.min(minDist,df);assert.ok(df>.415,'bodies overlap: '+role+' / '+name+' '+t+' '+df);}
   v.set(role,[x,y]);
   if(x<-2.9&&y>5.85&&y<6.88){if(y>6.30)assert.ok(x>-4.18&&x<-2.88,'doorway not clear: '+role+' '+t);}
   const distBus=Math.hypot(Math.max(-8.35-x,0,x+3.11),Math.max(2.53-y,0,y-4.31));bus=Math.min(bus,distBus);assert.ok(distBus>.20,'bus '+role+' '+t+' '+distBus);
   if(t>5.4&&t<7.6&&['gleb','marina'].includes(role)){const side=role==='gleb'?'r':'l';assert.ok(sample(a.hands[side].keys,t)[3]>.995);}
  }
  for(const [nm,dx,dy] of [['nw',-.37,.24],['ne',.37,.24],['sw',-.37,-.24],['se',.37,-.24]]){
   const wheel=pos(p,'handoff_wheel_'+nm,t);approach(wheel[0],base[0]+dx,.00001,nm);approach(wheel[1],base[1]+dy,.00001,nm);approach(wheel[2],.085,.00001,'tangent ground');approach(wheel[4],distance/.085*180/Math.PI,1,'spinning, not sliding');
  }
  if(t>20)assert.deepEqual(base,pos(p,'handoff_dolly',23));
 }
 assert.ok(distance>2.69&&distance<2.77,'travel '+distance);assert.ok(last[0]>.60&&last[1]>5.08);
 for(const role of ['older','archivist']){const a=p.actors.get(role);assert.ok(a.root[0][2]>6.8);assert.ok(a.root.at(-1)[2]<5.4);}
});
test('actual skinned hands remain on their own padded bar throughout transfer, neither angle lets the load go',async()=>{
 const w=await bench(0);
 let worst=0,count=0;
 for(let k=0;k<=92;k++){
  const t=k*.25;w.pose(t);
  for(const [r,h,dx,side] of [['denis','l',.285,-1],['vera','r',.285,1],['gleb','r',-.235,-1],['marina','l',-.235,1]]){
   const a=w.actors[r],state=sample(c[0].actors.get(r).hands[h].keys,t);if(state[3]<.997)continue;
   const pad=w.backdrop.getObjectByName('handoff_dolly').localToWorld(stage.B(dx,.317*side,1.056));
   const palm=a.bones['hand_'+h].getWorldPosition(new T.Vector3()).lerp(a.bones['middle_01_'+h].getWorldPosition(new T.Vector3()),.68);
   const delta=pad.distanceTo(palm);worst=Math.max(worst,delta);count++;assert.ok(delta<.085,r+' '+t+' '+delta);
  }
 }
 assert.ok(count>=191);console.log('physical contacts',count,'max palm-target mm',Math.round(worst*1000));
});
test('role-specific real lens can see passing load, then the escorted adults leaving the portal',async()=>{
 for(let i=0;i<2;i++){
  const w=await bench(i);
  for(const t of [3.8,5.2,15.2,18]){
   w.pose(t,true);
   const cart=w.backdrop.getObjectByName('handoff_dolly'),r=i?'marina':'gleb',adult=i?'archivist':'older';
   if(t<10)w.target(cart.localToWorld(stage.B(-.235,i?.317:-.317,1.065)),'grip:'+i+'@'+t,['handoff_dolly',r]);
   else w.target(w.actors[adult].bones.head.getWorldPosition(new T.Vector3()),'exit:'+i+'@'+t,[adult]);
  }
 }
});
