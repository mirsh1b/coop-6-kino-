import assert from 'node:assert/strict';import fs from 'node:fs';import path from 'node:path';import {pathToFileURL} from 'node:url';
const root=path.resolve(process.argv[2]||'.'),src=path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs');
const source=fs.readFileSync(src,'utf8').replace("const row=j('art/units/E05.json').shots[sid],sc=","const base=j('art/catalog.json').shots[sid];const row={...base,...base.performances.Npre_Tpre},sc=");
const {setup,world,round,j}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
const m0=j('assets/visual/clips/e08_t01_m_1.json'),r0=j('assets/visual/clips/e08_t01_r_1.json');
assert.deepEqual(m0.actors,r0.actors);assert.deepEqual(m0.props,r0.props);
let checks=0,poses=0,minSeparation=Infinity,clearShots=[],bad=[];const ck=(c,why)=>{checks++;if(!c)bad.push(why);};
for(const [ch,wearer,opposite]of [['K','denis','vera'],['V','vera','denis']]){
 const h=await setup('E08.T01.'+ch);
 assert.deepEqual(h.raw.actors,m0.actors);assert.deepEqual(h.raw.props,m0.props);
 assert.equal(h.raw.camera[0][0],0);assert.equal(h.raw.camera.at(-1)[0],45);
 assert.notDeepEqual(h.raw.camera,m0.camera);assert.notDeepEqual(h.raw.camera,r0.camera);
 for(let i=0;i<=180;i++){
  const t=i*.25;poses++;h.present(t);
  const a=world(h.actors[wearer].group),x=h.cam.position,horiz=round(Math.hypot(x.x-a.x,x.z-a.z));
  ck(horiz>.244&&horiz<.260,[ch,t,'detached',horiz]);
  for(const [role,z]of Object.entries(h.actors)){if(role===wearer)continue;const d=round(world(z.bones.head).distanceTo(x));minSeparation=Math.min(minSeparation,d);ck(d>.332,[ch,t,'near head',role,d]);}
  const o=h.sc.getObjectByName('night_canopy');const pp=h.cam.position;
  ck(Math.abs(pp.x+1.84)>.10||Math.abs(pp.z+4.15)>.10,[ch,t,'west post']);
  ck(Math.abs(pp.x-1.94)>.10||Math.abs(pp.z+4.15)>.10,[ch,t,'east post']);
  if([4,8,17,26,38,43].includes(t)){
   const r=ch==='K'?'timur':'nina',m=h.actors[r],q=world(m.bones.head),v=q.clone().project(h.cam),hit=h.hit(q,m.group,true);
   const clear=!hit&&Math.abs(v.x)<.80&&Math.abs(v.y)<.94;
   clearShots.push([ch,t,r,round(v.x),round(v.y),hit??'',clear]);
  }
 }
 ck(clearShots.filter(x=>x[0]===ch&&x.at(-1)).length>=4,[ch,'own viewpoint lacks readable coverage']);
}
console.log(JSON.stringify({poses,checks,minSeparation,clearShots,badCount:bad.length,bad:bad.slice(0,20)}));if(!process.env.M4_DEBUG)assert.equal(bad.length,0);
