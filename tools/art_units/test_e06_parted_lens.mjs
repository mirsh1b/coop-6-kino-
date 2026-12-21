/** Exact deformed High mesh ray hits around the recorded P03 optical failure.
 * No GL context: structural regression, not a screening. */
import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';
const root=path.resolve(process.argv[2]||'.'),src=fs.readFileSync(root+'/tools/art_units/e05_transfer_metric_helpers.mjs','utf8').replace("j('art/units/E05.json')","j('art/units/E06.json')").replace('const raw=j(row.clip);',"const raw=globalThis.__proposal?JSON.parse(globalThis.__proposal):j(row.performances.R2.clip);").replace("'everyday':'trainee'","'everyday':(['denis','vera'].includes(person.role)?'patrol':'trainee')");
const {setup,T,world,round}=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'));
if(process.argv[3])globalThis.__proposal=fs.readFileSync(process.argv[3],'utf8');
const which=process.argv[4]||'03';if(!['03','04'].includes(which))throw Error('expected R2 P03 or P04');
const h=await setup('E06.S02.P'+which),ray=new T.Raycaster(),counts=[],center=[],severe=[],nearOwn=[];let total=0;
for(let n=0;n<=72;n++){const t=n/4;h.present(t);
 const nearby=[];for(const [role,a]of Object.entries(h.actors)){if(world(a.bones.head).distanceTo(h.cam.position)>1.35)continue;a.mesh.traverse(m=>{if(!m.isMesh)return;for(let p=m;p;p=p.parent)if(!p.visible)return;nearby.push(m);});}
 // Skin once per vertex for all nine rays. The native Ray/triangle test below
 // respects side and near/far; do not raycast an undeformed bind-pose proxy.
 const rr=[];for(const x of [-.65,0,.65])for(const y of [-.6,0,.6]){ray.setFromCamera(new T.Vector2(x,y),h.cam);rr.push(ray.ray.clone());}
 const best=Array(9).fill(.45),who=Array(9).fill(null),hit=new T.Vector3(),cam=h.cam.position;
 for(const m of nearby){
  const g=m.geometry,vs=[];for(let j=0;j<g.attributes.position.count;j++){const v=new T.Vector3();m.getVertexPosition(j,v);vs.push(v.applyMatrix4(m.matrixWorld));}
  const index=g.index?.array,limit=index?.length||vs.length;const groups=Array.isArray(m.material)?g.groups:[{start:0,count:limit,materialIndex:0}];
  for(const z of groups){const material=Array.isArray(m.material)?m.material[z.materialIndex]:m.material;if(!material.visible)continue;
   for(let j=z.start;j<Math.min(limit,z.start+z.count);j+=3){const a=vs[index?index[j]:j],b=vs[index?index[j+1]:j+1],c=vs[index?index[j+2]:j+2];
    if(Math.min(a.x,b.x,c.x)>cam.x+.45||Math.max(a.x,b.x,c.x)<cam.x-.45||Math.min(a.y,b.y,c.y)>cam.y+.45||Math.max(a.y,b.y,c.y)<cam.y-.45||Math.min(a.z,b.z,c.z)>cam.z+.45||Math.max(a.z,b.z,c.z)<cam.z-.45)continue;
    for(let k=0;k<9;k++){const back=material.side===T.BackSide;if(!rr[k].intersectTriangle(back?c:a,b,back?a:c,material.side!==T.DoubleSide,hit))continue;
     const dist=hit.distanceTo(cam);if(dist>=h.cam.near&&dist<best[k]){best[k]=dist;who[k]=m.name;}}
   }
  }
 }
 let hits=who.filter(Boolean).length,middle=who[4]?who[4]+':'+round(best[4]):'';total+=9;counts.push(hits);if(middle)center.push([t,middle]);if(hits>=6)severe.push([t,hits,middle]);
}
console.log(JSON.stringify({shot:which,samples:counts.length,rays:total,center,severe,observedSecondSeven:counts.slice(27,34)}));
assert(Math.max(...counts.slice(27,34))<6,'recorded full-frame obstruction has not been eliminated');
assert(severe.length===0,'new/remaining near-body blackout: '+JSON.stringify(severe));
