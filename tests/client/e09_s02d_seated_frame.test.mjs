import test from 'node:test';
import assert from 'node:assert/strict';
import {T,read,readClip,frameCamera,actorFrom,decode,perform,block,footing,still,curve,B} from './authoring/posed_court.mjs';
const catalog=JSON.parse(read('art/units/E09.json')).shots,get=id=>JSON.parse(read(catalog[id].clip));
for(const [role,first,id,next] of [['denis','E09.S02D.P03','E09.S02D.P05','E09.S03.P01'],['vera','E09.S02V.P04','E09.S02V.P06','E09.S03.P04']]){
 test(role+': a continuously framed seated participant on BOTH sides of the actual E09 join',async()=>{
  const grant=catalog[id],out=get(id),incoming=get(next),actor=actorFrom(await decode(grant.cast.find(c=>c.role==='adultb').model),'adultb',new T.Texture());
  const camera=new T.PerspectiveCamera(42,16/9,.06,110);
  for(const [a,b] of [[get(first).camera.at(-1),out.camera[0]],[out.camera.at(-1),incoming.camera[0]]])
   for(let i=1;i<=7;i++)assert.ok(Math.abs(a[i]-b[i])<.001,'camera continuity '+i);
  for(const [raw,start,end,offset] of [[out,8.5,15,32],[incoming,0,.70,0]]){
   const clip=readClip(raw,curve);
   for(let i=0;i<41;i++){
    const t=start+(end-start)*i/40;perform(actor,block(clip,'adultb',t,footing,still),{},t+offset,t,'measured','R1');actor.group.updateMatrixWorld(true);
    frameCamera(camera,clip,t,T,B);camera.updateMatrixWorld(true);const head=actor.bones.head.getWorldPosition(new T.Vector3());
    for(const dy of [-.20,.04,.14]){const n=head.clone();n.y+=dy;n.project(camera);assert.ok(Math.abs(n.x)<.75&&Math.abs(n.y)<.82&&Math.abs(n.z)<1,'face/chest outside safe frame at '+(t+offset).toFixed(2)+'s '+n.x.toFixed(2)+' '+n.y.toFixed(2));}
   }
  }
 });
}
