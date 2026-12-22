// Static opaque stage geometry only. In this conservative proof mobile/held
// articles and actors may disappear; none of them is allowed to be a sky plug.
import {T} from './posed_court.mjs';
export function surfaceTree(world,include=()=>true){
 world.updateMatrixWorld(true);const faces=[];
 world.traverse(o=>{
  if(!o.isMesh||!include(o))return;
  for(let n=o;n;n=n.parent)if(!n.visible||n.userData?.stageGrantOnly)return;
  const geo=o.geometry,pos=geo.attributes.position,idx=geo.index;
  const vert=Array.from({length:pos.count},(_,i)=>new T.Vector3().fromBufferAttribute(pos,i).applyMatrix4(o.matrixWorld));
  const length=idx?.count??pos.count,draw=geo.drawRange;
  const groups=Array.isArray(o.material)?geo.groups:[{start:0,count:length,materialIndex:0}];
  for(const g of groups){
   const m=[].concat(o.material)[g.materialIndex];if(!m||m.name==='clear_glass'||m.transparent&&m.opacity<.65)continue;
   const end=Math.min(g.start+g.count,draw.start+draw.count,length);
   for(let i=Math.max(g.start,draw.start);i+2<end;i+=3){
    const [a,b,c]=[i,i+1,i+2].map(j=>vert[idx?idx.getX(j):j]);const box=new T.Box3().expandByPoint(a).expandByPoint(b).expandByPoint(c);
    faces.push({a,b,c,box,mid:box.getCenter(new T.Vector3()),side:m.side});
   }
  }
 });
 function build(list){
  const box=new T.Box3();for(const f of list)box.union(f.box);
  if(list.length<=12)return {box,list};const size=box.getSize(new T.Vector3());const axis=size.x>size.z?(size.x>size.y?'x':'y'):(size.z>size.y?'z':'y');
  list.sort((a,b)=>a.mid[axis]-b.mid[axis]);const h=list.length>>1;return {box,a:build(list.slice(0,h)),b:build(list.slice(h))};
 }
 return build(faces);
}
const tmp=new T.Vector3();
export function firstDistance(ray,tree,near,far){
 let best=Infinity;
 function visit(node){
  if(!ray.intersectBox(node.box,tmp))return;
  if(!node.box.containsPoint(ray.origin)&&tmp.distanceTo(ray.origin)>Math.min(far,best))return;
  if(!node.list){visit(node.a);visit(node.b);return;}
  for(const {a,b,c,side} of node.list){
   const hit=side===T.BackSide?ray.intersectTriangle(c,b,a,true,tmp):ray.intersectTriangle(a,b,c,side===T.FrontSide,tmp);
   if(!hit)continue;const d=hit.distanceTo(ray.origin);if(d>=near&&d<=far&&d<best)best=d;
  }
 }
 visit(tree);return best;
}
export function ancestry(o,fn){for(let n=o;n;n=n.parent)if(fn(n.name))return true;return false;}
