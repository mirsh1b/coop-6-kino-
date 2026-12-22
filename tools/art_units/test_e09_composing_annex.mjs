/** Test rays from delivered cameras through real transparent portals to physical
 * presses/storage. A frustum or vertex count alone is not visibility. No A/V sign-off. */
import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';
const root=path.resolve(process.argv[2]||'.'),j=p=>JSON.parse(fs.readFileSync(path.join(root,p))),rawH=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8').replace("j('art/units/E05.json').shots[sid]",'sid'),H=await import('data:text/javascript;base64,'+Buffer.from(rawH).toString('base64')),T=H.T;
const unit=j('art/units/E09.json').shots,defs=Object.entries(unit).filter(([k,v])=>k.startsWith('E09.S06.')&&v.dressing.model.includes('handoff_'));
const rooms=new Set(defs.map(([,a])=>a.dressing.model));assert.equal(rooms.size,6);
for(const f of rooms){
 const b=fs.readFileSync(path.join(root,f)),d=JSON.parse(b.subarray(20,20+b.readUInt32LE(12))),m=d.materials.find(x=>x.name==='clear_glass');
 assert(m?.alphaMode==='BLEND'&&m.doubleSided&&m.pbrMetallicRoughness.baseColorFactor[3]>.02&&m.pbrMetallicRoughness.baseColorFactor[3]<.15);
 const wall=d.meshes.find(x=>x.name==='handoff_back_wall'),pane=wall.primitives.find(p=>d.materials[p.material].name==='clear_glass'),a=d.accessors[pane.attributes.POSITION];assert.equal(a.count,9*24);
 for(const name of ['annex_letterpress','annex_paper_store','annex_proof_dryer','r10_press_proof_press','r10_press_cases'])assert(d.meshes.some(u=>u.name===name),f+' missing '+name)
}
const report={models:rooms.size,panesPerModel:9,cutSamples:[],totalThroughGlass:0,machineHits:0,typeshelfHits:0,dryerHits:0};
for(const id of ['E09.S06.P17','E09.S06.P18']){
 const cfg=unit[id],h=await H.setup({...cfg,cast:[]}),ray=new T.Raycaster();
 for(const t of [0,2,4,8,11.4,17.1,21]){
  h.present(t);let seen=0,machine=0,shelf=0,dry=0,minDepth=9,maxDepth=0;
  for(let ix=0;ix<=24;ix++)for(let iy=0;iy<=13;iy++){
   ray.setFromCamera(new T.Vector2(-.96+ix*.08,-.85+iy*.135),h.cam);const all=ray.intersectObject(h.sc,true).filter(k=>{for(let p=k.object;p;p=p.parent)if(!p.visible)return false;return true});
   if(!all.length)continue;
   const hit=all[0],mat=z=>Array.isArray(z.object.material)?z.object.material[z.face.materialIndex]:z.object.material;const visible=all.find(h=>!(mat(h).transparent&&mat(h).opacity<.2));if(!visible)continue;
   if(visible.object.parent.name==='annex_proof_dryer')dry++;
   if(mat(hit).name!=='clear_glass')continue;const depth=visible.distance-hit.distance;
   if(depth<=.2)continue;seen++;minDepth=Math.min(minDepth,depth);maxDepth=Math.max(maxDepth,depth);
   if(['annex_letterpress','r10_press_proof_press'].includes(visible.object.parent.name))machine++;
   if(['annex_paper_store','r10_press_cases'].includes(visible.object.parent.name))shelf++;
  }
  report.cutSamples.push([id,t,seen,machine,shelf,dry,seen?+minDepth.toFixed(3):null,+maxDepth.toFixed(3)]);report.totalThroughGlass+=seen;report.machineHits+=machine;report.typeshelfHits+=shelf;report.dryerHits+=dry;
 }
}
console.log(JSON.stringify(report,null,1));assert(report.totalThroughGlass>=100&&report.machineHits>=6&&report.typeshelfHits>=6&&report.dryerHits>=15);
