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
helper=helper.replace('perform,dressVisible,B};','perform,dressVisible,B,bindThresholdCushion};').replace('perform,dressVisible,B,attachDressing}=','perform,dressVisible,B,attachDressing,bindThresholdCushion}=');
const H=await import('data:text/javascript;base64,'+Buffer.from(helper).toString('base64')),T=H.T;
// Posed vertices are immutable between these rays. Caching changes only the CPU inspector's repeated reads.
function cachePose(actor){actor.mesh.traverse(o=>{if(!o.isSkinnedMesh||!o.visible)return;o.skeleton.update();o.userData.r10CpuSkin??=o.getVertexPosition.bind(o);o.getVertexPosition=o.userData.r10CpuSkin;const n=o.geometry.attributes.position.count;o.userData.r10CpuXYZ??=new Float64Array(3*n);const p=new T.Vector3(),a=o.userData.r10CpuXYZ;for(let i=0;i<n;i++)o.getVertexPosition(i,p).toArray(a,3*i);o.getVertexPosition=(i,target)=>target.fromArray(a,i*3);o.computeBoundingSphere();if(o.boundingBox)o.computeBoundingBox();});}
let cases=0,all=[];
for (const [id,row] of Object.entries(inputs)){
 const h=await H.setup(id),a=h.actors.adultb;assert(a);H.bindThresholdCushion(h.sc,a,'E09.S04.P01');assert.equal(a.thresholdCushion,undefined,'never apply to a neighbouring scene');H.bindThresholdCushion(h.sc,a,id);assert(a.thresholdCushion);const seat=a.thresholdCushion;
 for(const t of [.1,1.6,2.4,4.8,7.8]){
  h.present(t); a.mesh.updateMatrixWorld(true);
  const pos=n=>H.world(a.bones[n]),zz=n=>pos(n).y;
  let minPelv=Infinity,minThigh=Infinity,spineBelow=0,contact=0;
  a.mesh.traverse(o=>{if(!o.isSkinnedMesh||!o.visible||!o.name.includes('casualsuit'))return;o.skeleton.update();const P=o.geometry.attributes.position,S=o.geometry.attributes.skinIndex,W=o.geometry.attributes.skinWeight;
   for(let i=0;i<P.count;i++){const wp=o.localToWorld(o.getVertexPosition(i,new T.Vector3()));const x=wp.x,y=-wp.z,z=wp.y;
    if(x<4.388||x>4.87||y< -3.218||y> -2.782)continue;let idx=0,wt=0;for(let j=0;j<4;j++){const v=W.getComponent(i,j);if(v>wt){idx=S.getComponent(i,j);wt=v;}}const n=o.skeleton.bones[idx].name;if(n==='pelvis')minPelv=Math.min(minPelv,z);if(n.startsWith('thigh_'))minThigh=Math.min(minThigh,z);if(n.startsWith('spine_')&&z<=seat.top)spineBelow++;if((n==='pelvis'||n.startsWith('thigh_'))&&Math.abs(z-seat.top)<.012)contact++;}
  });
  const q={id,t,cushion:seat.top,pelvis:zz('pelvis'),minPelv,minThigh,spineBelow,contact,footL:zz('foot_l'),footR:zz('foot_r'),kneeL:pos('calf_l').x,kneeR:pos('calf_r').x};all.push(q);
  assert(q.pelvis>=seat.top+.116&&q.pelvis<=seat.top+.132,'hip sits at wrong height');
  assert(q.minPelv>=seat.top-.002&&q.spineBelow===0,'cloth of torso or pelvis inside seat');
  assert(q.minThigh>=seat.top-.018&&q.contact>0,'no soft support or a penetrated cushion');
  assert(q.kneeL<4.38&&q.kneeR<4.38,'knees must be ahead of the front edge');
  assert(Math.abs(q.footL-.074)<.006&&Math.abs(q.footR-.074)<.006,'ankles no longer on authored floor');
  cases++;
 }}
console.log(JSON.stringify({cases,pelvisRange:[Math.min(...all.map(x=>x.pelvis)),Math.max(...all.map(x=>x.pelvis))],minPelvisGarment:Math.min(...all.map(x=>x.minPelv)),minimumThighGarment:Math.min(...all.map(x=>x.minThigh)),minimumContactVertices:Math.min(...all.map(x=>x.contact)),spineInside:all.reduce((a,x)=>a+x.spineBelow,0)},null,2));
