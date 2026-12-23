import {test} from 'node:test';
import assert from 'node:assert/strict';
import {T,B,read,readClip,frameCamera,curve,decode,glb} from './authoring/posed_court.mjs';
import {attachDressing} from '../../assets/visual/stage.mjs';

const PATH='assets/visual/e02_s01_city_context.glb';
const stage='assets/visual/e02_s03_neutral_yard.glb';
const rows=JSON.parse(read('art/catalog.json')).shots;
const ids=Object.keys(rows).filter(x=>x.startsWith('E02.S01.'));
const v=new T.Vector2(),tmp=new T.Vector3(),probe=new T.Raycaster();
const settings={near:.045,far:110};

// Production geometries and culling rules, indexed once for the quarter-second
// test. A triangle BVH avoids resubmitting the entire apartment mesh for every
// ray. It changes no game format and is never imported by the player.
function solids(world){
 world.updateMatrixWorld(true);
 const faces=[];
 world.traverse(o=>{
  if(!o.isMesh||/rain|ripple|puddle/i.test(o.name))return;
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
    faces.push({a,b,c,mid:bounds.getCenter(new T.Vector3()),bounds,side:m.side});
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
  for(const {a,b,c,side} of node.list){
   const point=side===T.BackSide?ray.intersectTriangle(c,b,a,true,tmp)
     :ray.intersectTriangle(a,b,c,side===T.FrontSide,tmp);
   if(!point)continue;
   const distance=point.distanceTo(origin);
   if(distance>=probe.near&&distance<=cutoff){cutoff=distance;best={distance};}
  }
 }
 traverse(tree);return best;
}

// Raster assets are separately verified by name/embedded payload, while this
// test uses the real production projection and otherwise unchanged GLB meshes.
test('textured scenery at a distance behind all six original moving views',async()=>{
 assert.equal(ids.length,6);
 assert.deepEqual(Object.keys(rows).filter(k=>rows[k].dressing?.model===PATH),[...ids.filter(k=>!/P0[56]$/.test(k)),'E02.S02.P01','E02.S02.P02']);
 assert.equal(rows['E02.S01.P05'].dressing.model,'assets/visual/e02_s01_intercom_elapsed.glb');
 assert.equal(rows['E02.S01.P06'].dressing.model,'assets/visual/e02_s01_truck_clock.glb');
 const doc=glb(PATH);
 assert.equal(new Set(doc.images.map(x=>x.name)).size,4);
 assert.ok(doc.images.every(x=>x.mimeType==='image/jpeg'&&doc.bufferViews[x.bufferView]?.byteLength>1024));
 assert.ok(doc.meshes.length>=5);
 const triangles=doc.meshes.reduce((n,m)=>n+m.primitives.reduce((z,p)=>z+doc.accessors[p.indices].count/3,0),0);
 assert.ok(triangles<=6000,'distant scenery exceeded geometry budget');
 const stock=await decode(stage),extra=await decode(PATH),before=solids(stock);
 attachDressing(stock,extra);const far=solids(stock.getObjectByName('shot_dressing'));
 const camera=new T.PerspectiveCamera(42,16/9,settings.near,settings.far);
 const detail=[];let poses=0,rays=0,baseMissing=0,fixed=0,baseHorizon=0,uncoveredHorizon=0,baseMiddle=0,fixedMiddle=0;
 let nearCollision=0,minNew=100;
 for(const id of ids){
  const row=rows[id]; assert.equal(row.model,stage);
  const clip=readClip(JSON.parse(read(row.clip)),curve);
  const times=[...new Set([...Array.from({length:clip.duration*4+1},(_,i)=>i/4),4.085,5.210])].sort((a,b)=>a-b);
  let missed=0,covered=0,sky=0,ground=0,near=0;
  for(const t of times){
   frameCamera(camera,clip,t,T,B);camera.updateMatrixWorld(true);poses++;
   for(let x=0;x<11;x++)for(let y=0;y<7;y++){
    rays++;probe.setFromCamera(v.set(.985*(2*x/10-1),.985*(2*y/6-1)),camera);probe.near=settings.near;
    const old=nearest(before);
    // New buildings should never enter the immediate action or cover existing
    // foreground, even if a future actor uses these exact camera tracks.
    if(old&&old.distance<15){
     if(nearest(far,old.distance-0.01)){near++;nearCollision++;}
     continue;
    }
    if(old)continue;
    baseMissing++;missed++;
    const horizon=probe.ray.direction.y<=.015,middle=probe.ray.direction.y<=.20;
    if(horizon)baseHorizon++;
    if(middle)baseMiddle++;
    const added=nearest(far);
    if(added){fixed++;covered++;if(middle)fixedMiddle++;minNew=Math.min(minNew,added.distance);}
    else if(horizon){uncoveredHorizon++;ground++;}
    else sky++;
   }
  }
  detail.push({id,poses:times.length,missed,covered,sky,ground,near});
 }
 const report={poses,rays,baseMissing,fixed,baseHorizon,uncoveredHorizon,baseMiddle,fixedMiddle,minNew,nearCollision,triangles,detail};
 if(process.env.M1_E02_DUMP==='1')console.log(JSON.stringify(report));
 assert.ok(baseHorizon>0,'original diagnostic had no measurable horizon misses');
 assert.equal(uncoveredHorizon,0,'ground/horizon still has unbacked rays');
 assert.ok(fixedMiddle/baseMiddle>.75,'missing context between sky and original set');
 assert.ok(minNew>15,'a distant surface entered the established action');
 assert.equal(nearCollision,0);
});
