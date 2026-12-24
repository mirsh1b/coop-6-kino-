/** Acted sightline checks on the two street inserts and the quay recording return.
 * They complement, not replace, independent moving pictures and audible QA. */
import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
const root=path.resolve(process.argv[2]||'.');
const fixture=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8');
const source=fixture.replace("j('art/units/E05.json').shots[sid]", "j('art/units/'+sid.slice(0,3)+'.json').shots[sid]")
 .replace('const raw=j(row.clip);','const raw=j(row.clip||Object.values(row.performances)[0].clip);');
assert.notEqual(source,fixture);
const {setup,T,world}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
const ray=new T.Raycaster();
const cases=[
 ['E04.S02.P08','e04_pencil','older',[7.4,8.4,10.11,10.84,11.70,13.70,15.2]],
 ['E04.S03.P07','e04_letter_sleeve','timur',[10.4,11.44,12.17,13,14.5,15.5]],
 ['E04.S03.P08','e04_letter','timur',[3.90,4.63]],
 ['E04.S03.P09','e04_letter_sleeve','timur',[10.4,11.44,12.17]],
 ['E04.S03.P10','e04_letter_sleeve','timur',[10.4,11.44,12.17]],
 ['E06.S05.P07','quay_recorder','vera',[9.42,10,10.60,11.33,11.8]],
];
for(const [id,pn,person,times] of cases){
 const h=await setup(id);let mindist=Infinity,center=0,clear=0,elapsed=0;
 for(let i=0;i<=Math.ceil(h.raw.duration*10);i++){
  const t=Math.min(h.raw.duration,i/10);h.present(t);
  for(const a of Object.values(h.actors))if(a.group.visible)
   mindist=Math.min(mindist,world(a.bones.head).distanceTo(h.cam.position));
  elapsed++;
 }
 assert.ok(mindist>1.0,id+' camera crossed a head between direction keys: '+mindist);
 for(const t of times){
  h.present(t);h.scene.updateMatrixWorld(true);
  const target=h.pt(pn), uv=target.clone().project(h.cam), prop=h.obj(pn);
  assert.ok(uv.z>-1&&uv.z<1,id+' object behind camera');center=Math.max(center,Math.abs(uv.x),Math.abs(uv.y));
  const all=[];h.scene.traverseVisible(o=>{if(!o.isMesh)return;
   for(let p=o;p;p=p.parent)if(p.userData?.stageGrantOnly===true&&!h.c.props.has(p.name))return;
   if(o.isSkinnedMesh){o.skeleton.update();o.computeBoundingSphere();}all.push(o);
  });
  const blocker=(pt,padding,ignore)=>{
   const dir=pt.clone().sub(h.cam.position);ray.set(h.cam.position,dir.clone().normalize());ray.near=h.cam.near;ray.far=dir.length()-padding;
   return ray.intersectObjects(all,false).find(q=>{
    if(ignore)for(let p=q.object;p;p=p.parent)if(p===ignore)return false;
    const m=Array.isArray(q.object.material)?q.object.material[q.face.materialIndex]:q.object.material;
    return !(m?.transparent&&m.opacity<.65);
   });
  };
  const b1=blocker(target,.15,prop),b2=blocker(world(h.actors[person].bones.head),.20,null);
  assert.equal(b1?.object.name,undefined,id+' object concealed at '+t+' by '+b1?.object.name);
  assert.equal(b2?.object.name,undefined,id+' working performer concealed at '+t+' by '+b2?.object.name);
  clear+=2;
 }
 assert.ok(center<.70,id+' object not legible in central field: '+center);
 console.log(JSON.stringify({id,posedClockSamples:elapsed,clearActorAndPropRays:clear,minimumHeadM:+mindist.toFixed(3),maximumPropNdc:+center.toFixed(3)}));
}
