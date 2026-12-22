/** Offline optical regression. Real posed, skinned scene, real finite lens and 72 target surface points. */
import assert from 'node:assert/strict';
import {T,read,readClip,frameCamera,applyProps,block,curve,footing,still,actorFrom,perform,B,decode}
 from '../../tests/client/authoring/posed_court.mjs';
import {attachDressing} from '../../assets/visual/stage.mjs';

const base=JSON.parse(read('art/units/E08.json')).shots['E08.S06.P07'];
const clip=id=>readClip(JSON.parse(read('assets/visual/clips/e08_'+id+'.json')),curve);
const cuts=[clip('exit_wrap_r1p07'),clip('exit_wrap_r1p08')];
const original=[clip('canopy_s06p07'),clip('canopy_s06p08')];
const opening=[clip('threshold_p01'),clip('threshold_p02')];
const scene=new T.Scene(),scenery=await decode(base.model);
attachDressing(scenery,await decode('assets/visual/e08_threshold_r1.glb'));
scenery.traverse(o=>{if(o.userData?.stageGrantOnly===true)o.visible=false});scene.add(scenery);
const w={scenery,actors:{},n:{}};
for(const e of base.cast){
 const a=actorFrom(await decode(e.model),e.role,new T.Texture());w.actors[e.role]=a;
 const tier=cuts[0].actors.get(e.role)?.costume||'patrol';
 for(const [k,meshes]of Object.entries(a.uniforms))for(const m of meshes)m.visible=k===tier;
 for(const m of a.carrier)m.visible=tier==='patrol';scene.add(a.group);
}
const wrap=scenery.getObjectByName('thresh_wrap'),cam=new T.PerspectiveCamera(42,16/9,.025,100);
function eachTri(o,point,fn){
 const g=o.geometry,ps=g.attributes.position,idx=g.index,pts=[];
 for(let i=0;i<ps.count;i++)pts[i]=point(o.localToWorld(o.getVertexPosition(i,new T.Vector3())));
 for(let i=0;i<(idx?idx.count:ps.count);i+=3)fn(...[i,i+1,i+2].map(n=>pts[idx?idx.getX(n):n]));
}
function surfacePoints(){
 const triangles=[];scene.updateMatrixWorld(true);
 wrap.traverse(o=>{if(o.isMesh)eachTri(o,p=>wrap.worldToLocal(p),(a,b,c)=>triangles.push([a,b,c]))});
 const pts=[],hit=new T.Vector3();
 for(const y of [-.012,0,.010])for(let n=0;n<24;n++){
  const theta=(n+.31)*Math.PI*2/24,ray=new T.Ray(new T.Vector3(0,y,0),new T.Vector3(Math.cos(theta),0,Math.sin(theta)));let far=0;
  for(const [a,b,c] of triangles)if(ray.intersectTriangle(a,b,c,false,hit))far=Math.max(far,Math.hypot(hit.x,hit.z));
  assert.ok(far>.032&&far<.076,'missing physical textile intersection');
  pts.push(ray.at(far,new T.Vector3()));
 }
 return pts;
}
const localPoints=surfacePoints();
function tree(tris){
 const bb=new T.Box3();for(const t of tris)bb.union(t.box);
 if(tris.length<=24)return {bb,tris};
 const e=bb.getSize(new T.Vector3()),d=e.x>e.y&&e.x>e.z?'x':e.y>e.z?'y':'z';
 tris.sort((a,b)=>(a.box.max[d]+a.box.min[d])-(b.box.max[d]+b.box.min[d]));
 const n=tris.length>>1;return {bb,l:tree(tris.slice(0,n)),r:tree(tris.slice(n))};
}
const tmp=new T.Vector3();
function blocked(node,ray,limit){
 const b=ray.intersectBox(node.bb,tmp);
 if(!b||(!node.bb.containsPoint(ray.origin)&&b.distanceToSquared(ray.origin)>limit))return false;
 if(node.tris){for(const t of node.tris){let h=ray.intersectTriangle(t.a,t.b,t.c,false,tmp);if(h&&h.distanceToSquared(ray.origin)<limit)return true;}return false;}
 return blocked(node.l,ray,limit)||blocked(node.r,ray,limit);
}
function productionDepth(target){
 const pad=new T.Vector3(3.1,2.1,3.1),area=new T.Box3(target.clone().sub(pad),target.clone().add(pad)),tris=[];
 scene.traverseVisible(o=>{
  if(!o.isMesh||o.material?.transparent&&o.material.opacity<.65)return;
  if(o.isSkinnedMesh){o.skeleton.update();o.computeBoundingBox();}else if(!o.geometry.boundingBox)o.geometry.computeBoundingBox();
  const bounds=(o.isSkinnedMesh?o.boundingBox:o.geometry.boundingBox).clone().applyMatrix4(o.matrixWorld);
  if(!bounds.intersectsBox(area))return;
  eachTri(o,p=>p,(a,b,c)=>{const box=new T.Box3().setFromPoints([a,b,c]);if(box.intersectsBox(area))tris.push({a,b,c,box})});
 });
 return tree(tris);
}
function check(c,t,pts,depth){
 frameCamera(cam,c,t,T,B);cam.updateMatrixWorld();let visible=0,px=new T.Box2();
 for(const p of pts){
  const v=p.clone().project(cam);
  if(Math.abs(v.x)>.95||Math.abs(v.y)>.95||v.z<=0||v.z>=1)continue;
  const dir=p.clone().sub(cam.position);const limit=dir.length()-.0015;
  if(blocked(depth,new T.Ray(cam.position,dir.normalize()),limit*limit))continue;
  visible++;px.expandByPoint(new T.Vector2((v.x+1)*400,(v.y+1)*225));
 }
 const size=px.getSize(new T.Vector2());return {visible,spanPx:+Math.max(size.x,size.y).toFixed(1)};
}
const openingCheck=process.argv.includes('--opening');
const clipPair=openingCheck?opening:cuts;
for(const t of openingCheck?[9.6,11.85,13.28,18.17]:[2.25,3.2,4.1,5.25,6.7]){
 for(const [r,a] of Object.entries(w.actors)){
  perform(a,block(clipPair[0],r,t,footing,still),{},t,t+(openingCheck?0:20),'measured',null);a.group.updateMatrixWorld(true);
 }
 applyProps(w,clipPair[0],t,T,B);scene.updateMatrixWorld(true);assert.ok(wrap.visible);
 const pts=localPoints.map(p=>wrap.localToWorld(p.clone())),depth=productionDepth(wrap.getWorldPosition(new T.Vector3()));
 const seen=clipPair.map(c=>check(c,t,pts,depth)),old=original.map(c=>check(c,t,pts,depth));
 console.log(JSON.stringify({sceneSeconds:t+(openingCheck?0:20),visibleOf72:seen,stockLensesSamePose:openingCheck?undefined:old}));
 if(!openingCheck)for(const lens of seen){assert.ok(lens.visible>=17,'material is in-frustum but obstructed');assert.ok(lens.spanPx>=32,'screen silhouette too small at 800×450');}
}
