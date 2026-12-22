// Measure actual deformed fingertip to cap-triangle distance on the moving official;
// nearest surface is not, by itself, proof that opposing pads bear its weight.
import fs from 'node:fs';import path from 'node:path';const root=path.resolve(process.argv[2]||'.');let src=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8').replace("j('art/units/E05.json').shots[sid]","j('art/units/E10.json').shots[sid]").replace("?'everyday':'trainee'","?'everyday':'elite'").replace("t,t,'measured','base'","t,t+13,'measured','base'");
const {T,setup}=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64')),h=await setup('E10.S03.P06'),a=h.actors.major,cap=h.obj('call_officer_cap'),v=()=>new T.Vector3(),w=n=>n.getWorldPosition(v());let parts={},fingers={};
a.mesh.traverseVisible(m=>{if(!m.isSkinnedMesh)return;let at=m.geometry.attributes;for(let i=0;i<at.position.count;i++){let max=0,k='';for(let j=0;j<4;j++){let wt=at.skinWeight.getComponent(i,j);if(wt>max){max=wt;k=m.skeleton.bones[at.skinIndex.getComponent(i,j)].name;}}
if(max>.68&&/^(thumb_03|index_03|middle_03|hand)_r$/.test(k))(fingers[k]??=[]).push([m,i]);}});
h.present(5);h.scene.updateMatrixWorld(true);const I=new T.Matrix4().copy(cap.matrixWorld).invert(),tris=[],indices=new Map(),cell=.028,rad=.032;let min=v().setScalar(1e9),max=v().setScalar(-1e9);
const gridKey=(a,b,c)=>a+','+b+','+c;
cap.traverse(m=>{if(!m.isMesh)return;let pos=m.geometry.attributes.position,idx=m.geometry.index,pts=[];
 for(let i=0;i<pos.count;i++)pts.push(v().fromBufferAttribute(pos,i).applyMatrix4(m.matrixWorld).applyMatrix4(I));for(let i=0,n=idx?.count||pos.count;i+2<n;i+=3){let [a,b,c]=[0,1,2].map(j=>pts[idx?idx.getX(i+j):i+j]);
 let t=new T.Triangle(a,b,c);if(t.getArea()<1e-10)continue;const id=tris.length;tris.push(t);let lo=a.clone().min(b).min(c),hi=a.clone().max(b).max(c);min.min(lo);max.max(hi);
 for(let x=Math.floor((lo.x-rad)/cell);x<=Math.floor((hi.x+rad)/cell);x++)for(let y=Math.floor((lo.y-rad)/cell);y<=Math.floor((hi.y+rad)/cell);y++)for(let z=Math.floor((lo.z-rad)/cell);z<=Math.floor((hi.z+rad)/cell);z++){let k=gridKey(x,y,z);if(!indices.has(k))indices.set(k,[]);indices.get(k).push(id);}}});
const nearest=(pt,info=false)=>{const arr=indices.get(gridKey(Math.floor(pt.x/cell),Math.floor(pt.y/cell),Math.floor(pt.z/cell)))||[];let low=1e9,best=null;for(const i of arr){const q=tris[i].closestPointToPoint(pt,v()),d=pt.distanceToSquared(q);if(d<low){low=d;best=q;}}return [Math.sqrt(low)*1000,best];};
let measurements=[],mx={},within={};const tmp=v();for(let j=0;j<=65;j++){const t=5.8+j*.075;h.present(t);h.scene.updateMatrixWorld(true);I.copy(cap.matrixWorld).invert();let row={t:+(t+13).toFixed(3)};
 for(const [name,sites]of Object.entries(fingers)){let md=1e8,cp=null,bpt=null;for(const [m,i]of sites){m.getVertexPosition(i,tmp).applyMatrix4(m.matrixWorld).applyMatrix4(I);let [dist,p]=nearest(tmp);if(dist<md){md=dist;cp=p;bpt=tmp.clone();}}
 row[name]=+Math.min(999,md).toFixed(2);row[name+'_at']=bpt?.toArray().map(a=>+a.toFixed(3));if(row.t>=19.65&&row.t<=22.3){mx[name]=Math.max(mx[name]||0,row[name]);within[name]=(within[name]||0)+(md<6);}}
 measurements.push(row);}
console.log(JSON.stringify({triangles:tris.length,sites:Object.fromEntries(Object.entries(fingers).map(([k,a])=>[k,a.length])),min:min.toArray(),max:max.toArray(),largestMmDuringCarriage:mx,samplesWithin6Mm:within,...(process.argv.includes('--detail')?{measurements}:{})}));
