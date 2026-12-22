import {test} from 'node:test';
import assert from 'node:assert/strict';
import {T,B,read,readClip,frameCamera,curve,decode,glb} from './authoring/posed_court.mjs';
import {attachDressing} from '../../assets/visual/stage.mjs';

const PATH='assets/visual/e06_s05_basin.glb';
const DRESSING='assets/visual/e06_quay_outbox.glb';
const stage='assets/visual/e06_launch.glb';
const rows=JSON.parse(read('art/units/E06.json')).shots;
const ids=[7,8,9,10].map(n=>'E06.S05.P'+String(n).padStart(2,'0'));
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


function basename(o){
 for(let p=o;p;p=p.parent)if(p.name.startsWith('basin_'))return true;
 return false;
}

test('launch extension only changes the four allowed scene-local model refs and preserves original buffers except the intentional water-normal repair',()=>{
 assert.deepEqual(Object.keys(rows).filter(k=>rows[k].model===PATH).sort(),ids);
 assert.ok(Object.values(rows).every(r=>r.model!==stage),'keep only packaged composite');
 const a=glb(stage),b=glb(PATH),oldRaw=read(stage),newRaw=read(PATH);
 const oldData=oldRaw.subarray(28+oldRaw.readUInt32LE(12)),newData=newRaw.subarray(28+newRaw.readUInt32LE(12));
 const water=a.nodes.find(n=>n.name==='water_surface__Water');
 const w=a.meshes[water.mesh].primitives[0],view=a.bufferViews[a.accessors[w.attributes.NORMAL].bufferView];
 // All embedded sources, positions, indices, materials, UVs and the hull/boat are exact.
 const lo=view.byteOffset,hi=lo+view.byteLength;
 assert.ok(newData.subarray(0,lo).equals(oldData.subarray(0,lo)));
 assert.ok(newData.subarray(hi,oldData.length).equals(oldData.subarray(hi)));
 assert.ok(!newData.subarray(lo,hi).equals(oldData.subarray(lo,hi)));
 assert.deepEqual(b.animations,a.animations);
 for(const k of ['accessors','bufferViews','materials','meshes','nodes','textures','images','samplers']){
  if(a[k])assert.deepEqual(b[k].slice(0,a[k].length),a[k],k);
 }
 const oldRoots=a.scenes[a.scene??0].nodes,newRoots=b.scenes[b.scene??0].nodes;
 assert.deepEqual(newRoots.slice(0,oldRoots.length),oldRoots);
 assert.ok(newRoots.slice(oldRoots.length).every(i=>b.nodes[i].name.startsWith('basin_')));
 assert.deepEqual([...new Set(b.images.slice(a.images.length).map(x=>x.name))].sort(),['brick','iron','stone','water']);
 assert.ok(b.images.slice(a.images.length).every(x=>x.mimeType==='image/jpeg'&&b.bufferViews[x.bufferView]?.byteLength>1024));
 assert.ok(newRaw.byteLength-oldRaw.byteLength<640000,'distant scenery exceeded asset budget');
 for(const [index,id] of ids.entries()){
  assert.equal(rows[id].set,'e06_launch');
  assert.deepEqual(rows[id].dressing,index<2?{model:DRESSING}:undefined);
 }
});

test('native E06 launch camera paths keep a physical shore and water horizon',async()=>{
 const stock=await decode(stage),extra=await decode(PATH),dressing=await decode(DRESSING);
 const newBeach=solids(extra,basename),before=solids(stock);
 attachDressing(stock,dressing);
 const beforeDressing=solids(stock);
 attachDressing(extra,dressing); // Production path rejects duplicate node names.
 const camera=new T.PerspectiveCamera(42,16/9,settings.near,settings.far);
 const detail=[];
 const hz=process.env.M1_E06_DENSE==='1'?30:4;
 let poses=0,rays=0,baseMissing=0,fixed=0,baseHorizon=0,uncoveredHorizon=0;
 let baseMiddle=0,fixedMiddle=0,nearCollision=0,minNew=100,skyMax=-90;
 const holes=[],collides={};
 for(const id of ids){
  const row=rows[id];
  const clip=readClip(JSON.parse(read(row.clip||Object.values(row.performances)[0].clip)),curve);
  const times=Array.from({length:clip.duration*hz+1},(_,i)=>i/hz);
  const oldWorld=row.dressing?beforeDressing:before;
  let missed=0,covered=0,sky=0,ground=0,near=0;
  for(const t of times){
   frameCamera(camera,clip,t,T,B);camera.updateMatrixWorld(true);poses++;
   for(let x=0;x<11;x++)for(let y=0;y<7;y++){
    rays++;probe.setFromCamera(v.set(.985*(2*x/10-1),.985*(2*y/6-1)),camera);probe.near=settings.near;
    const old=nearest(oldWorld),dir=probe.ray.direction;
    if(old&&old.distance<10){
     const nearer=nearest(newBeach,old.distance-0.01);
     if(nearer){near++;nearCollision++;const key=old.name+' > '+nearer.name; collides[key]=(collides[key]||0)+1;}
     continue;
    }
    if(old)continue;
    baseMissing++;missed++;
    const horizon=dir.y<=.015,middle=dir.y<=.064;
    if(horizon)baseHorizon++;
    if(middle)baseMiddle++;
    const added=nearest(newBeach);
    if(added){fixed++;covered++;if(middle)fixedMiddle++;minNew=Math.min(minNew,added.distance);}
    else if(horizon){uncoveredHorizon++;ground++;holes.push({id,t,x,y,eye:probe.ray.origin.toArray(),dir:dir.toArray()});}
    else {sky++;skyMax=Math.max(skyMax,Math.asin(dir.y)*180/Math.PI);}
   }
  }
  detail.push({id,poses:times.length,missed,covered,sky,ground,near});
 }
 const report={poses,rays,baseMissing,fixed,baseHorizon,uncoveredHorizon,baseMiddle,fixedMiddle,minNew,nearCollision,skyMax,detail};
 if(process.env.M1_E06_DUMP==='1')console.log(JSON.stringify({report,collides,holes}));
 assert.equal(poses,50*hz+4);
 assert.ok(baseHorizon>2000,'original diagnostic had no measurable horizon misses');
 assert.equal(uncoveredHorizon,0,'ground/horizon still has unbacked rays');
 assert.ok(fixedMiddle/baseMiddle>.98,'missing context between sky and original set');
 assert.ok(skyMax>9,'this open port deliberately does not cap the sky');
 assert.equal(nearCollision,0,'panel obscures an original near-field surface');
});
