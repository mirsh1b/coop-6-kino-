// MB is an ordinary, reachable projection. The same 20s physical motion is
// used by MA/MC/MD (different ink). Exercise authentic geometry and posing;
// this is no substitute for paired High footage or a judgment on audibility.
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
const probes={},totals={};let samples=0;
for(const [id,a]of Object.entries(h.actors)){let side=id==='denis'?'l':'r';probes[id]={};totals[id]={thumbMaxGap:0,indexMaxGap:0,maxIntoLeaf:0,bad:0,missing:0};for(const finger of ['thumb','index']){
 const bone=a.bones[finger+'_03_'+side],ids=[];a.mesh.traverse(m=>{if(!m.isSkinnedMesh||!m.visible)return;const g=m.geometry.attributes;for(let i=0;i<g.position.count;i++){let wt=0;for(let j=0;j<4;j++)if(m.skeleton.bones[g.skinIndex.getComponent(i,j)]===bone)wt+=g.skinWeight.getComponent(i,j);if(wt>.75)ids.push([m,i]);}});assert(ids.length>=80);probes[id][finger]=ids;
}}
const v=new T.Vector3(),inv=new T.Matrix4();for(let frame=0;frame<=246;frame++){
 const time=7.7+frame/20;h.present(time);inv.copy(leaf.matrixWorld).invert();samples++;
 for(const [role,pair]of Object.entries(probes)){const ts=totals[role];let bad=false;
  for(const [finger,geo]of Object.entries(pair)){let clearance=Infinity;
   for(const [mesh,i]of geo){mesh.getVertexPosition(i,v).applyMatrix4(mesh.matrixWorld).applyMatrix4(inv);if(v.x<min.x||v.x>max.x||v.z<min.z||v.z>max.z)continue;
    clearance=Math.min(clearance,finger==='thumb'?v.y-max.y:min.y-v.y);}
   if(!Number.isFinite(clearance)){ts.missing++;bad=true;continue;}
   ts[finger+'MaxGap']=Math.max(ts[finger+'MaxGap'],clearance);ts.maxIntoLeaf=Math.max(ts.maxIntoLeaf,-clearance);
   if(clearance>.0045||clearance<-.0015)bad=true;
  }if(bad)ts.bad++;
 }}
console.log(JSON.stringify({samples,totals}));if(!check){assert(has);assert(samples===247);for(const r of Object.values(totals))assert.equal(r.bad,0);}
