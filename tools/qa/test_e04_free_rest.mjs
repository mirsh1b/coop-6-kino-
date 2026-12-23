// Actual role grants and skinned surfaces. Geometric evidence, not audiovisual acceptance.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {execFileSync} from 'node:child_process';
const root=path.resolve(process.argv[2]||'.'),before=process.argv.includes('--before');
const py=String.raw`import json,sys
from pathlib import Path
r=Path(sys.argv[1]).resolve();sys.path[:0]=[str(r),str(r/'tools/qa')]
from checkpoint_preflight import Campaign,_prefix
c=Campaign.from_disk(r);w,*_=_prefix(c,json.loads((r/'story/tests/routes/a.json').read_bytes()),'E04.S05')
out={}
for seat in ('denis','vera'):
 s=c.project('E04.S05',seat,w,{},lambda p:p)['shots'][0];v=s['visual'];out[s['id']]={'clip':v['clipUrl'],'model':v['modelUrl'],'dressing':{'model':v['dressing']['modelUrl']} if v.get('dressing') else None,'setup':v['setup'],'cast':[{'role':a['role'],'model':a['modelUrl'],'tier':a.get('uniformTier','patrol')} for a in v['cast']]}
print(json.dumps(out))`;
const rows=JSON.parse(execFileSync(process.env.PYTHON||'python3',['-c',py,root],{encoding:'utf8',env:{...process.env,PYTHONDONTWRITEBYTECODE:'1'}}));
const source=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8').replace("const row=j('art/units/E05.json').shots[sid]",'const row='+JSON.stringify(rows)+'[sid]').replace("'everyday':'trainee'","'everyday':person.tier||'patrol'");
const H=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64')),T=H.T;
const {actors,sc,scene,cam,c,present}=await H.setup('E04.S05.P02'),v=()=>new T.Vector3(),a=actors.denis,aa=v(),bb=v(),cc=v(),start=v(),hit=v(),ray=new T.Ray(),down=v().set(0,-1,0);
for(const [who,actor] of Object.entries(actors))actor.mesh.traverse(o=>{o.userData.owner=who});
const visible=o=>{for(let p=o;p;p=p.parent)if(!p.visible||(p.userData?.stageGrantOnly===true&&!c.props.has(p.name)))return false;return true};
const at=9.99;present(at);const meshes=[];scene.traverse(o=>{if(o.isMesh&&visible(o)){if(o.isSkinnedMesh){o.skeleton.update();o.computeBoundingSphere();if(o.boundingBox)o.computeBoundingBox()}meshes.push(o)}});
const rc=new T.Raycaster();rc.setFromCamera(new T.Vector2(.11*2-1,1-.89*2),cam);
const trace=rc.intersectObjects(meshes,false).slice(0,4).map(q=>{const o=q.object,weights={};if(o.isSkinnedMesh){const s=o.geometry.attributes.skinIndex,w=o.geometry.attributes.skinWeight;for(const id of [q.face.a,q.face.b,q.face.c])for(let n=0;n<4;n++){const val=w.getComponent(id,n);if(val>.001){const name=o.skeleton.bones[s.getComponent(id,n)].name;weights[name]=(weights[name]||0)+val;}}}return {owner:o.userData.owner,mesh:o.name,bone:Object.keys(weights).sort((a,b)=>weights[b]-weights[a])[0],mm:Math.round(q.distance*1000)}});
assert.equal(trace[0].owner,'denis');
if(before)assert.match(trace[0].bone,/pinky_.*_r/);else assert.doesNotMatch(trace[0].bone,/^(?:hand|thumb|index|middle|ring|pinky).*_r$/);
const legs=[],hand=[];
a.mesh.traverse(o=>{if(!o.isSkinnedMesh||!visible(o))return;const p=o.geometry.attributes.position,S=o.geometry.attributes.skinIndex,W=o.geometry.attributes.skinWeight,ii=o.geometry.index,good=[],ids=[];
 for(let i=0;i<p.count;i++){let leg=0,palm=0;for(let j=0;j<4;j++){const name=o.skeleton.bones[S.getComponent(i,j)]?.name||'',weight=W.getComponent(i,j);if(/^(thigh|calf)_[rl]$/.test(name))leg+=weight;if(/^(hand|thumb|index|middle|ring|pinky).*_r$/.test(name))palm+=weight;}good[i]=leg>.35;if(palm>.69)ids.push(i);}
 if(ids.length)hand.push({o,ids});if(o.name.includes('shoes'))return;
 const tris=[];for(let i=0;i<(ii?.count??p.count);i+=3){const q=[0,1,2].map(j=>ii?ii.getX(i+j):i+j);if(q.every(v=>good[v]))tris.push(q);}if(tris.length)legs.push({o,tris,used:[...new Set(tris.flat())]});
});
const series=[],step=.04,cell=(x,z)=>Math.floor(x/step)+','+Math.floor(z/step);
for(let f=0;f<=88;f++){const t=4+f/8;present(t);let min=Infinity,inside=0,close=0;const cells=new Map();
 for(const {o,tris,used}of legs){o.skeleton.update();const coords=new Float32Array(o.geometry.attributes.position.count*3);for(const n of used)o.getVertexPosition(n,aa).applyMatrix4(o.matrixWorld).toArray(coords,n*3);for(const [ia,ib,ic]of tris){const A=v().fromArray(coords,ia*3),B=v().fromArray(coords,ib*3),C=v().fromArray(coords,ic*3);for(let x=Math.floor(Math.min(A.x,B.x,C.x)/step);x<=Math.floor(Math.max(A.x,B.x,C.x)/step);x++)for(let z=Math.floor(Math.min(A.z,B.z,C.z)/step);z<=Math.floor(Math.max(A.z,B.z,C.z)/step);z++){const k=x+','+z;if(!cells.has(k))cells.set(k,[]);cells.get(k).push([A,B,C]);}}}
 for(const {o,ids}of hand){o.skeleton.update();for(const n of ids){o.getVertexPosition(n,aa).applyMatrix4(o.matrixWorld);const val=aa.clone(),col=cells.get(cell(val.x,val.z))||[],heights=[];if(!col.length)continue;start.set(val.x,1.35,val.z);ray.set(start,down);for(const [A,B,C]of col)if(ray.intersectTriangle(A,B,C,false,hit))heights.push(hit.y);if(!heights.length)continue;heights.sort((a,b)=>a-b);const top=heights.at(-1),bot=heights[0],sep=(val.y-top)*1000;if(sep<0&&val.y>=bot-.001)inside++;if(sep<0&&val.y<bot-.001)continue;min=Math.min(min,sep);if(sep>=-.25&&sep<=8)close++;}}
 series.push({t,min,inside,close});}
const settled=series.filter(q=>q.t>=6.28),proof={rayAt9990:trace,poses:series.length,settled:settled.length,minMm:Math.min(...settled.map(q=>q.min)),maxMm:Math.max(...settled.map(q=>q.min)),inside:series.reduce((n,q)=>n+q.inside,0),within8mm:settled.filter(q=>q.close>0).length};
const low=JSON.parse(fs.readFileSync(path.join(root,rows['E04.S05.P01'].clip))),high=JSON.parse(fs.readFileSync(path.join(root,rows['E04.S05.P02'].clip)));assert.deepEqual(low.actors,high.actors);assert.deepEqual(low.props,high.props);assert.notDeepEqual(low.camera,high.camera);
if(!before){assert.equal(proof.inside,0);assert.equal(proof.within8mm,70);assert(proof.minMm>=0&&proof.maxMm<8);}
console.log(JSON.stringify(proof));
