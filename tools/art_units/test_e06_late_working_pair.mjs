/** Actual eye meshes and parcel in the off-axis Vera role; motivated end mark.
 * No GL context: structural regression, not a screening. */
import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';
const root=path.resolve(process.argv[2]||'.'),src=fs.readFileSync(root+'/tools/art_units/e05_transfer_metric_helpers.mjs','utf8').replace("j('art/units/E05.json')","j('art/units/E06.json')").replace('const raw=j(row.clip);',"const raw=globalThis.__proposal?JSON.parse(globalThis.__proposal):j(row.performances.R2.clip);").replace("'everyday':'trainee'","'everyday':(['denis','vera'].includes(person.role)?'patrol':'trainee')");
const {setup,T,world,round}=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'));

if(process.argv[3])globalThis.__proposal=fs.readFileSync(process.argv[3],'utf8');
const h=await setup('E06.S02.P04'),rows=[];
function eyes(a){const n=[];a.mesh.traverse(m=>{if(m.isMesh&&/eyes$/.test(m.name))n.push(m);});assert.equal(n.length,1);const ob=n[0],arr=[];for(let i=0;i<ob.geometry.attributes.position.count;i++){const p=new T.Vector3();ob.getVertexPosition(i,p);arr.push(p.applyMatrix4(ob.matrixWorld));}const b=new T.Box3().setFromPoints(arr);return b.getCenter(new T.Vector3());}
for(let n=0;n<=12;n++){const t=15.5+n/8;h.present(t);
 for(const a of Object.values(h.actors))a.mesh.traverse(m=>{if(m.isSkinnedMesh){m.computeBoundingSphere();m.computeBoundingBox();}});
 const r={t};for(const [role,id]of [['older','wool_bundle_a'],['archivist','wool_bundle_b'],['asya','wool_bundle_c']]){let actor=h.actors[role],e=eyes(actor),p=h.pt(id);let eu=e.clone().project(h.cam),pu=p.clone().project(h.cam);
 r[role]={eye:[round(eu.x),round(eu.y)],prop:[round(pu.x),round(pu.y)],eyeHit:h.hit(e,actor.mesh,true)||'',propHit:h.hit(p,h.obj(id),true)||''};}rows.push(r);
}

// Exact projected authored eyes and working parcel. Near-field rays on their
// own cannot detect a perfectly unobscured camera aimed at the floor.
for(const v of rows){
 for(const a of ['older','archivist']){
  const point=v[a].eye;assert(point.every(x=>Math.abs(x)<.80),'eyes outside the safe picture at '+v.t+':'+a);
  assert(!v[a].eyeHit,'another person or scenery masks face at '+v.t+':'+a);
 }
 assert(v.older.prop.every(x=>Math.abs(x)<.80)&&!v.older.propHit,'working prop is unreadable at '+v.t);
}
console.log('13/13 paired eye and hero prop samples inside safe frame, no intervening hero-prop or face geometry');
