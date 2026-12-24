import fs from 'node:fs'; import path from 'node:path';let root=path.resolve(process.argv[2]||'.');const source=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8').replace("const row=j('art/units/E05.json').shots[sid],sc=","const row=j('art/units/E02.json').shots[sid],sc=");const H=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64')),h=await H.setup('E02.S04.P01'),{T}=H;


// Real deformed costumes in the private Denis shot. Nine central rays, one
// transitional mark, and the complete follow on the raised ticket.
import assert from 'node:assert/strict';
const sourceTrack=JSON.parse(fs.readFileSync(path.join(root,'tests/client/authoring/e02_s04_cameras.json'))).tracks['E02.S04.P01'].camera;
assert.deepEqual(sourceTrack,h.raw.camera);
const cast=new T.Raycaster(),uv=new T.Vector2(),rayNum=9;let v=h.actors.vera;
const visible=o=>{for(let x=o;x;x=x.parent)if(!x.visible)return false;return true};
let groups=[];for(const [role,a]of Object.entries(h.actors)){let ms=[];a.mesh.traverse(o=>{if(o.isSkinnedMesh&&visible(o))ms.push(o)});groups.push([role,ms]);}
for(const t of [9.25,10,10.8,11.3,11.8,12.4,12.86,14.2,16.2,18]){
 h.present(t);let n=0, stats={},min=10;for(const [role,ms] of groups)for(const o of ms){o.skeleton.update();o.computeBoundingSphere();if(o.boundingBox)o.computeBoundingBox();}
 for(const x of [-.25,0,.25])for(const y of [-.18,0,.18]){
  cast.setFromCamera(uv.set(x,y),h.cam);cast.near=.04;cast.far=.60;const hits=[];for(const [role,ms]of groups)for(const k of cast.intersectObjects(ms,false))hits.push([k.distance,role,k.object.name]);hits.sort((a,b)=>a[0]-b[0]);if(hits.length){n++;const [d,r,name]=hits[0];stats[r]=(stats[r]||0)+1;min=Math.min(min,d);}
 }
 const o=h.obj('room_stub'),p=new T.Box3().setFromObject(o).getCenter(new T.Vector3()),q=p.clone().project(h.cam);
 if(t===9.25){assert.ok(n<=1,'foreground obscures fallen ticket');}
 else if(t===10){assert.ok(min>.25,'near face in moving camera');}
 else {assert.equal(n,0,`clothing in central frame at ${t}: ${JSON.stringify(stats)}`);}
 assert.ok(Math.abs(q.x)<.65 && Math.abs(q.y)<.8,`ticket outside frame ${t}`);
 console.log(t,n+'/'+rayNum,min.toFixed(3),q.x.toFixed(2),q.y.toFixed(2));
}
// Trace the actual print surface through opaque set geometry as well as deformed actors.
const v3=()=>new T.Vector3(),vis=o=>{for(let q=o;q;q=q.parent)if(!q.visible||(q.userData?.stageGrantOnly===true&&!h.c.props.has(q.name)))return false;return true};
function trace(from,to,ignore){const ray=to.clone().sub(from),len=ray.length();cast.set(from,ray.normalize());cast.near=.04;cast.far=len-.008;for(const hit of cast.intersectObjects([h.sc,...Object.values(h.actors).map(a=>a.mesh)],true)){if(!vis(hit.object))continue;let skip=false,pname='';for(let p=hit.object;p;p=p.parent){if(p===ignore)skip=true;if(h.c.props.has(p.name))pname=p.name;}if(skip)continue;const m=Array.isArray(hit.object.material)?hit.object.material[hit.face.materialIndex]:hit.object.material;if(!m?.transparent||m.opacity>=.65)return[pname||hit.object.name,hit.distance.toFixed(2)];}return['clear'];}
const paperMin=new Map([[7.6,4],[7.91,4],[8.2,4],[8.7,5],[9.25,5],[11.3,5],[11.8,3],[12.6,5],[14.4,5],[16.2,5]]);
for(const [t,minVisible] of paperMin){
 h.present(t);for(const a of Object.values(h.actors))a.mesh.traverse(o=>{if(o.isSkinnedMesh&&vis(o)){o.skeleton.update();o.computeBoundingSphere();if(o.boundingBox)o.computeBoundingBox();}});
 const ref=h.obj('room_stub'),targets=[];let paper;ref.traverse(o=>{if(o.isMesh&&(!paper||o.geometry.attributes.position.count>paper.geometry.attributes.position.count))paper=o;});paper.geometry.computeBoundingBox();const b=paper.geometry.boundingBox;
 const cen=b.getCenter(v3()),axes=['x','y','z'].sort((a,c)=>(b.max[c]-b.min[c])-(b.max[a]-b.min[a]));for(const u of [.15,.5,.85])for(const v of [.25,.75]){const pt=cen.clone();pt[axes[0]]=b.min[axes[0]]+(b.max[axes[0]]-b.min[axes[0]])*u;pt[axes[1]]=b.min[axes[1]]+(b.max[axes[1]]-b.min[axes[1]])*v;targets.push(paper.localToWorld(pt));}
 const results={};for(const pos of targets){const rr=trace(h.cam.position,pos,ref).join(':');results[rr]=(results[rr]||0)+1;}
 assert.ok((results.clear||0)>=minVisible,'paper occluded at '+t+': '+JSON.stringify(results));
 console.log('paper',t,results.clear+'/6');}
