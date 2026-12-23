import fs from 'node:fs'; import path from 'node:path'; import assert from 'node:assert/strict';
// Original skinned eyes + shoulder and actual grant-bound held prop, not an image-space sprite.
const root=path.resolve(process.argv[2]||'.'),p=path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs');
const source=fs.readFileSync(p,'utf8'),key="j('art/units/E05.json').shots[sid]";
assert.ok(source.includes(key));const mod=source.replace(key,"j('art/units/E04.json').shots[sid]");
const {T,setup,world}=await import('data:text/javascript;base64,'+Buffer.from(mod).toString('base64'));
const h=await setup('E04.S03.P04'),a=h.actors.vera,eyes=a.mesh.getObjectByName('actor02_eyes');
let max=0,poses=0;
for(let n=0;n<=120;n++){
 const t=6.92+5*n/120;h.present(t);eyes.skeleton.update();
 let center=new T.Vector3(),count=0;
 for(let i=0;i<eyes.geometry.attributes.position.count;i+=9){center.add(eyes.getVertexPosition(i,new T.Vector3()).applyMatrix4(eyes.matrixWorld));count++;}
 center.multiplyScalar(1/count);
 const lateral=world(a.bones.upperarm_l).sub(world(a.bones.upperarm_r)).normalize();
 const front=center.clone().sub(world(a.bones.head));front.y=0;front.normalize();
 const outerEar=center.addScaledVector(lateral,.117).addScaledVector(front,-.062);outerEar.y-=.03;
 const err=h.pt('e04_vest_radio').distanceTo(outerEar);
 assert.ok(err<.026,`receiver above/behind ear at ${t.toFixed(2)}s: ${err.toFixed(3)}m`);max=Math.max(max,err);poses++;
}
console.log(JSON.stringify({poses,maximumOuterEarDistanceMm:+(1000*max).toFixed(2)}));
