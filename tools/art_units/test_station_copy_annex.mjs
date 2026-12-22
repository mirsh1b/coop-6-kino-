// Fixed original lens through the actual louvres. Count which opaque layer is
// the first-hit geometry; transparent fronts cannot certify the room behind.
import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';
const root=path.resolve(process.argv[2]||'.'),check=process.argv.includes('--report-only');
let s=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8')
 .replace("j('art/units/E05.json').shots[sid]","j('art/catalog.json').shots[sid]")
 .replace("?'everyday':'trainee'","?'everyday':'elite'").replace("t,t,'measured','base'","t,t,row.setup,'MB'");
const has=fs.readFileSync(path.join(root,'assets/visual/stage.mjs'),'utf8').includes('function refineReturnSheet(');
if(has) s=s.replace('export {curve,footing,still,actorFrom,perform,dressVisible,B};','export {curve,footing,still,actorFrom,perform,dressVisible,B,refineReturnSheet};')
 .replace('B,attachDressing}','B,attachDressing,refineReturnSheet}')
 .replace('applyProps(ctx,c,t,T,B);frameCamera','applyProps(ctx,c,t,T,B);for(const g of c.props.get("sheet").edgePinch||[])refineReturnSheet(actors[g.actor],ctx.n.sheet.o,g.hand,g.x,t);frameCamera');
const {setup,T}=await import('data:text/javascript;base64,'+Buffer.from(s).toString('base64'));const plan=process.argv.find(arg=>arg.startsWith('--plan='))?.slice(7)||'MB';
assert(['MB','VD','DC','HDA'].includes(plan));const h=await setup('E10.PR.'+plan),leaf=h.obj('sheet'),sheet=leaf.children[0];
sheet.geometry.computeBoundingBox();const {min,max}=sheet.geometry.boundingBox;

h.present(5);const annex=h.sc.getObjectByName('patrol52_station_copy_annex');assert(annex,'missing workshop');const ray=new T.Raycaster(),p=new T.Vector2(),outside=[],base=[];h.sc.traverseVisible(o=>{if(!o.isMesh)return;let a=o;while(a&&a!==annex)a=a.parent;if(a===annex){if(!o.material.transparent)outside.push(o);}else base.push(o);});
for(const a of Object.values(h.actors))a.mesh.traverseVisible(o=>{if(o.isMesh){if(o.isSkinnedMesh){o.skeleton.update();o.computeBoundingSphere();}base.push(o);}});
const hits={},depth=[],viewport=[];for(let py=0;py<250;py+=7)for(let px=0;px<450;px+=7){
 p.set(px/400-1,1-py/225);ray.setFromCamera(p,h.cam);
 const added=ray.intersectObjects(outside,false)[0];if(!added)continue;
 ray.far=added.distance-.0005;const old=ray.intersectObjects(base,false).find(q=>!(q.object.material.transparent&&q.object.material.opacity<.65));ray.far=Infinity;if(old)continue;
 const tag=added.object.name;hits[tag]=(hits[tag]||0)+1;depth.push(-added.point.z);viewport.push([px,py]);
}
const n=depth.length,lo=Math.min(...depth),hi=Math.max(...depth);console.log(JSON.stringify({rays:n,nearY:lo,farY:hi,materials:hits,batches:outside.length,box:[Math.min(...viewport.map(v=>v[0])),Math.min(...viewport.map(v=>v[1])),Math.max(...viewport.map(v=>v[0])),Math.max(...viewport.map(v=>v[1]))]}));if(!check){assert(n>=30);assert(hi-lo>1.5);assert(Object.keys(hits).some(k=>k.includes('kraft')));assert(Object.keys(hits).some(k=>k.includes('blue')));assert(outside.length<24);}
