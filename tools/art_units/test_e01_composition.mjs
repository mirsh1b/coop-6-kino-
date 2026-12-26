// Real opening geometry, exact shipped pose solver and camera evaluated at 30Hz.
// This is an optics/continuity regression, not a rendered or artistic AV acceptance.
import assert from 'node:assert/strict';
import fs from 'node:fs'; import path from 'node:path';
const root=path.resolve(process.argv[2]||'.');
const src=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8')
 .replace('perform,dressVisible,B};','perform,dressVisible,B,motion,cameraFor,sheetFrame};')
 .replace('dressVisible,B,attachDressing}','dressVisible,B,motion,cameraFor,sheetFrame,attachDressing}')+'\nexport {model};';
const {T,model,actorFrom,perform,motion,cameraFor,sheetFrame,attachDressing,dressVisible}=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'));
const sc=(await model('assets/visual/set01.glb')).clone(true),actors={},scene=new T.Scene();scene.add(sc);attachDressing(sc,await model('assets/visual/p52_station_room_shell.glb'));
for(const [r,f] of [['denis','actor01'],['vera','actor02']]){const a=actorFrom(await model(`assets/visual/${f}.glb`),r,new T.Texture());dressVisible(a,'trainee');scene.add(a.group);actors[r]=a;}
const cam=new T.PerspectiveCamera(42,16/9,.045,110),ray=new T.Raycaster(),w={actors,scenery:sc},v=()=>new T.Vector3(),world=n=>n.getWorldPosition(v());
const projection=x=>x.clone().project(cam),face=a=>world(a.bones.head).add(v().set(0,.14,0));
function setCamera(id,setup,seat,t,st,duration){
 cameraFor(cam,w,{set:'office',setup,role:seat,variant:'base',shotId:'E01.S01.'+id,shotDurationMs:duration*1000},t,st);cam.updateMatrixWorld(true);
}
function pose(setup,t,st){for(const [r,a] of Object.entries(actors))perform(a,motion(r,'office',setup,t,st,'base'),{},t,st,setup,'base');scene.updateMatrixWorld(true);}
function clear(p){const d=p.clone().sub(cam.position);ray.set(cam.position,d.clone().normalize());ray.near=cam.near;ray.far=d.length()-.045;return !ray.intersectObjects([sc],true).some(x=>{for(let q=x.object;q;q=q.parent)if(!q.visible)return false;return true;});}
function screen(p){const eye=p.clone().applyMatrix4(cam.matrixWorldInverse);if(eye.z>=-cam.near)return false;const a=projection(p);return Math.abs(a.x)<=1&&Math.abs(a.y)<=1&&a.z>=-1&&a.z<=1;}
function corners(st){const f=sheetFrame(st);return [-1,1].flatMap(x=>[-1,1].map(y=>f.origin.clone().addScaledVector(f.u,x*.1075).addScaledVector(f.v,y*.142)));}
const witness={};function checkFace(a,label){const q=projection(face(a));assert(Math.abs(q.x)<.72&&q.y>.16&&q.y<.76,`${label} face off thirds/working area: ${q.toArray()}`);assert(clear(face(a)),`${label} obscured by set`);return q;}
function skinFrame(a,label){let count=0,minY=Infinity,maxY=-Infinity;a.mesh.traverseVisible(mesh=>{if(!mesh.isSkinnedMesh||!/(?:face|hair|eyebrow)/i.test(mesh.name))return;for(let i=0;i<mesh.geometry.attributes.position.count;i+=5){const p=mesh.getVertexPosition(i,v()).applyMatrix4(mesh.matrixWorld);if(p.y<world(a.bones.head).y-.035)continue;const q=projection(p);count++;if(/face/i.test(mesh.name)){minY=Math.min(minY,q.y);maxY=Math.max(maxY,q.y);}assert(Math.abs(q.x)<.88&&q.y<.93&&q.y>-.95&&q.z>-1&&q.z<1,`${label} face/hair clipped: ${mesh.name} ${q.toArray()}`);}});assert(count>20,`${label} missing face/hair geometry`);return {count,span:maxY-minY};}
function run(id,setup,seat,start,dur){let samples=0,skin=0,sheet=0,last=null,minSpan=Infinity,maxSpan=-Infinity,maxStep=0,maxTurn=0,ext={minX:1e9,maxX:-1e9,minY:1e9,maxY:-1e9};
 for(let j=0;j<=Math.ceil(30*dur);j++){
  const t=Math.min(dur,j/30),st=start+t;pose(setup,t,st);setCamera(id,setup,seat,t,st,dur);samples++;
  if(last){maxStep=Math.max(maxStep,last.p.distanceTo(cam.position));maxTurn=Math.max(maxTurn,last.q.angleTo(cam.quaternion));}last={p:cam.position.clone(),q:cam.quaternion.clone()};
  const cast=id==='P01'?Object.values(actors):[actors[seat]];
  for(const a of cast){const q=checkFace(a,`${id} ${seat} ${t.toFixed(2)} ${a.role}`);ext.minX=Math.min(ext.minX,q.x);ext.maxX=Math.max(ext.maxX,q.x);ext.minY=Math.min(ext.minY,q.y);ext.maxY=Math.max(ext.maxY,q.y);if(j%6===0){const {count,span}=skinFrame(a,`${id} ${seat} ${t.toFixed(2)} ${a.role}`);skin+=count;minSpan=Math.min(minSpan,span);maxSpan=Math.max(maxSpan,span);if(id==='P04'&&st>=21.1)assert(span>.55,'Denis late performance is too distant');}}
  if(id==='P01'){
   assert(projection(face(actors.denis)).x<-.10&&projection(face(actors.vera)).x>.10,'shared office axes must remain readable');
   const before=last;setCamera(id,setup,'vera',t,st,dur);assert(before.p.distanceTo(cam.position)<1e-10&&before.q.angleTo(cam.quaternion)<1e-7,'same common office lens for both seats');
  }else if(id==='P03'){
   assert(projection(face(actors.vera)).x>.12,'Vera needs left look-room toward Denis');
   // The other actor and four actual paper corners are outside this camera;
   // no dependence on hiding a texture after the fact. Check full radio motion.
   assert(!screen(face(actors.denis))&&corners(st).every(p=>!screen(p)),'Vera sees a Denis-only record');sheet+=4;
   if(actors.vera.radio.visible)assert(screen(world(actors.vera.radio)),'working radio has left the frame');
  }else if(id==='P04'){
   assert(projection(face(actors.denis)).x<-.12,'Denis needs right look-room toward Vera');
   const centre=sheetFrame(st).origin,hand=world(actors.denis.bones.hand_l);
   // Early beat shows the whole held prop; the final dialogue reaction may
   // crop its lower edge, but the significant upper part stays in frame.
   assert(screen(centre),'reaction cut entirely loses authorized page');
   if(st<=18.05){assert(screen(hand),'early reaction loses holding wrist');assert(corners(st).every(screen),'early reaction crops page');sheet+=4;}
   else{assert(corners(st).some(screen),'reaction loses every document corner');}
  }
 }
 if(id==='P03')assert(minSpan>.46,'Vera reaction was widened into an impersonal shot');
 if(id==='P04')assert(minSpan>.40&&maxSpan>.57,'reaction never resolves into a readable close-up');
 assert(maxStep<.025&&maxTurn<.025,`${id} camera jump ${maxStep}m ${maxTurn}rad`);
 witness[`${id}-${start}`]={samples,skin,sheet,ext,maxStep,maxTurn,minSpan,maxSpan};
}
run('P01','printer','denis',0,6.6);run('P03','radio','vera',6.6,8.9);run('P03','radio','vera',15.5,8.5);run('P04','partner','denis',15.5,8.5);
// Role Vera's shot is authored twice with different local clocks. The seam at
// 15.5 seconds may not cause a camera snap when Denis cuts to his reaction.
pose('radio',8.9,15.5);setCamera('P03','radio','vera',8.9,15.5,8.9);const seam={p:cam.position.clone(),q:cam.quaternion.clone(),fov:cam.fov};
pose('radio',0,15.5);setCamera('P03','radio','vera',0,15.5,8.5);assert(seam.p.distanceTo(cam.position)<1e-10&&seam.q.angleTo(cam.quaternion)<1e-7&&seam.fov===cam.fov);
console.log(JSON.stringify(witness,null,2));
