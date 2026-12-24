import fs from 'node:fs'; import path from 'node:path'; import assert from 'node:assert/strict';
const root=path.resolve(process.argv[2]||'.');const source=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8').replace("j('art/units/E05.json').shots[sid]", "j('art/units/'+sid.slice(0,3)+'.json').shots[sid]").replace('const raw=j(row.clip);','const raw=j(row.clip || Object.values(row.performances)[0].clip);');
const {setup,T,B,world,bl}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64')); const V=new T.Vector3(), a=new T.Vector3(), ray=new T.Raycaster();


const cases=[['E04.S05.P01',.43],['E04.S05.P02',.90]];
for(const [id,minimum] of cases){
const h=await setup(id);let count=0,cos=1,center=0,headClearance=Infinity;
for(let i=78;i<=94;i++){
const t=i/10;h.present(t);h.scene.updateMatrixWorld(true);
const target=h.pt('e04_cab_ticket'),normal=new T.Vector3(0,1,0).transformDirection(h.obj('e04_cab_ticket').matrixWorld),head=Object.values(h.actors).map(ac=>world(ac.bones.head).distanceTo(h.cam.position));
const incidence=normal.dot(h.cam.position.clone().sub(target).normalize()),uv=target.clone().project(h.cam);
assert.ok(uv.z>-1&&uv.z<1,id+' shared sheet exits depth range');
cos=Math.min(cos,incidence);center=Math.max(center,Math.abs(uv.x),Math.abs(uv.y));headClearance=Math.min(headClearance,...head);count++;
}
assert.ok(cos>minimum,id+' shared diagram viewed edge-on '+cos);
assert.ok(center<.30,id+' sheet off centre');
assert.ok(headClearance>.30,id+' camera crossed a seated head');
console.log(JSON.stringify({id,poses:count,minimumFaceIncidence:cos,centerMaximum:center,minimumHeadM:headClearance}));
}
