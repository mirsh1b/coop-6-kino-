import {test} from 'node:test';
import assert from 'node:assert/strict';
import {T,B,read,readClip,frameCamera,curve,decode,glb} from './authoring/posed_court.mjs';
import {attachDressing} from '../../assets/visual/stage.mjs';

const stage='assets/visual/e07_airview.glb',prefix='assets/visual/';
const rows=JSON.parse(read('art/units/E07.json')).shots;
const ids=Array.from({length:8},(_,i)=>'E07.S05.P'+String(i+3).padStart(2,'0'));
const models=['e07_followup_h1','e07_followup_h2','e07_open_ward'];
const stockPath=id=>prefix+models[Math.floor((+id.slice(-2)-3)/2)]+'.glb';
const fixedPath=id=>stockPath(id).replace('.glb','_bay.glb');
const v=new T.Vector2(),tmp=new T.Vector3(),probe=new T.Raycaster();
const settings={near:.045,far:110};

// Production geometries and culling rules, indexed once for the quarter-second
// test. A triangle BVH avoids resubmitting the entire apartment mesh for every
// ray. It changes no game format and is never imported by the player.
function solids(world,use=()=>true){
 world.updateMatrixWorld(true);
 const faces=[];
 world.traverse(o=>{
  if(!o.isMesh||!use(o))return;
  for(let p=o;p;p=p.parent)if(!p.visible||p.userData?.stageGrantOnly)return;
  const geo=o.geometry,pos=geo.attributes.position,idx=geo.index;
  const verts=Array.from({length:pos.count},(_,i)=>new T.Vector3().fromBufferAttribute(pos,i).applyMatrix4(o.matrixWorld));
  const length=idx?.count??pos.count,draw=geo.drawRange;
  const groups=Array.isArray(o.material)?geo.groups:[{start:0,count:length,materialIndex:0}];
  for(const g of groups){
   const m=[].concat(o.material)[g.materialIndex];
   if(!m||m.name==='clear_glass'||m.transparent&&m.opacity<.65)continue;
   const lo=Math.max(g.start,draw.start),end=Math.min(g.start+g.count,draw.start+draw.count,length);
   for(let i=lo;i+2<end;i+=3){
    const [a,b,c]=[i,i+1,i+2].map(j=>verts[idx?idx.getX(j):j]);
    const bounds=new T.Box3().expandByPoint(a).expandByPoint(b).expandByPoint(c);
    faces.push({a,b,c,name:o.name,mid:bounds.getCenter(new T.Vector3()),bounds,side:m.side});
   }
  }
 });
 function build(list){
  const bounds=new T.Box3();for(const f of list)bounds.union(f.bounds);
  if(list.length<=12)return {bounds,list};
  const size=bounds.getSize(new T.Vector3()),axis=size.x>size.z?(size.x>size.y?'x':'y'):(size.z>size.y?'z':'y');
  list.sort((a,b)=>a.mid[axis]-b.mid[axis]);const half=list.length>>1;
  return {bounds,a:build(list.slice(0,half)),b:build(list.slice(half))};
 }
 return build(faces);
}
function nearest(tree,cutoff=settings.far){
 const ray=probe.ray,origin=ray.origin;
 let best;
 function traverse(node){
  if(!ray.intersectBox(node.bounds,tmp))return;
  if(!node.bounds.containsPoint(origin) && tmp.distanceTo(origin)>cutoff)return;
  if(!node.list){traverse(node.a);traverse(node.b);return;}
  for(const {a,b,c,side,name} of node.list){
   const point=side===T.BackSide?ray.intersectTriangle(c,b,a,true,tmp)
     :ray.intersectTriangle(a,b,c,side===T.FrontSide,tmp);
   if(!point)continue;
   const distance=point.distanceTo(origin);
   if(distance>=probe.near&&distance<=cutoff){cutoff=distance;best={distance,name};}
  }
 }
 traverse(tree);return best;
}



function inBay(o){
 for(let p=o;p;p=p.parent)if(p.name.startsWith('svc_bay_'))return true;
 return false;
}
function foundation(o){
 for(let p=o;p;p=p.parent)if(p.name==='svc_bay_foundation'||p.name.startsWith('svc_bay_foundation_'))return true;
 return false;
}
function fixedGeometry(o){
 for(let p=o;p;p=p.parent){
  if(/far_airliner|rolling_lamp|ward_cart|ward_wheel|freed_ward_camera|ward_camera_case|ward_(released|repaired)/.test(p.name))return false;
 }
 return true;
}
function bin(path){const b=read(path);return b.subarray(28+b.readUInt32LE(12));}

test('existing ward layouts and lenses remain individually granted',()=>{
 assert.deepEqual(Object.keys(rows).filter(k=>rows[k].dressing?.model?.endsWith('_bay.glb')).sort(),ids.slice(0,6));
 for(const id of ids)assert.equal(rows[id].model,stage);
 for(const id of ids.slice(-2))assert.equal(rows[id].dressing,undefined);
 for(const id of ids.slice(0,6)){
  assert.deepEqual(rows[id].dressing,{model:fixedPath(id)});
 }
 for(const n of models){
  const before=prefix+n+'.glb',after=prefix+n+'_bay.glb',a=glb(before),b=glb(after);
  const old=bin(before),now=bin(after);
  assert.ok(now.subarray(0,old.length).equals(old),'original branch meshes, images and props');
  assert.deepEqual(b.animations,a.animations);
  for(const field of ['nodes','meshes','materials','accessors','bufferViews','images','textures']){
   assert.deepEqual(b[field].slice(0,a[field].length),a[field],field);
  }
  assert.deepEqual(b.scenes[b.scene??0].nodes.slice(0,a.scenes[a.scene??0].nodes.length),a.scenes[a.scene??0].nodes);
  assert.deepEqual(b.nodes.slice(a.nodes.length).map(x=>x.name).sort(),['svc_bay_fittings','svc_bay_foundation','svc_bay_shell','svc_bay_stores']);
  assert.ok(read(after).byteLength-read(before).byteLength<250000);
  assert.deepEqual(b.images.slice(a.images.length).map(x=>x.name).sort(),['plaster','rubber','tile']);
 }
});

test('moving receiving corridor has no body-level opening behind the auxiliary bay',async()=>{
 const hz=process.env.M1_E07_DENSE==='1'?30:4;
 const camera=new T.PerspectiveCamera(42,16/9,settings.near,settings.far),cache={};
 let poses=0,rays=0,baseLow=0,closedLow=0,oldNearOverlap=0,outsideViewDiff=0,minNew=100;
 const detail=[],samples=[];
 for(const id of ids){
  const row=rows[id];
  const d=row.dressing?stockPath(id):'none';
  if(!cache[d]){
   const stock=await decode(stage);
   let recent;
   if(row.dressing){
    attachDressing(stock,await decode(d));
    const fixed=await decode(fixedPath(id));
    // Check layout name collisions with the base and the physical boundary.
    const copy=await decode(stage);attachDressing(copy,fixed);
    const box=new T.Box3(),toe=new T.Box3();
    fixed.traverse(o=>{if(o.isMesh&&inBay(o))(foundation(o)?toe:box).expandByObject(o,true);});
    assert.ok(toe.max.y<-.073&&toe.min.y>-.22,'repair stays beneath the original finish');
    assert.ok(box.max.x< -4.95&&box.min.y>-.2&&box.max.z<10.0&&box.min.z>5.70);
    recent=solids(fixed,inBay);
   }
   cache[d]={base:solids(stock,fixedGeometry),recent};
  }
  const {base,recent}=cache[d],clip=readClip(JSON.parse(read(row.clip)),curve);
  const counts={id,missed:0,low:0,closed:0,closedLow:0,open:0,overlap:0};
  for(let i=0;i<=Math.round(clip.duration*hz);i++){
   const t=i/hz;
   frameCamera(camera,clip,t,T,B);camera.updateMatrixWorld(true);poses++;
   for(let x=0;x<11;x++)for(let y=0;y<7;y++){
    rays++;probe.setFromCamera(v.set(.985*(2*x/10-1),.985*(2*y/6-1)),camera);probe.near=settings.near;
    const o=probe.ray.origin,dir=probe.ray.direction,old=nearest(base);
    if(old){
     if(recent&&old.distance<6.0&&nearest(recent,old.distance-0.01)){oldNearOverlap++;counts.overlap++;}
     continue;
    }
    const low=dir.y<=.015,al=recent&&nearest(recent);
    counts.missed++;
    if(low){baseLow++;counts.low++;}
    if(al){
     if(o.z<5.74&&dir.y>.015)outsideViewDiff++;
     counts.closed++;minNew=Math.min(minNew,al.distance);
     if(low){closedLow++;counts.closedLow++;}
    }
    else if(low)samples.push({id,t,x,y,o:o.toArray(),dir:dir.toArray()});
    else counts.open++;
   }
  }
  detail.push(counts);
 }
 if(process.env.M1_E07_DUMP==='1')console.log(JSON.stringify({poses,rays,baseLow,closedLow,oldNearOverlap,outsideViewDiff,minNew,detail,missingLow:samples.slice(0,12)}));
 assert.equal(poses,100*hz+8);
 assert.ok(baseLow>110);
 assert.equal(closedLow,baseLow,'all sampled floor-level rays must hit real interior');
 assert.equal(oldNearOverlap,0,'no original immediate action surface occluded');
 assert.equal(outsideViewDiff,0,'yard window view and aircraft line stay original');
 assert.ok(detail.slice(-2).every(r=>r.open>100&&r.closed===0),'keep existing outdoor sky in the last two views');
});
