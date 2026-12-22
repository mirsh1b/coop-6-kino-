// Real saved-role projection and deformed High rig. This geometrical check is not a motion or sound viewing.
import assert from 'node:assert/strict';import fs from 'node:fs';import path from 'node:path';import {execFileSync} from 'node:child_process';
const root=path.resolve(process.argv[2]||'.'),compare=process.argv.includes('--measure-only'),output=process.argv[3]&&!process.argv[3].startsWith('--')?process.argv[3]:null;
const readInputs=String.raw`import json,sys
from pathlib import Path
r=Path(sys.argv[1]).resolve();sys.path[:0]=[str(r),str(r/'tools/qa')]
from checkpoint_preflight import Campaign,_prefix
c=Campaign.from_disk(r);rows={}
for name,inside in [('m2e09wd','denis'),('m2e09wv','vera')]:
 w,*_=_prefix(c,json.loads((r/'tools/qa/scene_recipes'/(name+'.json')).read_bytes()),'E09.S05')
 for seat in ('denis','vera'):
  s=c.project('E09.S05',seat,w,{},lambda p:p)['shots'][0];v=s['visual']
  rows[s['id']]={'inside':inside,'seat':seat,'clip':v['clipUrl'],'model':v['modelUrl'],'dressing':{'model':v['dressing']['modelUrl']},'setup':v['setup'],'cast':[{'role':a['role'],'model':a['modelUrl'],'tier':a.get('uniformTier','patrol')} for a in v['cast']]}
print(json.dumps(rows))`;
const inputs=JSON.parse(execFileSync(process.env.PYTHON||'python3',['-c',readInputs,root],{encoding:'utf8',env:{...process.env,PYTHONDONTWRITEBYTECODE:'1'}}));
let helper=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8').replace("const row=j('art/units/E05.json').shots[sid]",'const row='+JSON.stringify(inputs)+'[sid]').replace("'everyday':'trainee'","'everyday':person.tier||'patrol'");
const H=await import('data:text/javascript;base64,'+Buffer.from(helper).toString('base64')),T=H.T;
// Posed vertices are immutable between these rays. Caching changes only the CPU inspector's repeated reads.
function cachePose(actor){actor.mesh.traverse(o=>{if(!o.isSkinnedMesh||!o.visible)return;o.skeleton.update();o.userData.r10CpuSkin??=o.getVertexPosition.bind(o);o.getVertexPosition=o.userData.r10CpuSkin;const n=o.geometry.attributes.position.count;o.userData.r10CpuXYZ??=new Float64Array(3*n);const p=new T.Vector3(),a=o.userData.r10CpuXYZ;for(let i=0;i<n;i++)o.getVertexPosition(i,p).toArray(a,3*i);o.getVertexPosition=(i,target)=>target.fromArray(a,i*3);o.computeBoundingSphere();if(o.boundingBox)o.computeBoundingBox();});}
const result={};
for(const [id,row] of Object.entries(inputs)){
 const h=await H.setup(id),own=h.actors[row.seat],outside=row.inside!==row.seat;const primary=h.actors[row.seat];
 const marks={ownFace:()=>[H.world(primary.bones.head).add(H.B(0,0,.095)),primary.group],leftPalm:()=>[H.palm(own,'l'),own.group],rightPalm:()=>[H.palm(own,'r'),own.group]};const rows=[];
 for(let i=0;i<9;i++){
  const t=(i+1)*.8;h.present(t);for(const a of Object.values(h.actors))cachePose(a);
  const x={t:+t.toFixed(2),nearestHead:Math.min(...Object.values(h.actors).map(a=>H.world(a.bones.head).distanceTo(h.cam.position)))};
  for(const [k,f]of Object.entries(marks)){const [v,holder]=f(),project=v.clone().project(h.cam),inside=project.z>0&&project.z<1&&Math.abs(project.x)<.94&&Math.abs(project.y)<.94;x[k]=inside?(h.hit(v,holder,true)||'visible'):'outside';}rows.push(x);
 }
 const tally=k=>rows.filter(r=>r[k]==='visible').length;const early=rows.filter(r=>r.t<=3.2);const values={seat:row.seat,inside:row.inside,outside,rows,clearOwnFace:tally('ownFace'),clearLeft:tally('leftPalm'),clearRight:tally('rightPalm'),earlyBothFaceAndAnyPalm:early.filter(q=>q.ownFace==='visible'&&(q.leftPalm==='visible'||q.rightPalm==='visible')).length,minHeadDistance:Math.min(...rows.map(q=>q.nearestHead))};result[id]=values;
 if(!compare){assert.ok(values.clearOwnFace>=8,id+' has no sustained own-subject head reading');assert.ok(values.earlyBothFaceAndAnyPalm>=3,id+' crops away the face and working hand together');assert.ok(values.minHeadDistance>.65,id+' camera approaches an actor head too closely');}
 console.log(id,JSON.stringify({...values,rows:undefined}));
}
assert.deepEqual(Object.keys(result).sort(),[1,2,3,4].map(n=>'E09.S05.P0'+n));
if(output)fs.writeFileSync(output,JSON.stringify(result,null,2)+'\n');
