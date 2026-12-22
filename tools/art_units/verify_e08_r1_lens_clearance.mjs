/** Sweep both actual R1 cuts against deformed actors and visible scenery. Each
 * reported 0.21 is a lower bound (the search stops beyond that distance).
 * An eye closer than 0.19 m is rejected, well outside the 45 mm near plane.
 * Command: E08_LENS_HZ=40 node tools/art_units/verify_e08_r1_lens_clearance.mjs
 */
import {T,read,readClip,frameCamera,applyProps,block,curve,footing,still,actorFrom,perform,B,decode}
 from '../../tests/client/authoring/posed_court.mjs';
import {attachDressing} from '../../assets/visual/stage.mjs';
const catalog=JSON.parse(read('art/units/E08.json')).shots,d=catalog['E08.S06.P07'];
const clip=id=>readClip(JSON.parse(read('assets/visual/clips/e08_'+id+'.json')),curve);
const cuts=[clip('exit_wrap_r1p07'),clip('exit_wrap_r1p08')],cam=new T.PerspectiveCamera(32,16/9,.045,110);
const sc=new T.Scene(),s=await decode(d.model);attachDressing(s,await decode('assets/visual/e08_threshold_r1.glb'));s.traverse(o=>{if(o.userData?.stageGrantOnly===true)o.visible=false});sc.add(s);const w={scenery:s,actors:{},n:{}};
for(const e of d.cast){let a=actorFrom(await decode(e.model),e.role,new T.Texture());w.actors[e.role]=a;let kit=cuts[0].actors.get(e.role)?.costume||'patrol';for(const [k,meshes]of Object.entries(a.uniforms))for(const m of meshes)m.visible=k===kit;for(const m of a.carrier)m.visible=kit==='patrol';sc.add(a.group);}
const tri=new T.Triangle(),closest=new T.Vector3(),limit=.21,metrics=[{d:limit},{d:limit}],near=[];
function check(o,eyes,t){
 if(!o.isMesh||o.material?.transparent&&o.material.opacity<.65)return;
 const ps=o.geometry.attributes.position,idx=o.geometry.index;
 if(o.isSkinnedMesh){o.skeleton.update();o.computeBoundingBox();}else if(!o.geometry.boundingBox)o.geometry.computeBoundingBox();
 const box=(o.isSkinnedMesh?o.boundingBox:o.geometry.boundingBox).clone().applyMatrix4(o.matrixWorld);
 const active=eyes.map((e,i)=>box.distanceToPoint(e)<=limit?i:-1).filter(k=>k>=0);
 if(!active.length)return;
 const pts=Array.from({length:ps.count},(_,i)=>o.localToWorld(o.getVertexPosition(i,new T.Vector3())));
 for(let i=0;i<(idx?idx.count:ps.count);i+=3){
  const [a,b,c]=[i,i+1,i+2].map(n=>pts[idx?idx.getX(n):n]);
  for(const k of active){
   const e=eyes[k],r=Math.min(limit,metrics[k].d);
   if([a,b,c].every(v=>v.x<e.x-r)||[a,b,c].every(v=>v.x>e.x+r)||[a,b,c].every(v=>v.y<e.y-r)||[a,b,c].every(v=>v.y>e.y+r)||[a,b,c].every(v=>v.z<e.z-r)||[a,b,c].every(v=>v.z>e.z+r))continue;
   tri.set(a,b,c).closestPointToPoint(e,closest);const dist=closest.distanceTo(e);if(dist<metrics[k].d){metrics[k]={d:dist,t,id:o.name};if(dist<.055)near.push({seat:k,t,dist,id:o.name});}
  }
 }
}
const ticks=Number(process.env.E08_LENS_HZ||20);
if(!Number.isInteger(ticks)||ticks<10||ticks>60)throw Error('Use 10–60 camera samples per second');
for(let n=0;n<=ticks*10;n++){
 const t=n/ticks;for(const [role,a]of Object.entries(w.actors)){perform(a,block(cuts[0],role,t,footing,still),{},t,20+t,'measured',null);a.group.updateMatrixWorld(true);}
 applyProps(w,cuts[0],t,T,B);sc.updateMatrixWorld(true);const eyes=cuts.map(c=>{frameCamera(cam,c,t,T,B);cam.updateMatrixWorld();return cam.position.clone()});sc.traverseVisible(o=>check(o,eyes,t));
}
console.log(JSON.stringify({poses:ticks*10+1,views:cuts.length,clearanceTestRadiusM:limit,minCappedM:metrics,near}));
if(metrics.some(m=>m.d<.19))throw Error('Returning lens approaches a visible actor or scenery');
