import test from 'node:test';
import assert from 'node:assert/strict';
import {T,read,readClip,frameCamera,actorFrom,decode,perform,block,footing,still,curve,B} from './authoring/posed_court.mjs';
test('E09.S02D: both eyes and upper chest of the actual low seated participant fit the speaking frame and its joins stay exact',async()=>{
 const catalog=JSON.parse(read('art/units/E09.json')).shots,get=id=>JSON.parse(read(catalog[id].clip));
 const grant=catalog['E09.S02D.P05'],raw=get('E09.S02D.P05'),clip=readClip(raw,curve);
 const entered=get('E09.S02D.P03').camera.at(-1),exited=get('E09.S03.P01').camera[0];
 for(const [a,b] of [[entered,raw.camera[0]],[raw.camera.at(-1),exited]])for(let i=1;i<=7;i++)assert.ok(Math.abs(a[i]-b[i])<.001);
 const actor=actorFrom(await decode(grant.cast.find(c=>c.role==='adultb').model),'adultb',new T.Texture());
 const camera=new T.PerspectiveCamera(42,16/9,.06,110);
 for(let i=0;i<41;i++){
  const t=8.5+(13.23-8.5)*i/40;perform(actor,block(clip,'adultb',t,footing,still),{},t+32,t,'measured','R1');actor.group.updateMatrixWorld(true);
  frameCamera(camera,clip,t,T,B);camera.updateMatrixWorld(true);const head=actor.bones.head.getWorldPosition(new T.Vector3());
  for(const dy of [-.20,.04,.14]){const n=head.clone();n.y+=dy;n.project(camera);assert.ok(Math.abs(n.x)<.75&&Math.abs(n.y)<.82&&Math.abs(n.z)<1,'face/chest outside safe frame at '+(t+32).toFixed(2)+'s '+n.x.toFixed(2)+' '+n.y.toFixed(2));}
 }
});
