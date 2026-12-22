// Real saved-role projection and deformed High rig. This geometrical check is not a motion or sound viewing.
import assert from 'node:assert/strict';import fs from 'node:fs';import path from 'node:path';import {execFileSync} from 'node:child_process';
const root=path.resolve(process.argv[2]||'.');
const readInputs=String.raw`import json,sys
from pathlib import Path
r=Path(sys.argv[1]).resolve();sys.path[:0]=[str(r),str(r/'tools/qa')]
from checkpoint_preflight import Campaign,_prefix
c=Campaign.from_disk(r);rows={}
for name,inside in [('m2e09wv','vera')]:
 w,*_=_prefix(c,json.loads((r/'tools/qa/scene_recipes'/(name+'.json')).read_bytes()),'E09.S05')
 for seat in ('denis','vera'):
  s=c.project('E09.S05',seat,w,{},lambda p:p)['shots'][1];v=s['visual']
  rows[s['id']]={'inside':inside,'seat':seat,'clip':v['clipUrl'],'model':v['modelUrl'],'dressing':{'model':v['dressing']['modelUrl']},'setup':v['setup'],'cast':[{'role':a['role'],'model':a['modelUrl'],'tier':a.get('uniformTier','patrol')} for a in v['cast']]}
print(json.dumps(rows))`;
const inputs=JSON.parse(execFileSync(process.env.PYTHON||'python3',['-c',readInputs,root],{encoding:'utf8',env:{...process.env,PYTHONDONTWRITEBYTECODE:'1'}}));
let helper=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8').replace("const row=j('art/units/E05.json').shots[sid]",'const row='+JSON.stringify(inputs)+'[sid]').replace("'everyday':'trainee'","'everyday':person.tier||'patrol'");
helper=helper.replace("t,t,'measured'","t,8+t,'measured'");
const H=await import('data:text/javascript;base64,'+Buffer.from(helper).toString('base64')),T=H.T;
const unit=v=>v.clone().normalize(),DEGREES=180/Math.PI;
for (const id of Object.keys(inputs)) {
 const h=await H.setup(id),a=h.actors.denis;
const out=[];let maxCross=-Infinity,minNpcR=Infinity;
const light=h.sc.getObjectByName('p09_exit_lamp');const mesh=[];light.traverse(o=>{if(o.isMesh){const p=o.geometry.attributes.position,ii=o.geometry.index;const verts=[];for(let i=0;i<p.count;i++)verts.push(new T.Vector3().fromBufferAttribute(p,i));mesh.push([o,verts,ii]);}});
for(let i=0;i<=80;i++){
 const t=i/8;h.present(t);a.mesh.updateMatrixWorld(true);const w=n=>H.world(a.bones[n]),A=w('upperarm_l'),E=w('lowerarm_l'),W=w('hand_l'),K=w('middle_01_l'),pa=W.clone().lerp(K,.68),axis=new T.Line3(light.localToWorld(H.B(0,-.082,.10)),light.localToWorld(H.B(0,.077,.10))),dline=p=>axis.closestPointToPoint(p,true,new T.Vector3()).distanceTo(p);
 const fingers={};for(const k of ['thumb','index','middle','ring','pinky'])fingers[k]=dline(w(k+'_03_l'));
 const near=Math.min(...['index','middle','ring','pinky'].map(k=>fingers[k]));const p=light.localToWorld(H.B(0,.002,.105)),center=light.localToWorld(H.B(0,0,0));let crossX=-Infinity;
 for(const [o,local,ii]of mesh){const g=local.map(p=>p.clone().applyMatrix4(o.matrixWorld));for(let j=0;j<(ii?.count??g.length);j+=3){const tr=[0,1,2].map(k=>g[ii?ii.getX(j+k):j+k]);if(tr.every(v=>v.z>1.23)||tr.every(v=>v.z<1.23))continue;for(let k=0;k<3;k++){const a=tr[k],b=tr[(k+1)%3];if((a.z-1.23)*(b.z-1.23)>0||Math.abs(b.z-a.z)<1e-8)continue;const q=a.clone().lerp(b,(1.23-a.z)/(b.z-a.z));if(q.y>.91&&q.y<2.74)crossX=Math.max(crossX,q.x);}}}
 maxCross=Math.max(maxCross,crossX);const nearest=[];for(const [n,b]of Object.entries(h.actors)){if(n==='denis'||!b.group.visible)continue;for(const k of ['head','spine_02','spine_03'])nearest.push([center.distanceTo(H.world(b.bones[k])),n,k]);}nearest.sort((x,y)=>x[0]-y[0]);minNpcR=Math.min(minNpcR,nearest[0]?.[0]??10);
 out.push({t,wrist:Math.round(unit(W.clone().sub(E)).angleTo(unit(K.clone().sub(W)))*DEGREES*10)/10,elbow:Math.round(unit(A.clone().sub(E)).angleTo(unit(W.clone().sub(E)))*DEGREES*10)/10,palmToHandle:pa.distanceTo(p),thumbDist:fingers.thumb,nearFinger:near,closestNpc:nearest[0],crossX:Number.isFinite(crossX)?crossX:null});
}
 const mid=out.filter(k=>k.t>=1.875&&k.t<=8),max=k=>Math.max(...mid.map(row=>row[k])),min=k=>Math.min(...mid.map(row=>row[k]));
 assert.equal(out.length,81);
 assert.equal(!!light,true);
 assert(max('wrist')<70,'wrist compressed: '+id+' '+max('wrist'));
 assert(min('elbow')>45,'elbow folded: '+id+' '+min('elbow'));
 assert(max('palmToHandle')<.035,'lamp floats away from palm: '+id);
 assert(maxCross>3.0 && maxCross<3.19,'lamp hits solid eastern jamb: '+id+' '+maxCross);
 console.log(id,JSON.stringify({samples:out.length,centralWristMax:max('wrist'),centralElbowMin:min('elbow'),centralPalmToHandleMaxMeters:max('palmToHandle'),maxApertureCrossX:maxCross}));
}
