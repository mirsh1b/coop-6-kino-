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
 if(t===10){assert.ok(min>.35,'near face in moving camera');}
 else {assert.equal(n,0,`clothing in central frame at ${t}: ${JSON.stringify(stats)}`);}
 assert.ok(Math.abs(q.x)<.65 && Math.abs(q.y)<.8,`ticket outside frame ${t}`);
 console.log(t,n+'/'+rayNum,min.toFixed(3),q.x.toFixed(2),q.y.toFixed(2));
}