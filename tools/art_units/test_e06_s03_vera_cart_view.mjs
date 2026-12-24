/** Render-independent regression: pose each actual head, then sample the actual camera. */
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {T,read,readClip,frameCamera,block,curve,footing,still,actorFrom,perform,B,decode}
 from '../../tests/client/authoring/posed_court.mjs';
const catalog=JSON.parse(read('art/units/E06.json')).shots;
const row=catalog['E06.S03.P10'], json=JSON.parse(process.argv[2]?fs.readFileSync(process.argv[2]):read(row.clip)), clip=readClip(json,curve);
assert.equal(clip.duration,11);
const cast={};
for(const asset of row.cast){cast[asset.role]=actorFrom(await decode(asset.model),asset.role,new T.Texture());}
const cam=new T.PerspectiveCamera(42,16/9,.045,110), vec=()=>new T.Vector3(), origin=vec();
let minHead=Infinity,maxDolly=0,samples=0,behind=0;
for(let i=0;i<=55;i++){
 const t=i*.2, ct=Math.min(11,t);
 frameCamera(cam,clip,ct,T,B);cam.updateMatrixWorld(true);
 for(const [role,a] of Object.entries(cast)){
  const motion=block(clip,role,ct,footing,still);if(!motion)continue;
  perform(a,motion,{},ct,ct,row.setup,'');a.group.updateMatrixWorld(true);
  if(!a.group.visible)continue;
  const h=a.bones.head.getWorldPosition(origin);
  minHead=Math.min(minHead,cam.position.distanceTo(h));
 }
 const dolly=clip.props.get('handoff_dolly');assert.ok(dolly);
 // Perspective must capture a mark at the active platform's hand height.
 const raw=json.props.handoff_dolly.transform;
 let k=0;while(k+1<raw.length && raw[k+1][0]<=ct)k++;
 const p=B(raw[k][1],raw[k][2],.80).project(cam);maxDolly=Math.max(maxDolly,Math.abs(p.x),Math.abs(p.y));
 if(!(p.z>-1&&p.z<1))behind++;
 samples++;
}
console.log(JSON.stringify({samples,minimumLensToActualHeadM:minHead,maximumAbsDollyNdc:maxDolly,cartOutsideDepth:behind}));
assert.ok(minHead>.7,'camera too near a performed head: '+minHead);
assert.equal(behind,0,'cart outside lens depth');
assert.ok(maxDolly<.75,'cart outside readable centre: '+maxDolly);
