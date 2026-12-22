import {test} from 'node:test';
import assert from 'node:assert/strict';
import {T,B,read,readClip,frameCamera,curve,decode,glb} from './authoring/posed_court.mjs';
import {attachDressing} from '../../assets/visual/stage.mjs';

const base='assets/visual/e06_shelter.glb',next='assets/visual/e06_s02_transfer_context.glb';
const row=JSON.parse(read('art/units/E06.json')).shots;
const only='E06.S02.P90';
const actors=['e06_wait_observer','e06_wait_fixed_t'];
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




function added(o){
 for(let p=o;p;p=p.parent)if(p.name.startsWith('s90_'))return true;
 return false;
}
function bytes(path){const b=read(path);return b.subarray(28+b.readUInt32LE(12));}

test('only the authorized observer shot receives a new stage layer',()=>{
 assert.deepEqual(Object.keys(row).filter(k=>row[k].model===next),[only]);
 const spec=row[only];
 assert.equal(spec.stationaryPlatform,true);
 assert.equal(spec.clip,'assets/visual/clips/e06_wait_observer.json');
 assert.deepEqual(spec.dressing,{model:'assets/visual/e06_wait_observer.glb'});
 const a=glb(base), b=glb(next), old=bytes(base), now=bytes(next);
 assert.ok(now.subarray(0,old.length).equals(old),'preserve every prior geometry/texture/prop byte');
 for(const k of ['accessors','bufferViews','materials','meshes','nodes','textures','images','samplers']){
  if(a[k])assert.deepEqual(b[k].slice(0,a[k].length),a[k],k);
 }
 assert.deepEqual(b.animations,a.animations);
 assert.ok(b.nodes.slice(a.nodes.length).every(n=>n.name.startsWith('s90_')));
 assert.ok(read(next).byteLength-read(base).byteLength<250000);
});

test('both projectable observer lenses keep solid ground and open sky',async()=>{
 const hz=process.env.M1_E06P90_DENSE==='1'?30:4;
 const nextMesh=solids(await decode(next),added);
 const camera=new T.PerspectiveCamera(42,16/9,settings.near,settings.far);
 const detail=[],samples=[];
 let poses=0,rays=0,baseLow=0,closed=0,nearOverlap=0,skyHighest=-90,backingMin=100;
 for(const n of actors){
  const scene=await decode(base);
  attachDressing(scene,await decode('assets/visual/'+n+'.glb'));
  attachDressing(await decode(next),await decode('assets/visual/'+n+'.glb'));
  const world=solids(scene),clip=readClip(JSON.parse(read('assets/visual/clips/'+n+'.json')),curve);
  const c={n,missed:0,low:0,closedLow:0,near:0,sky:0};
  for(let i=0;i<=Math.round(clip.duration*hz);i++){
   const t=i/hz;
   frameCamera(camera,clip,t,T,B);camera.updateMatrixWorld(true);poses++;
   for(let x=0;x<11;x++)for(let y=0;y<7;y++){
    rays++;probe.setFromCamera(v.set(.985*(2*x/10-1),.985*(2*y/6-1)),camera);probe.near=settings.near;
    const o=probe.ray.origin,dir=probe.ray.direction,old=nearest(world);
    if(old){
     if(old.distance<13&&nearest(nextMesh,old.distance-0.01)){nearOverlap++;c.near++;}
     continue;
    }
    const low=dir.y<=.015,m=nearest(nextMesh);
    c.missed++;
    if(low){baseLow++;c.low++;}
    if(m){
     backingMin=Math.min(backingMin,m.distance);
     if(low){closed++;c.closedLow++;}
    }
    else if(low)samples.push({n,t,x,y,o:o.toArray(),dir:dir.toArray()});
    else{c.sky++;skyHighest=Math.max(skyHighest,Math.asin(dir.y)*180/Math.PI);}
   }
  }
  detail.push(c);
 }
 if(process.env.M1_E06P90_DUMP==='1')console.log(JSON.stringify({poses,rays,baseLow,closed,nearOverlap,skyHighest,backingMin,detail,missing:samples.slice(0,14)}));
 assert.equal(poses,76*hz+2);
 assert.ok(baseLow>3000);
 assert.equal(closed,baseLow,'a ground/horizon ray still sees outside the civic shelter');
 assert.equal(nearOverlap,0,'a near existing feature would be covered');
 assert.ok(backingMin>11 && detail.every(c=>c.sky>50) && skyHighest>6,'keep actual distance and upper sky');
});
