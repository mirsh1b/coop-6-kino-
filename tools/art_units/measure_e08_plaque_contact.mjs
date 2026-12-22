// Offline calibration on the take’s actual distal finger surfaces. No renderer or acceptance.
// node tools/art_units/measure_e08_plaque_contact.mjs . emits contact/elbows and the residuals.
import fs from 'node:fs'; import path from 'node:path';let root=path.resolve(process.argv[2]||'.');const code=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8').replace("const row=j('art/units/E05.json').shots[sid],sc=","const base=j('art/catalog.json').shots[sid],row={...base,...base.performances.Nsafe_Tpre},sc=");
const H=await import('data:text/javascript;base64,'+Buffer.from(code).toString('base64')),h=await H.setup('E08.T01.K'),a=h.actors.timur,T=H.T,face=a.mesh.getObjectByName('actor07_face');
function present(t){H.perform(a,H.block(h.c,'timur',t,H.footing,H.still),{speaker:null,mouth:0},t,t,'measured','base');a.group.updateMatrixWorld(true);a.mesh.traverse(o=>{if(o.isSkinnedMesh)o.skeleton.update()});}
function find(name){const v=face.geometry.attributes,bi=face.skeleton.bones.findIndex(b=>b.name===name),out=[];for(let i=0;i<v.position.count;i++)for(let k=0;k<4;k++)if(v.skinIndex.getComponent(i,k)===bi&&v.skinWeight.getComponent(i,k)>=.42){out.push(i);break;}return out;}
const ids=find('index_03_l'),other=['thumb','middle','ring','pinky'].flatMap(n=>find(n+'_03_l'));
function skin(id){return face.localToWorld(face.getVertexPosition(id,new T.Vector3()));}
function tip(){const end=H.world(a.bones.index_03_l),prior=H.world(a.bones.index_02_l);const axis=end.clone().sub(prior).normalize();let ordered=ids.map(i=>skin(i)).sort((p,q)=>q.clone().sub(p).dot(axis));const last=ordered.slice(0,Math.max(3,Math.round(ids.length*.17)));const p=last.reduce((a,b)=>a.add(b),new T.Vector3()).multiplyScalar(1/last.length);const ymax=Math.max(...last.map(q=>-q.z));return {p:[p.x,ymax,p.y],row:[ordered.length,last.length]};}
const L=h.c.actors.get('timur').hands.l;
if(!L){console.log('no current actual left-hand track');process.exit(1);}
const EL=[-2.95,4.85,1.22],elbows=[];const S=(a,b,t)=>{let q=Math.min(1,Math.max(0,(t-a)/(b-a)));return q*q*(3-2*q);};
for(let i=0;i<76;i++){const t=45+i*.6;present(t);const v=a.group.localToWorld(new T.Vector3(.49,a.height*.58,-.16)),e=[v.x,-v.z,v.y],w=S(45.8,49.5,t)*(1-S(54,59.7,t));elbows.push([+t.toFixed(5),...e.map((q,i)=>+(q+(EL[i]-q)*w).toFixed(6))]);}h.c.actors.get('timur').elbows={l:elbows};
const out=[],res=[];let last=[-2.80,5.15,1.29];
for(let step=0;step<=20;step++){const t=50+.20*step;const goal=[-2.712+.025*Math.sin(Math.PI*step/20),5.1920,1.323+.011*Math.sin(Math.PI*step/20)];
 let wrist=[...last];const trial=[t,...wrist,1];L.keys=[trial];for(let j=0;j<20;j++){present(t);const v=tip().p;const err=goal.map((x,i)=>x-v[i]);if(Math.hypot(...err)<.00075)break;for(let i=0;i<3;i++){wrist[i]+=Math.max(-.035,Math.min(.035,err[i]*.80));trial[i+1]=wrist[i];}}
 present(t);const v=tip();out.push([+t.toFixed(5),...wrist.map(x=>+x.toFixed(6)),1]);res.push([+t.toFixed(3),v.p.map(q=>+q.toFixed(5)),Math.round(Math.hypot(...goal.map((x,i)=>x-v.p[i]))*1000),v.row]);last=wrist;
}
console.log(JSON.stringify({contact:out,elbows,targets:res}));
