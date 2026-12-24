import assert from 'node:assert/strict';import fs from 'node:fs';import path from 'node:path';
const root=path.resolve(process.argv[2]||'.'),variant=process.argv[3]||'Nsafe_Tloss';
const s=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8').replace("const row=j('art/units/E05.json').shots[sid],sc=","const base=j('art/catalog.json').shots[sid];const row={...base,...base.performances."+variant+"},sc=");
const {setup,world,palm,round}=await import('data:text/javascript;base64,'+Buffer.from(s).toString('base64'));
const h=await setup('E08.T01.V'),a=h.actors.denis,left=h.raw.props.take_cloth_edge.held;
assert.equal(left.hand,'l');assert.equal(left.actor,'denis');
const track=h.raw.actors.denis.hands.r;assert.equal(track.keys[0][0],90);assert.equal(track.keys.at(-1)[0],135);
assert.equal(track.keys[0][4],0);assert.equal(track.keys.at(-1)[4],0);assert(track.grip.every(r=>r[1]===0));
let mind=5,minBody=5,visible=0,peakY=0,n=0;
for(const t of Array.from({length:31},(_,i)=>109+i*.2)){
 h.present(t);h.cam.updateMatrixWorld(true);a.mesh.traverse(o=>{if(o.isSkinnedMesh){o.skeleton.update();o.computeBoundingSphere()}});
 const r=palm(a,'r'),l=palm(a,'l'),body=world(a.bones.spine_03),f=r.clone().project(h.cam),hit=h.hit(r,a.group,true);
 mind=Math.min(mind,r.distanceTo(l));minBody=Math.min(minBody,r.distanceTo(body));peakY=Math.max(peakY,r.y);
 if(t>=110.4&&t<=112.9){visible+=!hit&&Math.abs(f.x)<.95&&Math.abs(f.y)<.95?1:0;n++;}
}
assert(mind>.29,'free hand crosses held cloth hand');assert(minBody>.24,'free hand penetrates chest');assert(peakY>1.28,'missing visible raised reaction');
if(variant.startsWith('Nsafe'))assert(visible>=Math.max(1,n-1),'west aftermath is not readable from own eastern mount');
console.log(JSON.stringify({variant,mind:round(mind),minBody:round(minBody),peakY:round(peakY),visible,n}));
